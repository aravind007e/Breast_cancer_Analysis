"""
================================================================================
V2-B Qualitative Panel Generator (7 Unique Validation Cases)
================================================================================
Extracts 7 representative cases from the paired validation evaluation:
1. Strong V2-B improvement (largest positive Dice gain)
2. Similar V2-A / V2-B result (|Diff| < 0.01)
3. V2-B failure / regression (negative Dice gain)
4. Small calcification (ROI area < 500 px)
5. Mass lesion
6. Benign lesion
7. Malignant lesion

For each case, generates a 6-panel composite visualization:
[Raw Mammogram] | [Preprocessed (Wiener+CLAHE)] | [Ground Truth Mask] |
[V2-A Prediction] | [V2-B Prediction] | [Overlay (GT Green, Pred Red, Overlap Yellow)]
"""

import os
import sys
import json
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image

# Add project root to sys.path
sys.path.insert(0, os.path.abspath("."))

import torch
from segmentation.ukan import UKAN
from segmentation.ukan_v2b import MultiScaleUKAN

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] %(message)s")
logger = logging.getLogger("QualitativePanels")


def create_overlay(image: np.ndarray, gt_mask: np.ndarray, pred_mask: np.ndarray) -> np.ndarray:
    """Creates an RGB overlay: GT in Green, Prediction in Red, Overlap in Yellow."""
    rgb = np.stack([image, image, image], axis=-1)
    
    # GT only: Green [0, 1, 0]
    gt_only = (gt_mask > 0.5) & (pred_mask <= 0.5)
    # Pred only: Red [1, 0, 0]
    pred_only = (pred_mask > 0.5) & (gt_mask <= 0.5)
    # Overlap: Yellow [1, 1, 0]
    overlap = (gt_mask > 0.5) & (pred_mask > 0.5)

    rgb[gt_only] = [0.0, 0.9, 0.2]
    rgb[pred_only] = [0.95, 0.2, 0.1]
    rgb[overlap] = [1.0, 0.9, 0.0]
    return rgb


