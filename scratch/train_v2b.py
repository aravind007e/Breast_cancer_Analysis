"""
================================================================================
V2-B Training Engine: Multi-Scale / High-Resolution U-KAN Segmentation
================================================================================
Executes controlled V2-B segmentation training on CBIS-DDSM with:
- Patient-level split isolation (Train=2500, Val=541, Test=LOCKED).
- Medical-safe synchronous augmentations (NO flips).
- AMP FP16 with gradient accumulation (batch size=2, accum=4 -> effective batch=8).
- CosineAnnealingLR scheduler with AdamW.
- Early stopping on validation Dice (patience=10, max 40 epochs).
- Real-time logging to v2b_training_history.csv and generation of publication curves.
"""

import os
import sys
import time
import json
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Add project root to sys.path
sys.path.insert(0, os.path.abspath("."))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torch.amp import autocast, GradScaler

from utils.seed import set_seed
from utils.metrics import CombinedSegmentationLoss, calculate_segmentation_metrics
from segmentation.ukan_v2b import MultiScaleUKAN
from segmentation.dataset_v2b import MammographySegmentationDatasetV2B

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("results/v2b/segmentation/training.log", mode="a", encoding="utf-8")
    ]
)
logger = logging.getLogger("V2B_Training")


def evaluate_validation(model: nn.Module, val_loader: DataLoader, criterion: nn.Module, device: torch.device):
    """Evaluates the entire validation cohort (N=541) deterministically."""
    model.eval()
    total_loss = 0.0
    total_dice_loss = 0.0
    total_bce_loss = 0.0

    all_dices = []
    all_ious = []
    all_precisions = []
    all_recalls = []
    all_specificities = []
    all_accuracies = []

    with torch.no_grad():
        for batch in val_loader:
            images = batch["image"].to(device, non_blocking=True)
            masks = batch["mask"].to(device, non_blocking=True)

            with autocast("cuda", dtype=torch.float16):
                logits = model(images)
                loss, dice_l, bce_l = criterion(logits, masks)

            total_loss += float(loss.item()) * len(images)
            total_dice_loss += float(dice_l.item()) * len(images)
            total_bce_loss += float(bce_l.item()) * len(images)

            probs = torch.sigmoid(logits).detach().cpu().numpy()
            targets = masks.detach().cpu().numpy()

            for i in range(len(images)):
                p = probs[i, 0]
                t = targets[i, 0]
                m = calculate_segmentation_metrics(p, t, threshold=0.5)
                all_dices.append(m["dice"])
                all_ious.append(m["iou"])
                all_precisions.append(m["precision"])
                all_recalls.append(m["recall"])
                all_specificities.append(m["specificity"])
                all_accuracies.append(m["pixel_accuracy"])

    n = len(all_dices)
    return {
        "val_loss": total_loss / n,
        "val_dice_loss": total_dice_loss / n,
        "val_bce_loss": total_bce_loss / n,
        "val_dice": float(np.mean(all_dices)),
        "val_iou": float(np.mean(all_ious)),
        "val_precision": float(np.mean(all_precisions)),
        "val_recall": float(np.mean(all_recalls)),
        "val_specificity": float(np.mean(all_specificities)),
        "val_pixel_accuracy": float(np.mean(all_accuracies))
    }


