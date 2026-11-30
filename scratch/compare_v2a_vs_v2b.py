"""
================================================================================
V2-A vs V2-B Paired Validation Comparison Engine (N=541 scans)
================================================================================
Evaluates frozen V2-A U-KAN and newly trained V2-B MultiScaleUKAN on the exact same
541 validation scans (235 patients) to perform rigorous paired per-case comparisons.
Outputs:
- results/v2b/segmentation/v2a_vs_v2b_validation.csv
- results/v2b/segmentation/v2a_vs_v2b_comparison_metrics.json
- results/v2b/segmentation/figures/v2a_vs_v2b_dice_difference.png
- results/v2b/segmentation/figures/v2a_vs_v2b_category_comparison.png
"""

import os
import sys
import json
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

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
logger = logging.getLogger("V2A_V2B_Compare")


def run_paired_comparison():
    set_seed(42)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    v1_v2a_ukan_path = "models/ukan_best.pth"
    v2b_ukan_path = "models/v2b/segmentation/ukan_v2b_best.pth"

    if not os.path.exists(v1_v2a_ukan_path):
        raise FileNotFoundError(f"Missing V1/V2-A U-KAN checkpoint: {v1_v2a_ukan_path}")
    if not os.path.exists(v2b_ukan_path):
        raise FileNotFoundError(f"Missing V2-B U-KAN checkpoint: {v2b_ukan_path}")

    # Load validation dataset
    val_df = pd.read_csv("data/processed/verified_val.csv")
    val_seg = val_df[val_df["is_valid_for_segmentation"] == True].copy().reset_index(drop=True)
    logger.info(f"Loaded {len(val_seg)} validation cases for paired comparison.")

    val_ds = MammographySegmentationDatasetV2B(val_seg, is_training=False, preload_to_ram=True)
    val_loader = DataLoader(val_ds, batch_size=4, shuffle=False)

    # 1. Evaluate V2-A (Frozen baseline U-KAN)
    logger.info(f"Evaluating Frozen V2-A Baseline U-KAN from '{v1_v2a_ukan_path}'...")
    v2a_model = UKAN().to(device)
    v2a_ckpt = torch.load(v1_v2a_ukan_path, map_location=device)
    v2a_state = v2a_ckpt["model_state_dict"] if "model_state_dict" in v2a_ckpt else v2a_ckpt
    v2a_model.load_state_dict(v2a_state)
    v2a_model.eval()

    v2a_dices = []
    v2a_ious = []
    v2a_recalls = []
    v2a_precisions = []

    with torch.no_grad():
        for batch in val_loader:
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)
            with autocast("cuda", dtype=torch.float16):
                logits = v2a_model(images)
                probs = torch.sigmoid(logits).cpu().numpy()
            targets = masks.cpu().numpy()
            for i in range(len(images)):
                m = calculate_segmentation_metrics(probs[i, 0], targets[i, 0], threshold=0.5)
                v2a_dices.append(m["dice"])
                v2a_ious.append(m["iou"])
                v2a_recalls.append(m["recall"])
                v2a_precisions.append(m["precision"])

    del v2a_model
    torch.cuda.empty_cache()

    # 2. Evaluate V2-B (Multi-Scale U-KAN)
    logger.info(f"Evaluating V2-B MultiScaleUKAN from '{v2b_ukan_path}'...")
    v2b_model = MultiScaleUKAN().to(device)
    v2b_ckpt = torch.load(v2b_ukan_path, map_location=device)
    v2b_state = v2b_ckpt["model_state_dict"] if "model_state_dict" in v2b_ckpt else v2b_ckpt
    v2b_model.load_state_dict(v2b_state)
    v2b_model.eval()

    v2b_dices = []
    v2b_ious = []
    v2b_recalls = []
    v2b_precisions = []
    gt_areas = []

    with torch.no_grad():
        for batch in val_loader:
            images = batch["image"].to(device)
            masks = batch["mask"].to(device)
            with autocast("cuda", dtype=torch.float16):
                logits = v2b_model(images)
                probs = torch.sigmoid(logits).cpu().numpy()
            targets = masks.cpu().numpy()
            for i in range(len(images)):
                m = calculate_segmentation_metrics(probs[i, 0], targets[i, 0], threshold=0.5)
                v2b_dices.append(m["dice"])
                v2b_ious.append(m["iou"])
                v2b_recalls.append(m["recall"])
                v2b_precisions.append(m["precision"])
                gt_areas.append(int(np.sum(targets[i, 0] > 0.5)))

    del v2b_model
    torch.cuda.empty_cache()

    # 3. Construct Paired DataFrame
    paired_rows = []
    for i in range(len(val_seg)):
        row = val_seg.iloc[i]
        case_id = str(row["case_id"])
        abnormality = str(row.get("abnormality_type", ""))
        pathology = str(row.get("pathology", ""))
        gt_a = gt_areas[i]

        if gt_a < 500:
            roi_bin = "Small (<500 px)"
        elif gt_a <= 2000:
            roi_bin = "Medium (500-2000 px)"
        else:
            roi_bin = "Large (>2000 px)"

        d_v2a = v2a_dices[i]
        d_v2b = v2b_dices[i]
        diff_dice = d_v2b - d_v2a

        if diff_dice > 0.01:
            outcome = "Improved (+)"
        elif diff_dice < -0.01:
            outcome = "Worsened (-)"
        else:
            outcome = "Unchanged (~)"

        paired_rows.append({
            "case_id": case_id,
            "patient_id": str(row.get("patient_id", "")),
            "abnormality_type": abnormality,
            "pathology": pathology,
            "gt_roi_area_px": gt_a,
            "experimental_roi_bin": roi_bin,
            "v2a_dice": d_v2a,
            "v2b_dice": d_v2b,
            "dice_difference": diff_dice,
            "v2a_iou": v2a_ious[i],
            "v2b_iou": v2b_ious[i],
            "iou_difference": v2b_ious[i] - v2a_ious[i],
            "v2a_recall": v2a_recalls[i],
            "v2b_recall": v2b_recalls[i],
            "recall_difference": v2b_recalls[i] - v2a_recalls[i],
            "outcome": outcome
        })

    paired_df = pd.DataFrame(paired_rows)
    paired_csv_path = "results/v2b/segmentation/v2a_vs_v2b_validation.csv"
    paired_df.to_csv(paired_csv_path, index=False)
    logger.info(f"Saved paired validation CSV to '{paired_csv_path}'.")

    # 4. Statistical Analysis
    diffs = paired_df["dice_difference"].values
    mean_diff = float(np.mean(diffs))
    median_diff = float(np.median(diffs))
    std_diff = float(np.std(diffs))

    # Paired Wilcoxon signed-rank test & paired t-test
    try:
        t_stat, p_val_ttest = stats.ttest_rel(paired_df["v2b_dice"], paired_df["v2a_dice"])
        wilc_stat, p_val_wilcoxon = stats.wilcoxon(paired_df["v2b_dice"], paired_df["v2a_dice"])
    except Exception as e:
        logger.warning(f"Statistical test exception: {e}")
        t_stat, p_val_ttest = 0.0, 1.0
        wilc_stat, p_val_wilcoxon = 0.0, 1.0

    n_improved = int(np.sum(paired_df["outcome"] == "Improved (+)"))
    n_worsened = int(np.sum(paired_df["outcome"] == "Worsened (-)"))
    n_unchanged = int(np.sum(paired_df["outcome"] == "Unchanged (~)"))

    # Stratified Comparisons
    def get_stratified_stats(sub):
        return {
            "count": len(sub),
            "v2a_mean_dice": float(sub["v2a_dice"].mean()),
            "v2b_mean_dice": float(sub["v2b_dice"].mean()),
            "mean_dice_diff": float(sub["dice_difference"].mean()),
            "v2a_mean_recall": float(sub["v2a_recall"].mean()),
            "v2b_mean_recall": float(sub["v2b_recall"].mean()),
            "improved_count": int(np.sum(sub["outcome"] == "Improved (+)")),
            "worsened_count": int(np.sum(sub["outcome"] == "Worsened (-)")),
            "unchanged_count": int(np.sum(sub["outcome"] == "Unchanged (~)"))
        }

    mass_comp = get_stratified_stats(paired_df[paired_df["abnormality_type"].str.lower().str.contains("mass")])
    calc_comp = get_stratified_stats(paired_df[paired_df["abnormality_type"].str.lower().str.contains("calc")])
    small_comp = get_stratified_stats(paired_df[paired_df["experimental_roi_bin"] == "Small (<500 px)"])
    med_comp = get_stratified_stats(paired_df[paired_df["experimental_roi_bin"] == "Medium (500-2000 px)"])
    large_comp = get_stratified_stats(paired_df[paired_df["experimental_roi_bin"] == "Large (>2000 px)"])

    comp_summary = {
        "overall_paired_comparison": {
            "total_cases": len(paired_df),
            "v2a_mean_dice": float(paired_df["v2a_dice"].mean()),
            "v2b_mean_dice": float(paired_df["v2b_dice"].mean()),
            "mean_dice_difference": round(mean_diff, 6),
            "median_dice_difference": round(median_diff, 6),
            "std_dice_difference": round(std_diff, 6),
            "paired_ttest_pvalue": float(p_val_ttest),
            "wilcoxon_pvalue": float(p_val_wilcoxon),
            "cases_improved": n_improved,
            "cases_worsened": n_worsened,
            "cases_unchanged": n_unchanged
        },
        "by_abnormality": {
            "mass": mass_comp,
            "calcification": calc_comp
        },
        "by_experimental_roi_area_bin": {
            "small_lt_500px": small_comp,
            "medium_500_2000px": med_comp,
            "large_gt_2000px": large_comp
        }
    }

    comp_json_path = "results/v2b/segmentation/v2a_vs_v2b_comparison_metrics.json"
    with open(comp_json_path, "w", encoding="utf-8") as f:
        json.dump(comp_summary, f, indent=2)

    # 5. Generate Figures
    fig_dir = "results/v2b/segmentation/figures"
    os.makedirs(fig_dir, exist_ok=True)

    # Plot 1: Dice Difference Histogram
    plt.figure(figsize=(8, 5))
    plt.hist(diffs, bins=35, color="#2b5c8f", edgecolor="black", alpha=0.8)
    plt.axvline(0, color="red", linestyle="--", lw=1.5, label="Zero Difference")
    plt.axvline(mean_diff, color="green", linestyle="-", lw=2, label=f"Mean Diff: {mean_diff:+.4f}")
    plt.xlabel("Dice Difference (V2-B - V2-A)", fontsize=12)
    plt.ylabel("Number of Validation Cases", fontsize=12)
    plt.title("Distribution of Paired Validation Dice Differences (N=541)", fontsize=13, fontweight="bold")
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "v2a_vs_v2b_dice_difference.png"), dpi=300)
    plt.close()

    # Plot 2: Category Comparison Bar Chart
    categories = ["Overall", "Mass", "Calcification", "Small ROI", "Medium ROI", "Large ROI"]
    v2a_vals = [
        paired_df["v2a_dice"].mean(),
        mass_comp["v2a_mean_dice"],
        calc_comp["v2a_mean_dice"],
        small_comp["v2a_mean_dice"],
        med_comp["v2a_mean_dice"],
        large_comp["v2a_mean_dice"]
    ]
    v2b_vals = [
        paired_df["v2b_dice"].mean(),
        mass_comp["v2b_mean_dice"],
        calc_comp["v2b_mean_dice"],
        small_comp["v2b_mean_dice"],
        med_comp["v2b_mean_dice"],
        large_comp["v2b_mean_dice"]
    ]

    x = np.arange(len(categories))
    width = 0.35

    plt.figure(figsize=(10, 5.5))
    plt.bar(x - width/2, v2a_vals, width, label="V2-A Baseline U-KAN", color="#7f7f7f", edgecolor="black")
    plt.bar(x + width/2, v2b_vals, width, label="V2-B Multi-Scale U-KAN", color="#1f77b4", edgecolor="black")
    plt.ylabel("Mean Validation Dice", fontsize=12)
    plt.title("V2-A vs V2-B Validation Dice Comparison by Category (N=541)", fontsize=13, fontweight="bold")
    plt.xticks(x, categories, fontsize=11)
    plt.legend(frameon=True)
    plt.grid(True, alpha=0.3, axis="y")
    plt.tight_layout()
    plt.savefig(os.path.join(fig_dir, "v2a_vs_v2b_category_comparison.png"), dpi=300)
    plt.close()

    logger.info("Saved comparison plots to figures directory.")
    logger.info("=" * 60)
    logger.info("PAIRED COMPARISON SUMMARY:")
    logger.info(f"V2-A Mean Dice: {paired_df['v2a_dice'].mean():.4f} -> V2-B Mean Dice: {paired_df['v2b_dice'].mean():.4f} (Diff: {mean_diff:+.4f})")
    logger.info(f"Improved: {n_improved} | Worsened: {n_worsened} | Unchanged: {n_unchanged}")
    logger.info(f"Mass: V2-A {mass_comp['v2a_mean_dice']:.4f} -> V2-B {mass_comp['v2b_mean_dice']:.4f} (Diff: {mass_comp['mean_dice_diff']:+.4f})")
    logger.info(f"Calcification: V2-A {calc_comp['v2a_mean_dice']:.4f} -> V2-B {calc_comp['v2b_mean_dice']:.4f} (Diff: {calc_comp['mean_dice_diff']:+.4f})")
    logger.info(f"Small ROI (<500px): V2-A {small_comp['v2a_mean_dice']:.4f} -> V2-B {small_comp['v2b_mean_dice']:.4f} (Diff: {small_comp['mean_dice_diff']:+.4f})")
    logger.info("=" * 60)

    return comp_summary


if __name__ == "__main__":
    run_paired_comparison()
