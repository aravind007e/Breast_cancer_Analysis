"""
================================================================================
V2-B GPU Memory Benchmark & Real-Data Smoke Test
================================================================================
Audits hardware environment, benchmarks batch memory on NVIDIA GeForce RTX 2050 (4GB),
and verifies the training step on real CBIS-DDSM mammograms with AMP FP16.
"""

import os
import sys
import time
import math
import json

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath("."))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torch.amp import autocast, GradScaler
import pandas as pd
import numpy as np

from utils.seed import set_seed
from utils.metrics import CombinedSegmentationLoss
from segmentation.ukan_v2b import MultiScaleUKAN
from segmentation.dataset_v2b import MammographySegmentationDatasetV2B


def run_benchmark_and_smoke_test():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    report = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hardware": {
            "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None",
            "total_vram_gb": round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 4) if torch.cuda.is_available() else 0,
            "pytorch_version": torch.__version__,
            "cuda_version": torch.version.cuda if torch.cuda.is_available() else "None",
            "cudnn_version": torch.backends.cudnn.version() if torch.cuda.is_available() else "None",
            "device": str(device)
        },
        "benchmarks": {},
        "smoke_test": {}
    }

    print("=" * 60)
    print("V2-B PRE-FLIGHT GPU BENCHMARK & SMOKE TEST")
    print("=" * 60)
    print(f"Device: {report['hardware']['gpu_name']} ({report['hardware']['total_vram_gb']} GB VRAM)")
    print(f"PyTorch: {report['hardware']['pytorch_version']} | CUDA: {report['hardware']['cuda_version']} | cuDNN: {report['hardware']['cudnn_version']}")

    # Load verified training dataframe (train only!)
    train_df = pd.read_csv("data/processed/verified_train.csv")
    train_seg = train_df[train_df["is_valid_for_segmentation"] == True].copy()
    print(f"Loaded train cohort: {len(train_seg)} scans ({train_seg['patient_id'].nunique()} patients)")

    # Test candidate batch sizes: 8, 4, 2
    batch_candidates = [8, 4, 2]
    selected_batch_size = None
    selected_grad_accum = 1

    criterion = CombinedSegmentationLoss(dice_weight=0.6, bce_weight=0.4)

    for b in batch_candidates:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        print(f"\nTesting Batch Size: {b} with AMP FP16...")

        ds = MammographySegmentationDatasetV2B(train_seg.head(b * 2), is_training=True)
        loader = DataLoader(ds, batch_size=b, shuffle=False)
        batch = next(iter(loader))
        images = batch["image"].to(device)
        masks = batch["mask"].to(device)

        model = MultiScaleUKAN().to(device)
        optimizer = optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
        scaler = GradScaler("cuda", enabled=True)

        try:
            # Forward pass
            torch.cuda.synchronize()
            t0 = time.time()
            with autocast("cuda", dtype=torch.float16):
                outputs = model(images)
                loss, dice_l, bce_l = criterion(outputs, masks)
            torch.cuda.synchronize()
            t_fwd = time.time() - t0

            # Backward pass
            t0 = time.time()
            scaler.scale(loss).backward()
            torch.cuda.synchronize()
            t_bwd = time.time() - t0

            # Optimizer step
            t0 = time.time()
            scaler.step(optimizer)
            scaler.update()
            torch.cuda.synchronize()
            t_opt = time.time() - t0

            peak_alloc = torch.cuda.max_memory_allocated() / (1024**3)
            peak_reserved = torch.cuda.max_memory_reserved() / (1024**3)

            bench_res = {
                "batch_size": b,
                "status": "PASSED",
                "forward_time_sec": round(t_fwd, 4),
                "backward_time_sec": round(t_bwd, 4),
                "optimizer_time_sec": round(t_opt, 4),
                "peak_allocated_vram_gb": round(peak_alloc, 4),
                "peak_reserved_vram_gb": round(peak_reserved, 4)
            }
            report["benchmarks"][f"batch_{b}"] = bench_res
            print(f"  Result: PASSED | Peak Alloc: {peak_alloc:.3f} GB | Peak Reserved: {peak_reserved:.3f} GB | Fwd: {t_fwd*1000:.1f}ms | Bwd: {t_bwd*1000:.1f}ms")

            if peak_reserved < 3.2 and selected_batch_size is None:
                selected_batch_size = b
                selected_grad_accum = 1 if b >= 8 else (8 // b)

        except torch.cuda.OutOfMemoryError as e:
            print(f"  Result: OOM Error at batch size {b}")
            report["benchmarks"][f"batch_{b}"] = {"status": "OOM", "error": str(e)}
            torch.cuda.empty_cache()
        except Exception as e:
            print(f"  Result: ERROR at batch size {b}: {e}")
            report["benchmarks"][f"batch_{b}"] = {"status": "ERROR", "error": str(e)}
            torch.cuda.empty_cache()

        del model, optimizer, scaler
        torch.cuda.empty_cache()

    if selected_batch_size is None:
        selected_batch_size = 4
        selected_grad_accum = 2
        print(f"\nDefaulting to safe batch size {selected_batch_size} with gradient accumulation {selected_grad_accum}")

    print(f"\n--> Selected Configuration: Batch Size = {selected_batch_size}, Gradient Accumulation = {selected_grad_accum}")

    # =========================================================================
    # FORMAL REAL-DATA SMOKE TEST
    # =========================================================================
    print("\n" + "=" * 60)
    print("EXECUTING FORMAL REAL-DATA SMOKE TEST")
    print("=" * 60)

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    model = MultiScaleUKAN().to(device)
    optimizer = optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=40, eta_min=1e-6)
    scaler = GradScaler("cuda", enabled=True)

    smoke_ds = MammographySegmentationDatasetV2B(train_seg.head(selected_batch_size * 2), is_training=True)
    smoke_loader = DataLoader(smoke_ds, batch_size=selected_batch_size, shuffle=False)
    smoke_batch = next(iter(smoke_loader))

    images = smoke_batch["image"].to(device)
    masks = smoke_batch["mask"].to(device)

    # 1. Forward Pass
    with autocast("cuda", dtype=torch.float16):
        outputs = model(images)
        loss, dice_l, bce_l = criterion(outputs, masks)

    # 2. Backward Pass
    scaler.scale(loss).backward()

    # 3. Check Gradients
    grads_finite = True
    grad_norms = []
    for name, param in model.named_parameters():
        if param.grad is not None:
            gnorm = param.grad.data.norm(2).item()
            grad_norms.append(gnorm)
            if not torch.isfinite(param.grad).all():
                grads_finite = False

    avg_grad_norm = float(np.mean(grad_norms)) if grad_norms else 0.0

    # 4. Optimizer & Scheduler Step
    scaler.step(optimizer)
    scaler.update()
    scheduler.step()

    loss_val = float(loss.item())
    loss_finite = bool(math.isfinite(loss_val) and not math.isnan(loss_val))

    peak_smoke_alloc = float(torch.cuda.max_memory_allocated() / (1024**3))
    peak_smoke_reserved = float(torch.cuda.max_memory_reserved() / (1024**3))

    smoke_passed = (
        torch.cuda.is_available() and
        list(outputs.shape) == [selected_batch_size, 1, 512, 512] and
        loss_finite and
        grads_finite and
        avg_grad_norm > 0.0 and
        peak_smoke_reserved < 3.8
    )

    report["smoke_test"] = {
        "status": "PASSED" if smoke_passed else "FAILED",
        "selected_batch_size": selected_batch_size,
        "selected_grad_accum": selected_grad_accum,
        "input_tensor_shape": list(images.shape),
        "output_tensor_shape": list(outputs.shape),
        "mask_tensor_shape": list(masks.shape),
        "loss_total": round(loss_val, 6),
        "loss_dice": round(float(dice_l.item()), 6),
        "loss_bce": round(float(bce_l.item()), 6),
        "loss_finite": loss_finite,
        "gradients_finite": grads_finite,
        "average_gradient_norm": round(avg_grad_norm, 6),
        "optimizer_step_executed": True,
        "scheduler_step_executed": True,
        "current_learning_rate": scheduler.get_last_lr()[0],
        "peak_allocated_vram_gb": round(peak_smoke_alloc, 4),
        "peak_reserved_vram_gb": round(peak_smoke_reserved, 4),
        "smoke_test_passed": smoke_passed
    }

    print(f"\nSmoke Test Status: {'PASSED' if smoke_passed else 'FAILED'}")
    print(f"Input Shape: {images.shape} | Output Shape: {outputs.shape}")
    print(f"Total Loss: {loss_val:.4f} (Dice: {dice_l.item():.4f}, BCE: {bce_l.item():.4f})")
    print(f"Gradients Finite: {grads_finite} | Mean Grad Norm: {avg_grad_norm:.6f}")
    print(f"Peak VRAM Allocated: {peak_smoke_alloc:.3f} GB | Reserved: {peak_smoke_reserved:.3f} GB")

    os.makedirs("results/v2b/segmentation", exist_ok=True)
    with open("results/v2b/segmentation/v2b_smoke_test.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Also write environment file
    with open("results/v2b/segmentation/v2b_environment.txt", "w", encoding="utf-8") as f:
        f.write("==================================================\n")
        f.write("V2-B EXPERIMENTAL ENVIRONMENT SPECIFICATION\n")
        f.write("==================================================\n")
        f.write(f"Timestamp: {report['timestamp']}\n")
        f.write(f"GPU: {report['hardware']['gpu_name']}\n")
        f.write(f"Total VRAM: {report['hardware']['total_vram_gb']} GB\n")
        f.write(f"PyTorch Version: {report['hardware']['pytorch_version']}\n")
        f.write(f"CUDA Version: {report['hardware']['cuda_version']}\n")
        f.write(f"cuDNN Version: {report['hardware']['cudnn_version']}\n")
        f.write(f"Selected Batch Size: {selected_batch_size}\n")
        f.write(f"Gradient Accumulation: {selected_grad_accum}\n")
        f.write(f"AMP FP16 Enabled: True\n")
        f.write("Optimizer: AdamW (lr=3e-4, weight_decay=1e-4)\n")
        f.write("Scheduler: CosineAnnealingLR (T_max=40, eta_min=1e-6)\n")
        f.write("Loss: Combined 0.6 Dice + 0.4 BCEWithLogitsLoss\n")
        f.write("Seed: 42\n")

    print("\nSaved smoke test results to 'results/v2b/segmentation/v2b_smoke_test.json'")
    print("Saved environment info to 'results/v2b/segmentation/v2b_environment.txt'")

    return smoke_passed


if __name__ == "__main__":
    passed = run_benchmark_and_smoke_test()
    if not passed:
        sys.exit(1)