def generate_training_plots(history_df: pd.DataFrame, output_dir: str = "results/v2b/segmentation/figures"):
    """Generates four high-quality curves: Loss, Dice, IoU, Learning Rate."""
    os.makedirs(output_dir, exist_ok=True)
    epochs = history_df["epoch"]

    # 1. Loss Curve
    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history_df["train_loss"], label="Train Combined Loss", color="#1f77b4", lw=2)
    plt.plot(epochs, history_df["val_loss"], label="Validation Combined Loss", color="#d62728", lw=2, linestyle="--")
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Loss (0.6 Dice + 0.4 BCE)", fontsize=12)
    plt.title("V2-B Training & Validation Loss", fontsize=14, fontweight="bold")
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "v2b_loss_curve.png"), dpi=300)
    plt.close()

    # 2. Dice Curve
    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history_df["train_dice"], label="Train Mean Dice", color="#2ca02c", lw=2)
    plt.plot(epochs, history_df["val_dice"], label="Validation Mean Dice", color="#ff7f0e", lw=2, linestyle="--")
    best_idx = history_df["val_dice"].idxmax()
    best_ep = history_df.loc[best_idx, "epoch"]
    best_dice = history_df.loc[best_idx, "val_dice"]
    plt.scatter([best_ep], [best_dice], color="#d62728", s=100, zorder=5, label=f"Best Dice: {best_dice:.4f} (Ep {int(best_ep)})")
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Dice Coefficient", fontsize=12)
    plt.title("V2-B Segmentation Dice Progression", fontsize=14, fontweight="bold")
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "v2b_dice_curve.png"), dpi=300)
    plt.close()

    # 3. IoU Curve
    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history_df["train_iou"], label="Train Mean IoU", color="#9467bd", lw=2)
    plt.plot(epochs, history_df["val_iou"], label="Validation Mean IoU", color="#8c564b", lw=2, linestyle="--")
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Intersection over Union (IoU)", fontsize=12)
    plt.title("V2-B Segmentation IoU Progression", fontsize=14, fontweight="bold")
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "v2b_iou_curve.png"), dpi=300)
    plt.close()

    # 4. Learning Rate Curve
    plt.figure(figsize=(8, 5))
    plt.plot(epochs, history_df["learning_rate"], label="Cosine Annealing LR", color="#e377c2", lw=2)
    plt.xlabel("Epoch", fontsize=12)
    plt.ylabel("Learning Rate", fontsize=12)
    plt.title("V2-B Learning Rate Schedule", fontsize=14, fontweight="bold")
    plt.yscale("log")
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, "v2b_lr_curve.png"), dpi=300)
    plt.close()
    logger.info(f"Saved training curve figures to '{output_dir}'.")