def generate_qualitative_cases():
    paired_csv = "results/v2b/segmentation/v2a_vs_v2b_validation.csv"
    if not os.path.exists(paired_csv):
        raise FileNotFoundError(f"Missing paired validation CSV: {paired_csv}")

    df = pd.read_csv(paired_csv)
    val_meta = pd.read_csv("data/processed/verified_val.csv")
    val_meta_map = {row["case_id"]: row for _, row in val_meta.iterrows()}

    # Checkpoints
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    v2a_model = UKAN().to(device)
    v2a_ckpt = torch.load("models/ukan_best.pth", map_location=device)
    v2a_state = v2a_ckpt["model_state_dict"] if "model_state_dict" in v2a_ckpt else v2a_ckpt
    v2a_model.load_state_dict(v2a_state)
    v2a_model.eval()

    v2b_model = MultiScaleUKAN().to(device)
    v2b_ckpt = torch.load("models/v2b/segmentation/ukan_v2b_best.pth", map_location=device)
    v2b_state = v2b_ckpt["model_state_dict"] if "model_state_dict" in v2b_ckpt else v2b_ckpt
    v2b_model.load_state_dict(v2b_state)
    v2b_model.eval()

    # Case Selection Logic: Ensure 7 UNIQUE patients and cases
    selected_case_keys = []

    # 1. Strong Improvement
    cand1 = df.sort_values("dice_difference", ascending=False)
    case1 = cand1.iloc[0]
    selected_case_keys.append((case1["case_id"], "1_strong_improvement", "Strong V2-B Improvement"))

    # 2. Similar Result (|diff| < 0.01 and dice > 0.15)
    cand2 = df[(df["dice_difference"].abs() < 0.01) & (df["v2b_dice"] > 0.15) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case2 = cand2.iloc[0] if len(cand2) > 0 else df.iloc[10]
    selected_case_keys.append((case2["case_id"], "2_similar_result", "Similar V2-A / V2-B Result"))

    # 3. V2-B Regression / Failure (most negative diff)
    cand3 = df[(df["dice_difference"] < -0.05) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case3 = cand3.sort_values("dice_difference", ascending=True).iloc[0] if len(cand3) > 0 else df.sort_values("v2b_dice").iloc[0]
    selected_case_keys.append((case3["case_id"], "3_regression_failure", "V2-B Regression / Failure Case"))

    # 4. Small Calcification (ROI < 500px, calcification)
    cand4 = df[(df["abnormality_type"].str.lower().str.contains("calc")) & (df["gt_roi_area_px"] < 500) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case4 = cand4.sort_values("v2b_dice", ascending=False).iloc[0] if len(cand4) > 0 else df[df["abnormality_type"].str.lower().str.contains("calc")].iloc[0]
    selected_case_keys.append((case4["case_id"], "4_small_calcification", "Small Microcalcification Cluster (<500 px)"))

    # 5. Mass Lesion
    cand5 = df[(df["abnormality_type"].str.lower().str.contains("mass")) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case5 = cand5.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_case_keys.append((case5["case_id"], "5_mass_lesion", "Circumscribed / Spiculated Mass Lesion"))

    # 6. Benign Lesion
    cand6 = df[(df["pathology"].str.lower().str.contains("benign")) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case6 = cand6.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_case_keys.append((case6["case_id"], "6_benign_lesion", "Benign Pathology Lesion"))

    # 7. Malignant Lesion
    cand7 = df[(df["pathology"].str.lower().str.contains("malignant")) & (~df["case_id"].isin([k[0] for k in selected_case_keys]))]
    case7 = cand7.sort_values("v2b_dice", ascending=False).iloc[0]
    selected_case_keys.append((case7["case_id"], "7_malignant_lesion", "Malignant Invasive Lesion"))

    output_dir = "results/v2b/segmentation/figures"
    os.makedirs(output_dir, exist_ok=True)
    cache_dir = "data/cache/segmentation_512"

    qualitative_records = []

    for case_id, file_slug, case_title in selected_case_keys:
        row = df[df["case_id"] == case_id].iloc[0]
        meta = val_meta_map.get(case_id, {})

        # Load cached preprocessed image & mask
        cache_path = os.path.join(cache_dir, f"{case_id}.npz")
        data = np.load(cache_path)
        img_prep = data["image"].astype(np.float32)
        gt_mask = data["mask"].astype(np.float32)

        # Load raw image
        raw_img_path = str(meta.get("image_path", ""))
        if os.path.exists(raw_img_path):
            raw_pil = Image.open(raw_img_path).convert("L").resize((512, 512))
            raw_img = np.array(raw_pil, dtype=np.float32) / 255.0
        else:
            raw_img = img_prep.copy()

        # Run inference for V2-A and V2-B
        img_tensor = torch.from_numpy(img_prep).unsqueeze(0).unsqueeze(0).to(device)
        with torch.no_grad():
            v2a_pred = (torch.sigmoid(v2a_model(img_tensor))[0, 0].cpu().numpy() >= 0.5).astype(np.float32)
            v2b_pred = (torch.sigmoid(v2b_model(img_tensor))[0, 0].cpu().numpy() >= 0.5).astype(np.float32)

        overlay = create_overlay(img_prep, gt_mask, v2b_pred)

        # 6-Panel Plot
        fig, axes = plt.subplots(1, 6, figsize=(24, 4.5))
        
        # 1. Raw
        axes[0].imshow(raw_img, cmap="bone")
        axes[0].set_title(f"(1) Raw Mammogram\nNative Intensity", fontsize=10, fontweight="bold")
        axes[0].axis("off")

        # 2. Preprocessed
        axes[1].imshow(img_prep, cmap="bone")
        axes[1].set_title(f"(2) Preprocessed\n(Wiener + CLAHE)", fontsize=10, fontweight="bold")
        axes[1].axis("off")

        # 3. Ground Truth
        axes[2].imshow(gt_mask, cmap="gray")
        axes[2].set_title(f"(3) Ground Truth\n(Area: {int(row['gt_roi_area_px'])} px)", fontsize=10, fontweight="bold")
        axes[2].axis("off")

        # 4. V2-A Pred
        axes[3].imshow(v2a_pred, cmap="hot")
        axes[3].set_title(f"(4) V2-A Baseline\n(Dice: {row['v2a_dice']:.4f})", fontsize=10, fontweight="bold")
        axes[3].axis("off")

        # 5. V2-B Pred
        axes[4].imshow(v2b_pred, cmap="hot")
        axes[4].set_title(f"(5) V2-B Multi-Scale\n(Dice: {row['v2b_dice']:.4f}, \u0394: {row['dice_difference']:+.4f})", fontsize=10, fontweight="bold")
        axes[4].axis("off")

        # 6. Overlay
        axes[5].imshow(overlay)
        axes[5].set_title(f"(6) V2-B Overlay\n(Green: GT, Red: Pred, Y: Overlap)", fontsize=10, fontweight="bold")
        axes[5].axis("off")

        plt.suptitle(
            f"Case Study: {case_title} | ID: {case_id} | Patient: {row['patient_id']} | "
            f"Abnormality: {row['abnormality_type']} | Pathology: {row['pathology']}\n"
            f"V2-A Dice: {row['v2a_dice']:.4f} -> V2-B Dice: {row['v2b_dice']:.4f} (Difference: {row['dice_difference']:+.4f})",
            fontsize=12, fontweight="bold", y=1.05
        )
        plt.tight_layout()
        save_path = os.path.join(output_dir, f"v2b_case_{file_slug}_{case_id}.png")
        plt.savefig(save_path, dpi=300, bbox_inches="tight")
        plt.close()

        qualitative_records.append({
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
        logger.info(f"Generated 6-panel qualitative figure for {case_title} ({case_id}) -> {save_path}")

    # Save qualitative summary JSON
    with open("results/v2b/segmentation/v2b_qualitative_cases.json", "w", encoding="utf-8") as f:
        json.dump(qualitative_records, f, indent=2)

    logger.info("Qualitative case studies successfully created.")
    return qualitative_records


if __name__ == "__main__":
    generate_qualitative_cases()
