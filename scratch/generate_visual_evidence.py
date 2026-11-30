import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cv2
import torch
from PIL import Image

PROJECT_ROOT = os.path.abspath(".")
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.config import resolve_path
from app.preprocessing import preprocess_mammogram_full
from app.inference import load_v6_pipeline_models, run_complete_inference_pipeline
from app.visualization import create_segmentation_overlay, create_attention_overlay

def generate_visual_comparisons():
    os.makedirs("reports", exist_ok=True)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    bundle, err = load_v6_pipeline_models(device)
    if err:
        print(f"Error loading models: {err}")
        return

    # -------------------------------------------------------------------------
    # 1. PREPROCESSING BEFORE-AND-AFTER COMPARISON (Real Mammogram)
    # -------------------------------------------------------------------------
    case1_path = resolve_path(os.path.join("data", "demo_scans", "case1_mass_malignant.jpg"))
    if not os.path.exists(case1_path):
        print(f"File not found: {case1_path}")
        return

    raw_img = np.array(Image.open(case1_path).convert("L"), dtype=np.float32) / 255.0
    prep = preprocess_mammogram_full(raw_img)

    fig, axes = plt.subplots(2, 4, figsize=(20, 10))
    fig.suptitle("Clinical Mammography Preprocessing Pipeline Verification\nCase: MASS_P_00001_LEFT_CC (Biopsy-Proven Malignant Spiculated Mass)", fontsize=16, fontweight='bold', y=0.98)

    # 1. Raw Input
    axes[0, 0].imshow(prep["original"], cmap="gray")
    axes[0, 0].set_title("(a) Raw FFDM Input Canvas\n[0.0, 1.0] Range", fontsize=12, fontweight='bold')
    axes[0, 0].axis("off")

    # 2. Adaptive Wiener Denoised
    axes[0, 1].imshow(prep["wiener"], cmap="gray")
    axes[0, 1].set_title("(b) 2D Adaptive Wiener Denoised\n(5x5 Local Variance Kernel)", fontsize=12, fontweight='bold')
    axes[0, 1].axis("off")

    # 3. CLAHE Enhanced
    axes[0, 2].imshow(prep["enhanced"], cmap="gray")
    axes[0, 2].set_title("(c) Wiener + CLAHE Enhanced\n(Clip 2.5, 8x8 Grid)", fontsize=12, fontweight='bold')
    axes[0, 2].axis("off")

    # 4. Difference Residual Map (|Enhanced - Raw|)
    diff_map = np.abs(prep["enhanced"] - prep["original"])
    axes[0, 3].imshow(diff_map, cmap="magma")
    axes[0, 3].set_title("(d) Absolute Residual Map\n(|Wiener+CLAHE - Raw Input|)", fontsize=12, fontweight='bold')
    axes[0, 3].axis("off")

    # 5. Lesion Region Zoom: Raw vs Denoised vs CLAHE
    # Crop central lesion area for detailed margin inspection
    h, w = prep["enhanced"].shape
    cy, cx = h // 2, w // 2
    r_crop = prep["original"][max(0, cy-150):min(h, cy+150), max(0, cx-150):min(w, cx+150)]
    w_crop = prep["wiener"][max(0, cy-150):min(h, cy+150), max(0, cx-150):min(w, cx+150)]
    e_crop = prep["enhanced"][max(0, cy-150):min(h, cy+150), max(0, cx-150):min(w, cx+150)]

    axes[1, 0].imshow(r_crop, cmap="gray")
    axes[1, 0].set_title("(e) Lesion Zoom: Raw FFDM\n(Notice High Quantum Mottle)", fontsize=12, fontweight='bold')
    axes[1, 0].axis("off")

    axes[1, 1].imshow(e_crop, cmap="gray")
    axes[1, 1].set_title("(f) Lesion Zoom: Wiener + CLAHE\n(Denoised & Enhanced Margin)", fontsize=12, fontweight='bold')
    axes[1, 1].axis("off")

    # 6. Intensity Histogram & CDF Comparison
    r_vals = prep["original"].ravel()
    e_vals = prep["enhanced"].ravel()
    r_tissue = r_vals[r_vals > 0.05]
    e_tissue = e_vals[e_vals > 0.05]

    axes[1, 2].hist(r_tissue, bins=60, density=True, alpha=0.5, color='gray', label='Raw FFDM')
    axes[1, 2].hist(e_tissue, bins=60, density=True, alpha=0.5, color='teal', label='Wiener + CLAHE')
    axes[1, 2].set_title("(g) Parenchymal Density Distribution", fontsize=12, fontweight='bold')
    axes[1, 2].set_xlabel("Normalized Pixel Intensity")
    axes[1, 2].set_ylabel("Probability Density")
    axes[1, 2].legend(loc="upper right")
    axes[1, 2].grid(True, linestyle="--", alpha=0.4)

    # 7. Horizontal Transect Edge Preservation Analysis
    # Profile along a horizontal line passing through the mass margin
    line_y = cy
    prof_r = prep["original"][line_y, max(0, cx-100):min(w, cx+100)]
    prof_w = prep["wiener"][line_y, max(0, cx-100):min(w, cx+100)]
    prof_e = prep["enhanced"][line_y, max(0, cx-100):min(w, cx+100)]
    x_axis = np.arange(len(prof_r))

    axes[1, 3].plot(x_axis, prof_r, color='gray', linestyle='--', label='Raw (Noisy)', alpha=0.7)
    axes[1, 3].plot(x_axis, prof_w, color='orange', label='Wiener (Smoothed)')
    axes[1, 3].plot(x_axis, prof_e, color='darkgreen', linewidth=1.8, label='Wiener+CLAHE (Sharp)')
    axes[1, 3].set_title("(h) Lesion Margin Edge Profile\n(Noise Attenuation & Gradient Preservation)", fontsize=12, fontweight='bold')
    axes[1, 3].set_xlabel("Transect Position (pixels)")
    axes[1, 3].set_ylabel("Intensity")
    axes[1, 3].legend(loc="upper left")
    axes[1, 3].grid(True, linestyle="--", alpha=0.4)

    plt.tight_layout()
    prep_out_path = os.path.join("reports", "preprocessing_visual_comparison.png")
    plt.savefig(prep_out_path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"Generated preprocessing comparison figure: {prep_out_path}")

    # -------------------------------------------------------------------------
    # 2. END-TO-END SEGMENTATION & ATTENTION ROLLOUT ON 2 CLINICAL CASES
    # -------------------------------------------------------------------------
    fig2, axes2 = plt.subplots(2, 5, figsize=(22, 9))
    fig2.suptitle("End-to-End Diagnostic Pipeline Execution: U-KAN Localization & ViT Attention Rollout", fontsize=16, fontweight='bold', y=0.98)

    demo_cases = [
        ("Case 1 (Malignant Spiculated Mass)", case1_path, "MALIGNANT"),
        ("Case 2 (Benign Circumscribed Mass)", resolve_path(os.path.join("data", "demo_scans", "case2_mass_benign.jpg")), "BENIGN")
    ]

    for row_idx, (case_title, path, gt_label) in enumerate(demo_cases):
        img_arr = np.array(Image.open(path).convert("L"), dtype=np.float32) / 255.0
        res = run_complete_inference_pipeline(img_arr, bundle)

        cls_res = res["classification"]
        p_mal = cls_res["prob_malignant"]
        p_ben = cls_res["prob_benign"]
        pred_label = cls_res["predicted_class"]

        # Col 0: Preprocessed Image
        axes2[row_idx, 0].imshow(res["preprocessing"]["img_512"], cmap="gray")
        axes2[row_idx, 0].set_title(f"{case_title}\nGround Truth: {gt_label}", fontsize=11, fontweight='bold')
        axes2[row_idx, 0].axis("off")

        # Col 1: U-KAN Probability Heatmap
        prob_map = res["segmentation"]["prob_map"]
        axes2[row_idx, 1].imshow(prob_map, cmap="viridis")
        axes2[row_idx, 1].set_title(f"U-KAN Probability Map (768->512)\nMax Prob: {prob_map.max():.3f}", fontsize=11, fontweight='bold')
        axes2[row_idx, 1].axis("off")

        # Col 2: Top-3 Proposals Overlay
        seg_overlay = create_segmentation_overlay(
            res["preprocessing"]["img_512"],
            res["segmentation"]["prob_map"],
            res["proposals"]
        )
        axes2[row_idx, 2].imshow(seg_overlay)
        axes2[row_idx, 2].set_title(f"Top-3 Candidate RoIs\n(Fallback: {res['segmentation']['fallback_flag']})", fontsize=11, fontweight='bold')
        axes2[row_idx, 2].axis("off")

        # Col 3: Primary RoI Crop (1.2x Local Scale)
        primary_crop = res["explainability"]["primary_local_crop"]
        axes2[row_idx, 3].imshow(primary_crop, cmap="gray")
        axes2[row_idx, 3].set_title(f"Primary Local RoI (1.2x)\nLatent Dimension: 4608", fontsize=11, fontweight='bold')
        axes2[row_idx, 3].axis("off")

        # Col 4: 12-Layer ViT Attention Rollout Overlay + Decision Profile
        attn_overlay = create_attention_overlay(
            primary_crop,
            res["explainability"]["attention_map_local"]
        )
        axes2[row_idx, 4].imshow(attn_overlay)
        status_color = "red" if pred_label == "MALIGNANT" else "blue"
        axes2[row_idx, 4].set_title(
            f"ViT Attention Rollout Overlay\nPred: {pred_label} (P_mal={p_mal*100:.1f}%)",
            fontsize=11, fontweight='bold', color=status_color
        )
        axes2[row_idx, 4].axis("off")

    plt.tight_layout()
    diag_out_path = os.path.join("reports", "pipeline_inference_visual_evidence.png")
    plt.savefig(diag_out_path, dpi=200, bbox_inches='tight')
    plt.close(fig2)
    print(f"Generated diagnostic pipeline evidence figure: {diag_out_path}")

if __name__ == "__main__":
    generate_visual_comparisons()