def train_v2b():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Starting V2-B Training on compute device: {device} ({torch.cuda.get_device_name(0)})")

    # Paths & Setup
    os.makedirs("models/v2b/segmentation", exist_ok=True)
    os.makedirs("results/v2b/segmentation/figures", exist_ok=True)
    os.makedirs("results/v2b/segmentation/checkpoints", exist_ok=True)

    best_checkpoint_path = "models/v2b/segmentation/ukan_v2b_best.pth"
    latest_checkpoint_path = "models/v2b/segmentation/ukan_v2b_latest.pth"
    history_csv_path = "results/v2b/segmentation/v2b_training_history.csv"

    # Load verified cohorts (TRAIN and VAL ONLY)
    train_df = pd.read_csv("data/processed/verified_train.csv")
    val_df = pd.read_csv("data/processed/verified_val.csv")

    train_seg = train_df[train_df["is_valid_for_segmentation"] == True].copy()
    val_seg = val_df[val_df["is_valid_for_segmentation"] == True].copy()

    logger.info(f"Verified Cohorts: Train={len(train_seg)} scans ({train_seg['patient_id'].nunique()} patients), Val={len(val_seg)} scans ({val_seg['patient_id'].nunique()} patients)")
    logger.info("TEST SET (525 scans) IS LOCKED AND QUARANTINED.")

    # Datasets with RAM caching
    train_ds = MammographySegmentationDatasetV2B(train_seg, is_training=True, preload_to_ram=True)
    val_ds = MammographySegmentationDatasetV2B(val_seg, is_training=False, preload_to_ram=True)

    batch_size = 2
    grad_accum_steps = 4
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, pin_memory=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, pin_memory=True)

    # Instantiate MultiScaleUKAN
    model = MultiScaleUKAN(
        in_channels=1,
        out_channels=1,
        init_features=32,
        grid_size=5,
        spline_order=3
    ).to(device)

    total_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    logger.info(f"Initialized MultiScaleUKAN with {total_params:,} trainable parameters.")

    # Optimization Configuration
    lr = 3e-4
    weight_decay = 1e-4
    max_epochs = 40
    patience = 10
    eta_min = 1e-6

    optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max_epochs, eta_min=eta_min)
    criterion = CombinedSegmentationLoss(dice_weight=0.6, bce_weight=0.4)
    scaler = GradScaler("cuda", enabled=True)

    history = []
    best_val_dice = -1.0
    best_epoch = 0
    patience_counter = 0

    total_training_start = time.time()

    for epoch in range(1, max_epochs + 1):
        epoch_start = time.time()
        model.train()
        train_loss_acc = 0.0
        train_dices = []
        train_ious = []

        optimizer.zero_grad()

        for batch_idx, batch in enumerate(train_loader):
            images = batch["image"].to(device, non_blocking=True)
            masks = batch["mask"].to(device, non_blocking=True)

            with autocast("cuda", dtype=torch.float16):
                logits = model(images)
                loss, dice_l, bce_l = criterion(logits, masks)
                loss_scaled = loss / grad_accum_steps

            scaler.scale(loss_scaled).backward()

            train_loss_acc += float(loss.item()) * len(images)

            # Accumulate metrics on batch
            with torch.no_grad():
                probs = torch.sigmoid(logits).detach().cpu().numpy()
                targets = masks.detach().cpu().numpy()
                for i in range(len(images)):
                    m = calculate_segmentation_metrics(probs[i, 0], targets[i, 0], threshold=0.5)
                    train_dices.append(m["dice"])
                    train_ious.append(m["iou"])

            if (batch_idx + 1) % grad_accum_steps == 0 or (batch_idx + 1) == len(train_loader):
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()

        train_loss = train_loss_acc / len(train_seg)
        train_dice = float(np.mean(train_dices))
        train_iou = float(np.mean(train_ious))

        # Evaluate on validation cohort
        val_metrics = evaluate_validation(model, val_loader, criterion, device)
        current_lr = scheduler.get_last_lr()[0]
        scheduler.step()

        epoch_duration = time.time() - epoch_start
        peak_vram_gb = float(torch.cuda.max_memory_allocated() / (1024**3))

        record = {
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "val_loss": round(val_metrics["val_loss"], 6),
            "train_dice": round(train_dice, 6),
            "val_dice": round(val_metrics["val_dice"], 6),
            "train_iou": round(train_iou, 6),
            "val_iou": round(val_metrics["val_iou"], 6),
            "val_precision": round(val_metrics["val_precision"], 6),
            "val_recall": round(val_metrics["val_recall"], 6),
            "val_specificity": round(val_metrics["val_specificity"], 6),
            "val_pixel_accuracy": round(val_metrics["val_pixel_accuracy"], 6),
            "learning_rate": current_lr,
            "epoch_duration_sec": round(epoch_duration, 2),
            "peak_vram_gb": round(peak_vram_gb, 4)
        }
        history.append(record)

        # Save history CSV after every epoch
        history_df = pd.DataFrame(history)
        history_df.to_csv(history_csv_path, index=False)

        # Save latest checkpoint
        torch.save({
            "epoch": epoch,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "scheduler_state_dict": scheduler.state_dict(),
            "val_metrics": val_metrics,
            "config": {
                "batch_size": batch_size,
                "grad_accum": grad_accum_steps,
                "lr": lr,
                "seed": 42
            }
        }, latest_checkpoint_path)

        # Check for best checkpoint (Validation Dice ONLY)
        is_best = False
        if val_metrics["val_dice"] > best_val_dice:
            best_val_dice = val_metrics["val_dice"]
            best_epoch = epoch
            patience_counter = 0
            is_best = True
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "val_dice": best_val_dice,
                "val_metrics": val_metrics,
                "config": {
                    "batch_size": batch_size,
                    "grad_accum": grad_accum_steps,
                    "lr": lr,
                    "seed": 42
                }
            }, best_checkpoint_path)
        else:
            patience_counter += 1

        logger.info(
            f"Epoch {epoch:02d}/{max_epochs:02d} [{epoch_duration:.1f}s] | "
            f"Train Loss: {train_loss:.4f} Dice: {train_dice:.4f} | "
            f"Val Loss: {val_metrics['val_loss']:.4f} Dice: {val_metrics['val_dice']:.4f} IoU: {val_metrics['val_iou']:.4f} "
            f"Recall: {val_metrics['val_recall']:.4f} | "
            f"Best Val Dice: {best_val_dice:.4f} (Ep {best_epoch}) | "
            f"Patience: {patience_counter}/{patience}{' [BEST SAVED]' if is_best else ''}"
        )

        if patience_counter >= patience:
            logger.info(f"Early stopping triggered at Epoch {epoch} (No improvement in {patience} epochs).")
            break

    total_time = time.time() - total_training_start
    logger.info(f"V2-B Training completed in {total_time/60:.2f} minutes.")
    logger.info(f"Best Checkpoint: Epoch {best_epoch} with Validation Dice = {best_val_dice:.4f}")

    # Generate curves
    generate_training_plots(pd.DataFrame(history))
    logger.info("Training process completed successfully.")


if __name__ == "__main__":
    train_v2b()
