"""
================================================================================
V2-B Final Locked Test Evaluation & Paired Baseline Comparison Engine
(N=525 scans, 235 patients)
================================================================================
Evaluates frozen V2-B best model (Epoch 29) against frozen V1/V2-A U-KAN on the locked
patient-level test cohort.
"""

import os
import sys
import json
import hashlib
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from PIL import Image

# Add project root to sys.path
sys.path.insert(0, os.path.abspath("."))

import torch
from torch.utils.data import DataLoader
from torch.amp import autocast

from utils.seed import set_seed
from utils.metrics import calculate_segmentation_metrics
from segmentation.ukan import UKAN
from segmentation.ukan_v2b import MultiScaleUKAN
from segmentation.dataset_v2b import MammographySegmentationDatasetV2B

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(message)s")
logger = logging.getLogger("V2B_TestEval")


def compute_md5(filepath):
    if not os.path.exists(filepath):
        return "N/A"
    hasher = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def create_overlay(image: np.ndarray, gt_mask: np.ndarray, pred_mask: np.ndarray) -> np.ndarray:
    rgb = np.stack([image, image, image], axis=-1)
    gt_only = (gt_mask > 0.5) & (pred_mask <= 0.5)
    pred_only = (pred_mask > 0.5) & (gt_mask <= 0.5)
    overlap = (gt_mask > 0.5) & (pred_mask > 0.5)

    rgb[gt_only] = [0.0, 0.9, 0.2]      # Green
    rgb[pred_only] = [0.95, 0.2, 0.1]    # Red
    rgb[overlap] = [1.0, 0.9, 0.0]      # Yellow
    return rgb


