"""
================================================================================
Breast Cancer AI Analysis - Streamlit Research & Diagnostic Platform
================================================================================
"Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer,
and U-KAN-Based Medical Image Analysis"

MANDATORY GOVERNANCE:
- Research prototype only, NOT a clinical diagnostic system.
- Locked V6 Held-Out Test Benchmark is the ONLY final test result.
- V7 results are strictly validation-only.
- Strict cryptographic MD5 verification enforced.
================================================================================
"""

import os
import sys
import time
import math
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
import pandas as pd
from PIL import Image
import cv2
import streamlit as st
import torch

# -----------------------------------------------------------------------------
# System Path Initialization & Streamlit Package Resolution Fix
# -----------------------------------------------------------------------------
APP_DIR = os.path.abspath(os.path.dirname(__file__))
CURRENT_ROOT = os.path.abspath(os.path.join(APP_DIR, ".."))

# 1. Remove script directory from sys.path so 'app.py' doesn't shadow the 'app' package
while APP_DIR in sys.path:
    sys.path.remove(APP_DIR)

# 2. Ensure project root is at sys.path[0]
if CURRENT_ROOT not in sys.path:
    sys.path.insert(0, CURRENT_ROOT)

PROJECT_ROOTS = [
    CURRENT_ROOT,
    r"C:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION",
    r"C:\Users\sys\Desktop\AI_CANCER_DETECTION"
]
for root in PROJECT_ROOTS:
    if os.path.exists(root) and root not in sys.path:
        sys.path.append(root)

# 3. Streamlit executes app/app.py as module 'app'. Assign __path__ to make it a package
# and avoid RecursionError or ModuleNotFoundError when submodules import 'from app.config ...'
if "app" in sys.modules and not hasattr(sys.modules["app"], "__path__"):
    sys.modules["app"].__path__ = [APP_DIR]

# Internal Modular Imports
from app.config import (
    UKAN_V6_PATH, VIT_V6_PATH, EXPECTED_MD5, verify_file_md5,
    LOCKED_V6_TEST_METRICS, V7_VALIDATION_ARMS, DATASET_STATS,
    DEMO_SCANS, SAFETY_DISCLAIMER_SHORT, SAFETY_DISCLAIMER_FULL
)
from app.preprocessing import load_image_from_upload, load_demo_scan_image, preprocess_mammogram_full
from app.inference import load_v6_pipeline_models, run_complete_inference_pipeline, ModelBundle
from app.visualization import create_segmentation_overlay, create_attention_overlay, render_confusion_matrix_plot
from app.components import (
    inject_custom_css, render_hero_header, render_safety_disclaimer,
    render_prediction_card, render_pipeline_flowchart
)

# -----------------------------------------------------------------------------
# Streamlit Page Configuration & Design System
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI-Assisted Breast Cancer Image Analysis",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom CSS
inject_custom_css()


# -----------------------------------------------------------------------------
# Cached Model Pipeline Loader
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_cached_models():
    """
    Loads and cryptographically verifies V6 model checkpoints once per session.
    """
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    bundle, err = load_v6_pipeline_models(device)
    return bundle, device, err


