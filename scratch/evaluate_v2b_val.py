"""
================================================================================
V2-B Validation Cohort Evaluation Engine (N=541 scans, 235 patients)
================================================================================
Evaluates frozen V2-B best model on the locked validation set:
- Overall metrics (Dice, IoU, Precision, Recall, Specificity, Pixel Accuracy)
- Abnormality breakdown (Mass vs Calcification)
- Pathology breakdown (Benign vs Malignant)
- Experimental ROI-area bins (Small <500px, Medium 500-2000px, Large >2000px)
- Dice distribution (<0.20, 0.20-0.50, >=0.50)
- Saves: results/v2b/segmentation/v2b_validation_metrics.json
         results/v2b/segmentation/v2b_validation_predictions.csv
"""

import os
import sys
import json
import logging
import pandas as pd
import numpy as np
import torch
from torch.utils.data import DataLoader
from torch.amp import autocast

# Add project root to sys.path
sys.path.insert(0, os.path.abspath("."))

from utils.seed import set_seed
from utils.metrics import calculate_segmentation_metrics
from segmentation.ukan_v2b import MultiScaleUKAN
from segmentation.dataset_v2b import MammographySegmentationDatasetV2B

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(message)s")
logger = logging.getLogger("V2B_ValEval")


def run_validation_evaluation():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    checkpoint_path = "models/v2b/segmentation/ukan_v2b_best.pth"
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint not found at '{checkpoint_path}'")

    logger.info(f"Loading V2-B best checkpoint from '{checkpoint_path}'...")
    checkpoint = torch.save if False else torch.load(checkpoint_path, map_location=device)

    model = MultiScaleUKAN().to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()

    val_df = pd.read_csv("data/processed/verified_val.csv")
    val_seg = val_df[val_df["is_valid_for_segmentation"] == True].copy().reset_index(drop=True)
    logger.info(f"Evaluating {len(val_seg)} validation scans ({val_seg['patient_id'].nunique()} patients)...")

    val_ds = MammographySegmentationDatasetV2B(val_seg, is_training=False, preload_to_ram=True)
    val_loader = DataLoader(val_ds, batch_size=4, shuffle=False)

    predictions = []

    with torch.no_grad():
        for batch_idx, batch in enumerate(val_loader):
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)

            with autocast("cuda", dtype=torch.float16):
                logits = model(images)
                probs = torch.sigmoid(logits).cpu().numpy()

            targets = masks.cpu().numpy()

            for i in range(len(images)):
                idx = batch_idx * 4 + i
                row = val_seg.iloc[idx]
                case_id = str(row["case_id"])
                p = probs[i, 0]
                t = targets[i, 0]

                m = calculate_segmentation_metrics(p, t, threshold=0.5)
                gt_area = int(np.sum(t > 0.5))
                pred_area = int(np.sum(p >= 0.5))

                # Categorize into experimental ROI-area bins
                if gt_area < 500:
                    roi_bin = "Small (<500 px)"
                elif gt_area <= 2000:
                    roi_bin = "Medium (500-2000 px)"
                else:
                    roi_bin = "Large (>2000 px)"

                predictions.append({
                    "case_id": case_id,
                    "patient_id": str(row.get("patient_id", "")),
                    "abnormality_type": str(row.get("abnormality_type", "")),
                    "pathology": str(row.get("pathology", "")),
                    "gt_roi_area_px": gt_area,
                    "pred_roi_area_px": pred_area,
                    "experimental_roi_bin": roi_bin,
                    "dice": m["dice"],
                    "iou": m["iou"],
                    "precision": m["precision"],
                    "recall": m["recall"],
                    "specificity": m["specificity"],
                    "pixel_accuracy": m["pixel_accuracy"]
                })

    pred_df = pd.DataFrame(predictions)
    pred_csv_path = "results/v2b/segmentation/v2b_validation_predictions.csv"
    pred_df.to_csv(pred_csv_path, index=False)
    logger.info(f"Saved validation predictions to '{pred_csv_path}'.")

    # Aggregate summaries
    overall_metrics = {
        "count": len(pred_df),
        "mean_dice": float(pred_df["dice"].mean()),
        "std_dice": float(pred_df["dice"].std()),
        "median_dice": float(pred_df["dice"].median()),
        "mean_iou": float(pred_df["iou"].mean()),
        "mean_precision": float(pred_df["precision"].mean()),
        "mean_recall": float(pred_df["recall"].mean()),
        "mean_specificity": float(pred_df["specificity"].mean()),
        "mean_pixel_accuracy": float(pred_df["pixel_accuracy"].mean())
    }

    # Dice group distribution
    dice_groups = {
        "dice_lt_0_20": int(np.sum(pred_df["dice"] < 0.20)),
        "dice_0_20_to_0_50": int(np.sum((pred_df["dice"] >= 0.20) & (pred_df["dice"] < 0.50))),
        "dice_gte_0_50": int(np.sum(pred_df["dice"] >= 0.50))
    }

    # Stratified breakdowns
    def summarize_group(sub_df):
        return {
            "count": len(sub_df),
            "mean_dice": float(sub_df["dice"].mean()) if len(sub_df) > 0 else 0.0,
            "mean_iou": float(sub_df["iou"].mean()) if len(sub_df) > 0 else 0.0,
            "mean_precision": float(sub_df["precision"].mean()) if len(sub_df) > 0 else 0.0,
            "mean_recall": float(sub_df["recall"].mean()) if len(sub_df) > 0 else 0.0,
            "mean_gt_area_px": float(sub_df["gt_roi_area_px"].mean()) if len(sub_df) > 0 else 0.0
        }

    abnormality_summary = {}
    for ab in ["mass", "calcification"]:
        sub = pred_df[pred_df["abnormality_type"].str.lower().str.contains(ab)]
        abnormality_summary[ab] = summarize_group(sub)

    pathology_summary = {}
    for path in ["benign", "malignant"]:
        sub = pred_df[pred_df["pathology"].str.lower().str.contains(path)]
        pathology_summary[path] = summarize_group(sub)

    roi_bin_summary = {}
    for b in ["Small (<500 px)", "Medium (500-2000 px)", "Large (>2000 px)"]:
        sub = pred_df[pred_df["experimental_roi_bin"] == b]
        roi_bin_summary[b] = summarize_group(sub)

    report_data = {
        "experiment": "V2-B Multi-Scale U-KAN Validation Evaluation",
        "checkpoint_used": checkpoint_path,
        "best_epoch": checkpoint.get("epoch", -1),
        "overall_metrics": overall_metrics,
        "dice_distribution": dice_groups,
        "by_abnormality": abnormality_summary,
        "by_pathology": pathology_summary,
        "by_experimental_roi_area_bin": roi_bin_summary
    }

    metrics_json_path = "results/v2b/segmentation/v2b_validation_metrics.json"
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    logger.info(f"Saved validation metrics JSON to '{metrics_json_path}'.")
    logger.info("=" * 60)
    logger.info("V2-B VALIDATION SUMMARY:")
    logger.info(f"Mean Dice: {overall_metrics['mean_dice']:.4f} | IoU: {overall_metrics['mean_iou']:.4f} | Recall: {overall_metrics['mean_recall']:.4f}")
    logger.info(f"Mass Dice: {abnormality_summary.get('mass', {}).get('mean_dice', 0.0):.4f} (N={abnormality_summary.get('mass', {}).get('count', 0)})")
    logger.info(f"Calcification Dice: {abnormality_summary.get('calcification', {}).get('mean_dice', 0.0):.4f} (N={abnormality_summary.get('calcification', {}).get('count', 0)})")
    logger.info(f"Small ROI Dice: {roi_bin_summary.get('Small (<500 px)', {}).get('mean_dice', 0.0):.4f} (N={roi_bin_summary.get('Small (<500 px)', {}).get('count', 0)})")
    logger.info("=" * 60)

    return report_data


if __name__ == "__main__":
    run_validation_evaluation()