def run_test_evaluation():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # Directories
    output_dir = "results/v2b/segmentation/test"
    fig_dir = os.path.join(output_dir, "figures")
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    v1_v2a_ckpt_path = "models/ukan_best.pth"
    v2b_ckpt_path = "models/v2b/segmentation/ukan_v2b_best.pth"

    if not os.path.exists(v1_v2a_ckpt_path):
        raise FileNotFoundError(f"Missing V1/V2-A baseline checkpoint: {v1_v2a_ckpt_path}")
    if not os.path.exists(v2b_ckpt_path):
        raise FileNotFoundError(f"Missing V2-B best checkpoint: {v2b_ckpt_path}")

    # 1. Checksums pre-evaluation
    logger.info("Auditing pre-evaluation baseline checksums...")
    pre_ukan = compute_md5("models/ukan_best.pth")
    pre_vit = compute_md5("models/vit_best.pth")
    pre_v2a = compute_md5("models/v2/vit_v2a_best.pth")
    pre_preds = compute_md5("results/v2/classification/test/v2a_test_predictions.csv")

    logger.info(f"V1 U-KAN MD5: {pre_ukan}")
    logger.info(f"V1 ViT MD5:   {pre_vit}")
    logger.info(f"V2-A ViT MD5: {pre_v2a}")
    logger.info(f"V2-A Preds:   {pre_preds}")

    # 2. Load Models
    logger.info("Loading models onto device...")
    v2a_model = UKAN().to(device)
    v2a_ckpt = torch.load(v1_v2a_ckpt_path, map_location=device)
    v2a_state = v2a_ckpt["model_state_dict"] if "model_state_dict" in v2a_ckpt else v2a_ckpt
    v2a_model.load_state_dict(v2a_state)
    v2a_model.eval()

    v2b_model = MultiScaleUKAN().to(device)
    v2b_ckpt = torch.load(v2b_ckpt_path, map_location=device)
    v2b_state = v2b_ckpt["model_state_dict"] if "model_state_dict" in v2b_ckpt else v2b_ckpt
    v2b_model.load_state_dict(v2b_state)
    v2b_model.eval()

    # 3. Load Test Cohort
    test_df = pd.read_csv("data/processed/verified_test.csv")
    test_seg = test_df[test_df["is_valid_for_segmentation"] == True].copy().reset_index(drop=True)
    logger.info(f"Evaluating locked test cohort: {len(test_seg)} scans ({test_seg['patient_id'].nunique()} unique patients)...")

    test_ds = MammographySegmentationDatasetV2B(test_seg, is_training=False, preload_to_ram=True)
    test_loader = DataLoader(test_ds, batch_size=4, shuffle=False)

    predictions = []
    
    with torch.no_grad():
        for batch_idx, batch in enumerate(test_loader):
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)

            with autocast("cuda", dtype=torch.float16):
                v2a_logits = v2a_model(images)
                v2b_logits = v2b_model(images)

                v2a_probs = torch.sigmoid(v2a_logits).cpu().numpy()
                v2b_probs = torch.sigmoid(v2b_logits).cpu().numpy()

            targets = masks.cpu().numpy()

            for i in range(len(images)):
                idx = batch_idx * 4 + i
                row = test_seg.iloc[idx]
                case_id = str(row["case_id"])
                
                t = targets[i, 0]
                p_v2a = v2a_probs[i, 0]
                p_v2b = v2b_probs[i, 0]

                m_v2a = calculate_segmentation_metrics(p_v2a, t, threshold=0.5)
                m_v2b = calculate_segmentation_metrics(p_v2b, t, threshold=0.5)

                gt_area = int(np.sum(t > 0.5))
                v2a_pred_area = int(np.sum(p_v2a >= 0.5))
                v2b_pred_area = int(np.sum(p_v2b >= 0.5))

                # Experimental ROI area bin
                if gt_area < 500:
                    roi_bin = "Small (<500 px)"
                elif gt_area <= 2000:
                    roi_bin = "Medium (500-2000 px)"
                else:
                    roi_bin = "Large (>2000 px)"

                diff = m_v2b["dice"] - m_v2a["dice"]
                if abs(diff) < 1e-4:
                    status = "unchanged"
                elif diff > 0:
                    status = "improved"
                else:
                    status = "worsened"

                predictions.append({
                    "case_id": case_id,
                    "patient_id": str(row.get("patient_id", "")),
                    "abnormality_type": str(row.get("abnormality_type", "")).upper(),
                    "pathology": str(row.get("pathology", "")).upper(),
                    "gt_roi_area_px": gt_area,
                    "v2a_pred_roi_area_px": v2a_pred_area,
                    "v2b_pred_roi_area_px": v2b_pred_area,
                    "experimental_roi_bin": roi_bin,
                    "v2a_dice": float(m_v2a["dice"]),
                    "v2b_dice": float(m_v2b["dice"]),
                    "dice_difference": float(diff),
                    "comparison_status": status,
                    "v2a_iou": float(m_v2a["iou"]),
                    "v2b_iou": float(m_v2b["iou"]),
                    "v2a_precision": float(m_v2a["precision"]),
                    "v2b_precision": float(m_v2b["precision"]),
                    "v2a_recall": float(m_v2a["recall"]),
                    "v2b_recall": float(m_v2b["recall"]),
                    "v2a_specificity": float(m_v2a["specificity"]),
                    "v2b_specificity": float(m_v2b["specificity"]),
                    "v2a_pixel_accuracy": float(m_v2a["pixel_accuracy"]),
                    "v2b_pixel_accuracy": float(m_v2b["pixel_accuracy"])
                })

    pred_df = pd.DataFrame(predictions)
    
    # Save test predictions CSV
    pred_csv_path = os.path.join(output_dir, "v2b_test_predictions.csv")
    pred_df.to_csv(pred_csv_path, index=False)
    
    # Save paired comparison CSV
    comp_csv_path = os.path.join(output_dir, "v2a_vs_v2b_test_comparison.csv")
    pred_df.to_csv(comp_csv_path, index=False)
    logger.info(f"Saved test predictions to '{pred_csv_path}' and '{comp_csv_path}'.")

    # 4. Compute Test Metrics Summary
    overall_m = {
        "test_cases": len(pred_df),
        "unique_patients": int(pred_df["patient_id"].nunique()),
        "v2a_mean_dice": float(pred_df["v2a_dice"].mean()),
        "v2b_mean_dice": float(pred_df["v2b_dice"].mean()),
        "mean_dice_difference": float(pred_df["dice_difference"].mean()),
        "median_dice_difference": float(pred_df["dice_difference"].median()),
        "std_dice_difference": float(pred_df["dice_difference"].std()),
        "v2a_mean_iou": float(pred_df["v2a_iou"].mean()),
        "v2b_mean_iou": float(pred_df["v2b_iou"].mean()),
        "v2a_mean_precision": float(pred_df["v2a_precision"].mean()),
        "v2b_mean_precision": float(pred_df["v2b_precision"].mean()),
        "v2a_mean_recall": float(pred_df["v2a_recall"].mean()),
        "v2b_mean_recall": float(pred_df["v2b_recall"].mean()),
        "v2a_mean_specificity": float(pred_df["v2a_specificity"].mean()),
        "v2b_mean_specificity": float(pred_df["v2b_specificity"].mean()),
        "v2a_mean_pixel_accuracy": float(pred_df["v2a_pixel_accuracy"].mean()),
        "v2b_mean_pixel_accuracy": float(pred_df["v2b_pixel_accuracy"].mean()),
        "cases_improved": int((pred_df["comparison_status"] == "improved").sum()),
        "cases_worsened": int((pred_df["comparison_status"] == "worsened").sum()),
        "cases_unchanged": int((pred_df["comparison_status"] == "unchanged").sum())
    }

    # Statistical significance
    ttest_res = stats.ttest_rel(pred_df["v2b_dice"], pred_df["v2a_dice"])
    wilcoxon_res = stats.wilcoxon(pred_df["v2b_dice"], pred_df["v2a_dice"])
    overall_m["paired_ttest_t_stat"] = float(ttest_res.statistic)
    overall_m["paired_ttest_pvalue"] = float(ttest_res.pvalue)
    overall_m["wilcoxon_stat"] = float(wilcoxon_res.statistic)
    overall_m["wilcoxon_pvalue"] = float(wilcoxon_res.pvalue)

    # Breakdown by Abnormality
    abnorm_m = {}
    for ab, group in pred_df.groupby("abnormality_type"):
        abnorm_m[ab] = {
            "count": len(group),
            "v2a_mean_dice": float(group["v2a_dice"].mean()),
            "v2b_mean_dice": float(group["v2b_dice"].mean()),
            "mean_dice_difference": float(group["dice_difference"].mean()),
            "v2a_mean_iou": float(group["v2a_iou"].mean()),
            "v2b_mean_iou": float(group["v2b_iou"].mean()),
            "v2a_mean_recall": float(group["v2a_recall"].mean()),
            "v2b_mean_recall": float(group["v2b_recall"].mean()),
            "cases_improved": int((group["comparison_status"] == "improved").sum()),
            "cases_worsened": int((group["comparison_status"] == "worsened").sum()),
            "cases_unchanged": int((group["comparison_status"] == "unchanged").sum())
        }

    # Breakdown by Pathology
    path_m = {}
    for path, group in pred_df.groupby("pathology"):
        path_m[path] = {
            "count": len(group),
            "v2a_mean_dice": float(group["v2a_dice"].mean()),
            "v2b_mean_dice": float(group["v2b_dice"].mean()),
            "mean_dice_difference": float(group["dice_difference"].mean()),
            "v2a_mean_iou": float(group["v2a_iou"].mean()),
            "v2b_mean_iou": float(group["v2b_iou"].mean()),
            "v2a_mean_recall": float(group["v2a_recall"].mean()),
            "v2b_mean_recall": float(group["v2b_recall"].mean()),
            "cases_improved": int((group["comparison_status"] == "improved").sum()),
            "cases_worsened": int((group["comparison_status"] == "worsened").sum()),
            "cases_unchanged": int((group["comparison_status"] == "unchanged").sum())
        }

    # Breakdown by ROI Bins
    roi_m = {}
    for rbin, group in pred_df.groupby("experimental_roi_bin"):
        roi_m[rbin] = {
            "count": len(group),
            "v2a_mean_dice": float(group["v2a_dice"].mean()),
            "v2b_mean_dice": float(group["v2b_dice"].mean()),
            "mean_dice_difference": float(group["dice_difference"].mean()),
            "v2a_mean_iou": float(group["v2a_iou"].mean()),
            "v2b_mean_iou": float(group["v2b_iou"].mean()),
            "v2a_mean_recall": float(group["v2a_recall"].mean()),
            "v2b_mean_recall": float(group["v2b_recall"].mean()),
            "cases_improved": int((group["comparison_status"] == "improved").sum()),
            "cases_worsened": int((group["comparison_status"] == "worsened").sum()),
            "cases_unchanged": int((group["comparison_status"] == "unchanged").sum())
        }

    test_metrics = {
        "experiment": "V2-B High-Resolution Multi-Scale U-KAN Test Evaluation",
        "checkpoint_evaluated": "models/v2b/segmentation/ukan_v2b_best.pth",
        "best_epoch": 29,
        "overall_metrics": overall_m,
        "by_abnormality": abnorm_m,
        "by_pathology": path_m,
        "by_experimental_roi_area_bin": roi_m
    }

    # Save metrics JSONs
    metrics_json_path = os.path.join(output_dir, "v2b_test_metrics.json")
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(test_metrics, f, indent=2)

    comp_metrics_path = os.path.join(output_dir, "v2a_vs_v2b_test_comparison_metrics.json")
    with open(comp_metrics_path, "w", encoding="utf-8") as f:
        json.dump(test_metrics, f, indent=2)

    logger.info(f"Saved test metrics to '{metrics_json_path}'.")

    # 5. Generate Figures
    # A. Dice Difference Distribution
    plt.figure(figsize=(9, 5))
    plt.hist(pred_df["dice_difference"], bins=40, color="#2b5c8f", edgecolor="black", alpha=0.85)
    plt.axvline(overall_m["mean_dice_difference"], color="#e63946", linestyle="--", linewidth=2,
                label=f"Mean Diff: {overall_m['mean_dice_difference']:+.4f}")
    plt.axvline(0, color="gray", linestyle=":", linewidth=1.5)
    plt.title("V2-A vs V2-B Test Dice Difference Distribution (N=525)", fontsize=12, fontweight="bold")
    plt.xlabel("Dice Difference (V2-B - V2-A)", fontsize=11)
    plt.ylabel("Number of Scans", fontsize=11)
    plt.legend(fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "v2a_vs_v2b_test_dice_diff.png"), dpi=300)
    plt.close()

    # B. Category Comparison Bar Chart
    categories = ["Overall", "Mass", "Calcification", "Small (<500px)", "Medium (500-2k)", "Large (>2k)"]
    v2a_vals = [
        overall_m["v2a_mean_dice"],
        abnorm_m.get("MASS", {}).get("v2a_mean_dice", 0),
        abnorm_m.get("CALCIFICATION", {}).get("v2a_mean_dice", 0),
        roi_m.get("Small (<500 px)", {}).get("v2a_mean_dice", 0),
        roi_m.get("Medium (500-2000 px)", {}).get("v2a_mean_dice", 0),
        roi_m.get("Large (>2000 px)", {}).get("v2a_mean_dice", 0)
    ]
    v2b_vals = [
        overall_m["v2b_mean_dice"],
        abnorm_m.get("MASS", {}).get("v2b_mean_dice", 0),
        abnorm_m.get("CALCIFICATION", {}).get("v2b_mean_dice", 0),
        roi_m.get("Small (<500 px)", {}).get("v2b_mean_dice", 0),
        roi_m.get("Medium (500-2000 px)", {}).get("v2b_mean_dice", 0),
        roi_m.get("Large (>2000 px)", {}).get("v2b_mean_dice", 0)
    ]

    x = np.arange(len(categories))
    width = 0.35

    plt.figure(figsize=(11, 5.5))
    plt.bar(x - width/2, v2a_vals, width, label="V2-A Baseline U-KAN", color="#6c757d", edgecolor="black")
    plt.bar(x + width/2, v2b_vals, width, label="V2-B Multi-Scale U-KAN", color="#1d3557", edgecolor="black")
    plt.xticks(x, categories, fontsize=10, fontweight="bold")
    plt.ylabel("Mean Dice Coefficient", fontsize=11)
    plt.title("V2-A vs V2-B Test Performance Across Diagnostic Strata (N=525)", fontsize=13, fontweight="bold")
    plt.legend(fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.4, axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "v2a_vs_v2b_test_category_comparison.png"), dpi=300)
    plt.close()

    # 6. Generate 7 Qualitative Test Figures
    logger.info("Generating 7 unique qualitative test case studies...")
    test_meta_map = {row["case_id"]: row for _, row in test_df.iterrows()}

    selected_test_cases = []

    # 1. Strong Improvement
    cand1 = pred_df.sort_values("dice_difference", ascending=False)
    case1 = cand1.iloc[0]
    selected_test_cases.append((case1["case_id"], "1_strong_improvement", "Strong V2-B Test Improvement"))

    # 2. Similar Result (|diff| < 0.01 and dice > 0.15)
    cand2 = pred_df[(pred_df["dice_difference"].abs() < 0.01) & (pred_df["v2b_dice"] > 0.15) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case2 = cand2.iloc[0] if len(cand2) > 0 else pred_df.iloc[10]
    selected_test_cases.append((case2["case_id"], "2_similar_result", "Similar V2-A / V2-B Test Result"))

    # 3. Regression / Failure Case
    cand3 = pred_df[(pred_df["dice_difference"] < -0.05) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case3 = cand3.sort_values("dice_difference", ascending=True).iloc[0] if len(cand3) > 0 else pred_df.sort_values("v2b_dice").iloc[0]
    selected_test_cases.append((case3["case_id"], "3_regression_failure", "V2-B Test Regression / Failure Case"))

    # 4. Small Calcification (<500 px)
    cand4 = pred_df[(pred_df["abnormality_type"].str.contains("CALC")) & (pred_df["gt_roi_area_px"] < 500) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case4 = cand4.sort_values("v2b_dice", ascending=False).iloc[0] if len(cand4) > 0 else pred_df[pred_df["abnormality_type"].str.contains("CALC")].iloc[0]
    selected_test_cases.append((case4["case_id"], "4_small_calcification", "Small Test Microcalcification Cluster (<500 px)"))

    # 5. Mass Lesion
    cand5 = pred_df[(pred_df["abnormality_type"].str.contains("MASS")) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case5 = cand5.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_test_cases.append((case5["case_id"], "5_mass_lesion", "Circumscribed / Spiculated Test Mass Lesion"))

    # 6. Benign Pathology
    cand6 = pred_df[(pred_df["pathology"].str.contains("BENIGN")) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case6 = cand6.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_test_cases.append((case6["case_id"], "6_benign_lesion", "Benign Test Pathology Lesion"))

    # 7. Malignant Pathology
    cand7 = pred_df[(pred_df["pathology"].str.contains("MALIGNANT")) & (~pred_df["case_id"].isin([k[0] for k in selected_test_cases]))]
    case7 = cand7.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_test_cases.append((case7["case_id"], "7_malignant_lesion", "Malignant Test Invasive Lesion"))

    qual_records = []
    cache_dir = "data/cache/segmentation_512"

    for case_id, file_slug, case_title in selected_test_cases:
        row = pred_df[pred_df["case_id"] == case_id].iloc[0]
        meta = test_meta_map.get(case_id, {})

        cache_path = os.path.join(cache_dir, f"{case_id}.npz")
        data = np.load(cache_path)
        img_prep = data["image"].astype(np.float32)
        gt_mask = data["mask"].astype(np.float32)

        raw_img_path = str(meta.get("image_path", ""))
        if os.path.exists(raw_img_path):
            raw_pil = Image.open(raw_img_path).convert("L").resize((512, 512))
            raw_img = np.array(raw_pil, dtype=np.float32) / 255.0
        else:
            raw_img = img_prep.copy()

        img_tensor = torch.from_numpy(img_prep).unsqueeze(0).unsqueeze(0).to(device)
        with torch.no_grad():
            v2a_p = (torch.sigmoid(v2a_model(img_tensor))[0, 0].cpu().numpy() >= 0.5).astype(np.float32)
            v2b_p = (torch.sigmoid(v2b_model(img_tensor))[0, 0].cpu().numpy() >= 0.5).astype(np.float32)

        overlay = create_overlay(img_prep, gt_mask, v2b_p)

        fig, axes = plt.subplots(1, 6, figsize=(24, 4.5))
        axes[0].imshow(raw_img, cmap="bone")
        axes[0].set_title(f"(1) Raw Mammogram\nNative Intensity", fontsize=10, fontweight="bold")
        axes[0].axis("off")

        axes[1].imshow(img_prep, cmap="bone")
        axes[1].set_title(f"(2) Preprocessed\n(Wiener + CLAHE)", fontsize=10, fontweight="bold")
        axes[1].axis("off")

        axes[2].imshow(gt_mask, cmap="gray")
        axes[2].set_title(f"(3) Ground Truth\n(Area: {int(row['gt_roi_area_px'])} px)", fontsize=10, fontweight="bold")
        axes[2].axis("off")

        axes[3].imshow(v2a_p, cmap="hot")
        axes[3].set_title(f"(4) V2-A Baseline\n(Dice: {row['v2a_dice']:.4f})", fontsize=10, fontweight="bold")
        axes[3].axis("off")

        axes[4].imshow(v2b_p, cmap="hot")
        axes[4].set_title(f"(5) V2-B Multi-Scale\n(Dice: {row['v2b_dice']:.4f}, \u0394: {row['dice_difference']:+.4f})", fontsize=10, fontweight="bold")
        axes[4].axis("off")

        axes[5].imshow(overlay)
        axes[5].set_title(f"(6) V2-B Overlay\n(Green: GT, Red: Pred, Y: Overlap)", fontsize=10, fontweight="bold")
        axes[5].axis("off")

        plt.suptitle(
            f"Test Case Study: {case_title} | ID: {case_id} | Patient: {row['patient_id']} | "
            f"Abnormality: {row['abnormality_type']} | Pathology: {row['pathology']}\n"
            f"V2-A Dice: {row['v2a_dice']:.4f} -> V2-B Dice: {row['v2b_dice']:.4f} (Difference: {row['dice_difference']:+.4f})",
            fontsize=12, fontweight="bold", y=1.05
        )
        plt.tight_layout()
        save_path = os.path.join(fig_dir, f"v2b_test_case_{file_slug}_{case_id}.png")
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close()

        qual_records.append({
            "case_study_title": case_title,
            "case_id": case_id,
            "patient_id": str(row["patient_id"]),
            "abnormality_type": str(row["abnormality_type"]),
            "pathology": str(row["pathology"]),
            "gt_roi_area_px": int(row["gt_roi_area_px"]),
            "v2a_dice": float(row["v2a_dice"]),
            "v2b_dice": float(row["v2b_dice"]),
            "dice_difference": float(row["dice_difference"]),
            "figure_path": save_path
        })
        logger.info(f"Generated qualitative test figure: {save_path}")

    with open(os.path.join(output_dir, "v2b_test_qualitative_cases.json"), "w", encoding="utf-8") as f:
        json.dump(qual_records, f, indent=2)

    logger.info("Test evaluation complete.")
    return overall_m, abnorm_m, path_m, roi_m, qual_records


if __name__ == "__main__":
    run_test_evaluation()