# -----------------------------------------------------------------------------
# Main Application
# -----------------------------------------------------------------------------
def main():
    # Sidebar Navigation & Telemetry
    with st.sidebar:
        st.markdown("### 🔬 Medical AI System")
        st.markdown("**Breast Cancer Research Platform**")
        st.caption("Wiener Filtering + U-KAN + Multi-Scale ViT")
        
        st.markdown("---")
        st.markdown("### 🧭 Navigation Menu")
        app_mode = st.radio(
            "Select Section:",
            [
                "🔬 Live Mammogram Analysis",
                "⚙️ Preprocessing",
                "🎯 Segmentation",
                "🔍 ROI Analysis",
                "🧠 Classification",
                "🔮 Explainability",
                "📐 Model Pipeline",
                "🔒 Final Test Results",
                "📊 V7 Validation Results",
                "📚 Dataset Information",
                "ℹ️ About Project"
            ],
            index=0
        )
        
        st.markdown("---")
        st.markdown("### ⚙️ System Telemetry")
        device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU Mode"
        st.markdown(f"**Pipeline:** `V6 Integrated`")
        st.markdown(f"**Compute:** `{device_name}`")
        st.markdown(f"**PyTorch:** `{torch.__version__}`")
        st.markdown(f"**U-KAN Hash:** `Verified MD5`")
        st.markdown(f"**ViT Hash:** `Verified MD5`")
        
        st.markdown("---")
        st.markdown(f"""
        <div style="font-size: 0.76rem; color: #64748b; line-height: 1.4;">
            <b>Mandatory Safety Notice:</b><br>
            {SAFETY_DISCLAIMER_SHORT}
        </div>
        """, unsafe_allow_html=True)

    # Hero Header Across All Pages
    render_hero_header()

    # Load Models
    models, device, load_err = get_cached_models()

    if load_err is not None:
        st.error(f"⚠️ Model Loading Error: {load_err}")
        st.info("Please ensure that verified V6 checkpoints are present in `models/v6/`.")
        return

    # =========================================================================
    # VIEW 1: LIVE MAMMOGRAM ANALYSIS (UPLOAD & PIPELINE EXECUTION)
    # =========================================================================
    if app_mode == "🔬 Live Mammogram Analysis":
        render_safety_disclaimer("banner")
        
        st.markdown("### [Upload Mammogram]")
        st.caption("Supported Formats: PNG, JPG, JPEG, BMP, DICOM")
        
        col_in_a, col_in_b = st.columns([1.1, 0.9])
        raw_image_input = None
        case_metadata = None
        
        with col_in_a:
            st.markdown("#### Option 1: Upload Mammogram File")
            uploaded_file = st.file_uploader(
                "Select a mammogram scan from local drive:",
                type=["png", "jpg", "jpeg", "bmp", "dcm", "dicom"],
                help="Supports 8-bit and 16-bit screening/diagnostic mammography images."
            )
            if uploaded_file is not None:
                try:
                    raw_image_input = load_image_from_upload(uploaded_file)
                    case_metadata = {"name": uploaded_file.name, "source": "User Upload", "gt_mask": None}
                except Exception as e:
                    st.error(f"Failed to load image: {e}")

        with col_in_b:
            st.markdown("#### Option 2: Preloaded Clinical Benchmark Scans")
            demo_choice = st.selectbox(
                "Or evaluate a verified benchmark scan:",
                list(DEMO_SCANS.keys())
            )
            if demo_choice != "Select a preloaded clinical benchmark case...":
                demo_data = DEMO_SCANS[demo_choice]
                loaded_demo = load_demo_scan_image(demo_data)
                if loaded_demo is not None:
                    raw_image_input = loaded_demo
                    case_metadata = {
                        "name": demo_choice,
                        "source": "Curated Benchmark Cohort",
                        "type": demo_data["type"],
                        "ground_truth": demo_data["ground_truth"],
                        "desc": demo_data["desc"],
                        "gt_mask": None
                    }
                else:
                    st.warning("Demo image file path not accessible locally. Please upload an image file above.")

        st.markdown("---")

        if raw_image_input is not None:
            # -------------------------------------------------------------
            # 1. ORIGINAL IMAGE
            # -------------------------------------------------------------
            st.markdown("### 1. ORIGINAL IMAGE")
            col_orig_preview, col_orig_meta = st.columns([1, 1.2])
            with col_orig_preview:
                st.image(
                    raw_image_input,
                    caption=f"Original Mammogram ({raw_image_input.shape[1]} × {raw_image_input.shape[0]} px)",
                    use_container_width=True,
                    clamp=True
                )
            with col_orig_meta:
                st.markdown("#### Scan Metadata & Analysis Plan")
                st.write(f"- **Dimensions:** `{raw_image_input.shape[1]} × {raw_image_input.shape[0]}` pixels")
                st.write(f"- **Source:** `{case_metadata.get('source', 'User Upload')}`")
                if "desc" in case_metadata:
                    st.write(f"- **Clinical Notes:** {case_metadata['desc']}")
                
                run_btn = st.button("🚀 Run Complete AI Pipeline Analysis", type="primary", use_container_width=True)

            if run_btn:
                with st.spinner("Executing Full Research Pipeline (Wiener → CLAHE → U-KAN → Multi-Scale RoI → ViT)..."):
                    res = run_complete_inference_pipeline(
                        raw_image_input,
                        models,
                        ground_truth_mask=case_metadata.get("gt_mask")
                    )

                # -------------------------------------------------------------
                # 2. PREPROCESSING
                # -------------------------------------------------------------
                st.markdown("---")
                st.markdown("### 2. PREPROCESSING")
                st.caption("Noise filtering, adaptive contrast adjustment, and normalized multi-scale tensor generation.")
                
                prep_data = res["preprocessing"]
                p1, p2, p3, p4 = st.columns(4)
                with p1:
                    st.image(prep_data["original"], caption=f"Original ({raw_image_input.shape[1]}×{raw_image_input.shape[0]})", use_container_width=True, clamp=True)
                with p2:
                    st.image(prep_data["wiener"], caption="Wiener Filtered [0, 1]", use_container_width=True, clamp=True)
                with p3:
                    st.image(prep_data["enhanced"], caption="CLAHE Enhanced", use_container_width=True, clamp=True)
                with p4:
                    st.image(prep_data["img_512"], caption="Normalized (512×512)", use_container_width=True, clamp=True)

                # -------------------------------------------------------------
                # 3. U-KAN SEGMENTATION
                # -------------------------------------------------------------
                st.markdown("---")
                st.markdown("### 3. U-KAN SEGMENTATION")
                st.caption("High-Resolution Kolmogorov-Arnold Network Segmentation (768×768 Receptive Field).")
                
                seg_data = res["segmentation"]
                proposals = res["proposals"]
                overlay_img = create_segmentation_overlay(prep_data["img_512"], seg_data["prob_map"], proposals)
                
                u1, u2, u3 = st.columns(3)
                with u1:
                    st.image(prep_data["img_512"], caption="Preprocessed Input Mammogram", use_container_width=True, clamp=True)
                with u2:
                    st.image(seg_data["prob_map"], caption="U-KAN Probability Mask [0.0, 1.0]", use_container_width=True, clamp=True)
                with u3:
                    st.image(overlay_img, caption="Segmentation Overlay + Candidate BBoxes", use_container_width=True)

                # Segmented Metrics / Bounding Box Details
                top_p = proposals[0]
                ymin, xmin, ymax, xmax = top_p['bbox']
                box_w = xmax - xmin
                box_h = ymax - ymin
                
                s_m1, s_m2, s_m3, s_m4 = st.columns(4)
                with s_m1:
                    st.metric("Detected Region", f"ROI #1 ({top_p.get('proposal_source', 'cc')})")
                with s_m2:
                    st.metric("Mask Pixel Area", f"{top_p.get('area', 0)} px")
                with s_m3:
                    st.metric("Bounding Box", f"[{xmin}, {ymin}, {box_w}×{box_h}]")
                with s_m4:
                    if seg_data["dice_score"] is not None:
                        st.metric("Dice Similarity", f"{seg_data['dice_score']:.4f}")
                    else:
                        st.metric("Dice / IoU Metric", "N/A (No GT Mask)")
                
                if seg_data["dice_score"] is None:
                    st.caption("ℹ️ *Notice: Ground-truth Dice and IoU metrics are only computed when validated ground-truth annotation masks are present. No synthetic metrics are fabricated.*")

                # -------------------------------------------------------------
                # 4. ROI ANALYSIS
                # -------------------------------------------------------------
                st.markdown("---")
                st.markdown("### 4. ROI ANALYSIS")
                st.caption("Concentric Receptive Fields (Local 1.2×, Medium 1.8×, Large 2.5×, Context 4.0×) + Calcification Patch + Full Mammogram.")
                
                crops_p1 = res["crops"][0]
                calc_patch = res["calc_patch"]
                
                r1, r2, r3, r4, r5, r6 = st.columns(6)
                with r1:
                    st.image(crops_p1['local'], caption="Local ROI (1.2×)", use_container_width=True, clamp=True)
                with r2:
                    st.image(crops_p1['medium'], caption="Medium ROI (1.8×)", use_container_width=True, clamp=True)
                with r3:
                    st.image(crops_p1['large'], caption="Large ROI (2.5×)", use_container_width=True, clamp=True)
                with r4:
                    st.image(crops_p1['context'], caption="Context ROI (4.0×)", use_container_width=True, clamp=True)
                with r5:
                    st.image(calc_patch, caption="Calcification ROI", use_container_width=True, clamp=True)
                with r6:
                    st.image(prep_data["img_224"], caption="Full Mammogram (224×224)", use_container_width=True, clamp=True)

                # -------------------------------------------------------------
                # 5. CLASSIFICATION
                # -------------------------------------------------------------
                st.markdown("---")
                st.markdown("### 5. CLASSIFICATION")
                
                clf_data = res["classification"]
                pred_class = clf_data["predicted_class"]
                p_benign = clf_data["prob_benign"]
                p_malignant = clf_data["prob_malignant"]
                
                # Render Prediction Card
                render_prediction_card(pred_class, p_malignant, p_benign)
                
                # Probability Bars
                bar_a, bar_b = st.columns(2)
                with bar_a:
                    st.progress(float(p_benign), text=f"Benign Probability: {p_benign*100:.2f}%")
                with bar_b:
                    st.progress(float(p_malignant), text=f"Malignant Probability: {p_malignant*100:.2f}%")

                st.markdown("""
                <div class="disclaimer-box">
                    <b>Research Prototype Safety Notice:</b><br>
                    This is a research prototype and not a medical diagnosis. The output probabilities reflect 
                    algorithmic risk estimation for academic exploration and should never be used for clinical triage.
                </div>
                """, unsafe_allow_html=True)

                # -------------------------------------------------------------
                # 6. EXPLAINABILITY
                # -------------------------------------------------------------
                st.markdown("---")
                st.markdown("### 6. EXPLAINABILITY")
                st.caption("Vision Transformer Self-Attention Rollout Visualizations.")
                
                exp_data = res["explainability"]
                attn_local = exp_data["attention_map_local"]
                local_crop = exp_data["primary_local_crop"]
                attn_overlay = create_attention_overlay(local_crop, attn_local)
                
                e1, e2, e3 = st.columns(3)
                with e1:
                    st.image(local_crop, caption="Original Primary Local ROI", use_container_width=True, clamp=True)
                with e2:
                    st.image(attn_local, caption="ViT Self-Attention Rollout Map", use_container_width=True, clamp=True)
                with e3:
                    st.image(attn_overlay, caption="Attention Saliency Overlay", use_container_width=True)

                st.info(
                    "Highlighted regions represent image areas receiving higher model attention during feature aggregation. "
                    "They should not be interpreted as a clinical diagnosis or definitive pathological margin."
                )

        else:
            st.info("👆 Please upload a mammogram file or select a preloaded clinical benchmark case above to begin.")

    # =========================================================================
    # VIEW 2: PREPROCESSING
    # =========================================================================
    elif app_mode == "⚙️ Preprocessing":
        st.markdown("### ⚙️ Mammography Preprocessing Pipeline")
        st.write("Detailed mathematical and computational breakdown of the preprocessing transformation stages.")
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("""
            #### 1. Adaptive Wiener Filtering
            - **Objective:** Suppresses high-frequency sensor grain, quantum mottle, and digitization noise while preserving subtle microcalcification edges.
            - **Mathematical Formulation:**
              $$\\hat{I}(x, y) = \\mu + \\frac{\\sigma^2 - \\nu^2}{\\sigma^2} (I(x, y) - \\mu)$$
              where $\\mu$ and $\\sigma^2$ are the local window mean and variance ($5\\times 5$), and $\\nu^2$ is the estimated noise variance.
            - **Benefit:** Avoids boundary blurring typical of Gaussian filtering.
            """)
        with c2:
            st.markdown("""
            #### 2. Contrast Limited Adaptive Histogram Equalization (CLAHE)
            - **Objective:** Enhances local parenchymal density gradients across dense fibroglandular tissue.
            - **Parameters:** $8\\times 8$ contextual grid tiles with clip limit $\\tau = 2.5$.
            - **Normalization:** Rescales dynamic range strictly to $[0.0, 1.0]$ with percentile clipping (0.5% - 99.5%) to eliminate radiopaque markers and border artifacts.
            """)

    # =========================================================================
    # VIEW 3: SEGMENTATION
    # =========================================================================
    elif app_mode == "🎯 Segmentation":
        st.markdown("### 🎯 U-KAN Lesion Segmentation Architecture")
        st.write("Kolmogorov-Arnold Network (KAN) non-linear spline representation learning for medical mammography.")

        st.markdown("""
        #### U-KAN Architecture Highlights:
        1. **Kolmogorov-Arnold Theorem Bottleneck:** Replaces standard linear layers with B-spline basis function activations on edges:
           $$\\Phi(x) = w_b b(x) + w_s \\sum_{i} c_i B_i(x)$$
        2. **Multi-Scale Dilated Residual Blocks:** Parallel dilated convolutions ($r = 1, 2, 4$) capturing multi-scale lesions from microcalcification clusters ($<5\\text{mm}$) to large masses ($>30\\text{mm}$).
        3. **Dedicated High-Resolution Detail Branch:** Preserves high-frequency spatial gradients directly from the input resolution.
        4. **Multi-Stage Deep Supervision:** Auxiliary segmentation heads at intermediate decoder stages for stable gradient backpropagation.
        5. **Training Objectives:** Combined Focal Loss + Tversky Boundary-Oriented Loss.
        """)

    # =========================================================================
    # VIEW 4: ROI ANALYSIS
    # =========================================================================
    elif app_mode == "🔍 ROI Analysis":
        st.markdown("### 🔍 Multi-Scale RoI Analysis Strategy")
        st.write("Concentric receptive field sampling and deterministic proposal scoring.")

        st.markdown("""
        #### Concentric Scale Factors:
        - **Local Crop ($1.2\\times$):** High-resolution view of tumor core, internal microcalcification architecture, and nuclear density.
        - **Medium Crop ($1.8\\times$):** Captures immediate invasive margins and peritumoral boundary transitions.
        - **Large Crop ($2.5\\times$):** Captures radiating spiculation, parenchymal architectural distortion, and Cooper's ligament retraction.
        - **Context Crop ($4.0\\times$):** Surrounding fibroglandular background density.
        - **Calcification Patch:** High-frequency spatial filter targeting subtle microcalcifications.
        - **Full Mammogram Context ($224\\times 224$):** Global breast canvas for bilateral asymmetry context.

        #### Deterministic Proposal Scoring:
        Proposals are ranked using only inference-available signals:
        $$\\text{Score} = w_1 \\cdot \\bar{p} + w_2 \\cdot p_{\\text{peak}} + w_3 \\cdot \\log(1 + A) + w_4 \\cdot C_{\\text{compactness}} + w_5 \\cdot \\Delta I$$
        """)

    # =========================================================================
    # VIEW 5: CLASSIFICATION
    # =========================================================================
    elif app_mode == "🧠 Classification":
        st.markdown("### 🧠 Vision Transformer (ViT) Classification")
        st.write("MultiScaleViTV6 joint classification with 4,608-dimensional latent representation fusion.")

        st.markdown("""
        #### Architecture & Feature Aggregation:
        - **Backbone:** Vision Transformer Base (`vit_base_patch16_224`, 12 Transformer layers, 768-dim tokens).
        - **Candidate Softmax Aggregation:** Continuous attention weighting across Top-$K$ proposal candidates per scale.
        - **Fused Representation (4,608-dim):**
          - Local RoI Token ($768$)
          - Medium RoI Token ($768$)
          - Large RoI Token ($768$)
          - Context RoI Token ($768$)
          - Calcification Patch Token ($768$)
          - Full-Mammogram Context Token ($768$)
        - **Classification Head:** $4608 \\rightarrow 1024 \\rightarrow 512 \\rightarrow 128 \\rightarrow 2$ (Benign vs Malignant).
        """)

    # =========================================================================
    # VIEW 6: EXPLAINABILITY
    # =========================================================================
    elif app_mode == "🔮 Explainability":
        st.markdown("### 🔮 Explainability & Attention Rollout")
        st.write("Authentic Vision Transformer Self-Attention Rollout visualization for interpretable AI.")

        st.markdown("""
        #### Attention Rollout Formulation:
        Self-attention rollout tracks information flow across all 12 Transformer layers:
        $$A_{\\text{rollout}} = \\prod_{l=1}^{L} (0.5 \\cdot A_l + 0.5 \\cdot I)$$
        where $A_l$ is the multi-head attention matrix at layer $l$, and $I$ accounts for residual skip connections.

        #### Medical Interpretation Notice:
        - Attention heatmaps illustrate which image tokens contributed most strongly to the classification representation.
        - High attention does **not** equate to pathological proof of malignancy and must be reviewed cautiously by clinical specialists.
        """)

    # =========================================================================
    # VIEW 7: MODEL PIPELINE
    # =========================================================================
    elif app_mode == "📐 Model Pipeline":
        st.markdown("### 📐 End-to-End Model Pipeline")
        render_pipeline_flowchart()

    # =========================================================================
    # VIEW 8: FINAL TEST RESULTS
    # =========================================================================
    elif app_mode == "🔒 Final Test Results":
        st.markdown("### 🔒 Final Locked Test Evaluation")
        
        st.markdown("""
        <div style="background: #0f172a; border-left: 5px solid #0284c7; padding: 16px 20px; border-radius: 8px; color: #e2e8f0; margin-bottom: 24px;">
            <b style="color: #38bdf8; font-size: 1.1rem;">LOCKED V6 TEST RESULT</b><br>
            These results were obtained on the formally locked held-out test split (<b>526 scans / 235 patients</b>) 
            with zero patient leakage. These results were obtained before subsequent V7 validation-only development.
        </div>
        """, unsafe_allow_html=True)

        m = LOCKED_V6_TEST_METRICS
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        with col_m1:
            st.metric("Test Accuracy", f"{m['accuracy']*100:.2f}%")
        with col_m2:
            st.metric("Precision", f"{m['precision']*100:.2f}%")
        with col_m3:
            st.metric("Sensitivity / Recall", f"{m['recall']*100:.2f}%")
        with col_m4:
            st.metric("Specificity", f"{m['specificity']*100:.2f}%")

        col_m5, col_m6, col_m7, col_m8 = st.columns(4)
        with col_m5:
            st.metric("Binary F1 Score", f"{m['binary_f1']*100:.2f}%")
        with col_m6:
            st.metric("Macro-F1 Score", f"{m['macro_f1']*100:.2f}%")
        with col_m7:
            st.metric("ROC-AUC", f"{m['roc_auc']:.4f}")
        with col_m8:
            st.metric("PR-AUC", f"{m['pr_auc']:.4f}")

        st.markdown("---")
        
        col_cm_plot, col_cm_table = st.columns([1, 1.2])
        with col_cm_plot:
            st.markdown("#### Test Confusion Matrix Heatmap")
            fig = render_confusion_matrix_plot(m["confusion_matrix"])
            st.pyplot(fig)
            
        with col_cm_table:
            st.markdown("#### Test Cohort Statistics")
            st.markdown(f"""
            - **Total Test Scans:** `{m['n_scans']}`
            - **Total Test Patients:** `{m['n_patients']}`
            - **Patient Leakage:** `{m['patient_leakage']}`
            - **True Negatives (TN):** `{m['confusion_matrix']['tn']}`
            - **False Positives (FP):** `{m['confusion_matrix']['fp']}`
            - **False Negatives (FN):** `{m['confusion_matrix']['fn']}`
            - **True Positives (TP):** `{m['confusion_matrix']['tp']}`
            """)
            
            st.markdown("#### 95% Bootstrap Confidence Intervals")
            ci_df = pd.DataFrame([
                {"Metric": "Accuracy", "95% CI": m["ci_95"]["accuracy"]},
                {"Metric": "Precision", "95% CI": m["ci_95"]["precision"]},
                {"Metric": "Recall (Sensitivity)", "95% CI": m["ci_95"]["recall"]},
                {"Metric": "Specificity", "95% CI": m["ci_95"]["specificity"]},
                {"Metric": "Macro-F1", "95% CI": m["ci_95"]["macro_f1"]},
                {"Metric": "ROC-AUC", "95% CI": m["ci_95"]["roc_auc"]},
                {"Metric": "PR-AUC", "95% CI": m["ci_95"]["pr_auc"]}
            ])
            st.dataframe(ci_df, use_container_width=True)

    # =========================================================================
    # VIEW 9: V7 VALIDATION RESULTS
    # =========================================================================
    elif app_mode == "📊 V7 Validation Results":
        st.markdown("### 📊 V7 Validation-Only Development")
        
        st.warning(
            "⚠️ **MANDATORY GOVERNANCE NOTICE:** V7 results are validation-only and must NOT be interpreted as final test performance. "
            "The test set was strictly quarantined (0 reads). Never call 78.56% the final test accuracy."
        )

        st.markdown("""
        #### Validation Cohort Overview:
        - **Training Set:** 2,501 scans / 1,096 patients
        - **Validation Set:** 541 scans / 235 patients
        - **Patient Overlap:** 0 (Strict patient-level split)
        - **Test Set Access:** 0 reads
        """)

        # Table of V7 Validation Arms
        v7_table_data = []
        for arm in V7_VALIDATION_ARMS:
            v7_table_data.append({
                "Arm": arm["arm"],
                "Configuration": arm["description"],
                "Accuracy (%)": f"{arm['accuracy']:.2f}",
                "Macro-F1 (%)": f"{arm['macro_f1']:.2f}",
                "ROC-AUC": f"{arm['roc_auc']:.4f}",
                "Sensitivity (%)": f"{arm['sensitivity']:.2f}"
            })
        st.dataframe(pd.DataFrame(v7_table_data), use_container_width=True)

        st.markdown("""
        #### Key Validation Findings & Analysis:
        - **Arm C (K=3 + Last 2 ViT Blocks):** Achieved the highest validation Accuracy (**78.56%**) and Macro-F1 (**77.13%**).
        - **Arm D (K=3 + Last 4 ViT Blocks):** Achieved the highest validation ROC-AUC (**0.8423**) and sensitivity (**75.83%**).
        - **Arm E2 (K=5 + Last 2 ViT Blocks):** K=5 did not improve the validation metrics over the K=3 Last-2-block configuration (**74.68%** accuracy vs 78.56%), indicating candidate saturation and noise susceptibility.
        """)

    # =========================================================================
    # VIEW 10: DATASET INFORMATION
    # =========================================================================
    elif app_mode == "📚 Dataset Information":
        st.markdown("### 📚 CBIS-DDSM Dataset Cohort Information")
        st.write("Curated Breast Imaging Subset of DDSM (Digital Database for Screening Mammography).")

        d = DATASET_STATS
        col_d1, col_d2, col_d3 = st.columns(3)
        with col_d1:
            st.metric("Total Records", f"{d['total_records']}")
        with col_d2:
            st.metric("Total Patients", f"{d['total_patients']}")
        with col_d3:
            st.metric("Patient Overlap", f"{d['patient_overlap']} (Zero Leakage)")

        st.markdown("---")
        
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            st.markdown("#### Patient-Stratified Splits")
            splits_data = [
                {"Split": "Train", "Scans": d["splits"]["train"]["scans"], "Patients": d["splits"]["train"]["patients"], "Percentage": d["splits"]["train"]["pct"]},
                {"Split": "Validation", "Scans": d["splits"]["validation"]["scans"], "Patients": d["splits"]["validation"]["patients"], "Percentage": d["splits"]["validation"]["pct"]},
                {"Split": "Test (Locked)", "Scans": d["splits"]["test"]["scans"], "Patients": d["splits"]["test"]["patients"], "Percentage": d["splits"]["test"]["pct"]}
            ]
            st.dataframe(pd.DataFrame(splits_data), use_container_width=True)

        with col_s2:
            st.markdown("#### Class & Abnormality Distribution")
            cls_data = [
                {"Category": "Benign Cases", "Count": d["class_distribution"]["benign"], "Percentage": d["class_distribution"]["benign_pct"]},
                {"Category": "Malignant Cases", "Count": d["class_distribution"]["malignant"], "Percentage": d["class_distribution"]["malignant_pct"]},
                {"Category": "Calcification Scans", "Count": d["abnormality_types"]["calcification"], "Percentage": "49.9%"},
                {"Category": "Mass Scans", "Count": d["abnormality_types"]["mass"], "Percentage": "50.1%"}
            ]
            st.dataframe(pd.DataFrame(cls_data), use_container_width=True)

        st.markdown("""
        #### Patient-Level Stratification Protocol:
        All scans from a single patient (both CC and MLO views, multiple bilateral projections, and temporal series) 
        were strictly grouped into the same partition. This prevents patient identity leakage and inflated performance metrics.
        """)

    # =========================================================================
    # VIEW 11: ABOUT PROJECT
    # =========================================================================
    elif app_mode == "ℹ️ About Project":
        st.markdown("### ℹ️ About Project & Academic Disclaimers")
        
        render_safety_disclaimer("full")

        st.markdown("""
        #### Final-Year Academic Project:
        **"Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis"**

        #### Key Contributions:
        1. **Adaptive Spatial Noise Denoising:** Wiener filtering targeting mammographic sensor noise while preserving microcalcifications.
        2. **High-Resolution U-KAN Lesion Segmentation:** Kolmogorov-Arnold network spline bottleneck with detail branch.
        3. **Deterministic Top-K Proposal Generation:** Machine connected component extraction scored on area, confidence, compactness, and contrast.
        4. **Multi-Scale Concentric RoI Fusion:** Joint latent representation spanning lesion core, boundary margins, regional context, calcification patches, and full mammogram context.
        5. **Rigorous Data Governance:** Quarantined held-out test split with strict cryptographic checkpoint verification.
        """)


if __name__ == "__main__":
    main()
