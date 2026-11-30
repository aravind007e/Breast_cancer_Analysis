# Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch 2.0+](https://img.shields.io/badge/PyTorch-2.0+-ee4c2c.svg)](https://pytorch.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-ff4b4b.svg)](https://streamlit.io/)
[![License: Academic Research](https://img.shields.io/badge/License-Academic_Research-green.svg)]()

> **IMPORTANT RESEARCH NOTICE:**  
> This software is an experimental academic research prototype developed exclusively for scientific study and peer-reviewed medical AI exploration. It is **NOT** an FDA/CE-cleared clinical diagnostic device. Predictions and attention heatmaps are AI-assisted research outputs and must never replace qualified clinical radiological interpretation.

---

## 📖 Project Overview

This final-year academic project introduces an integrated deep learning framework for computer-aided breast cancer diagnosis on full-field digital mammography (FFDM) from the **CBIS-DDSM** dataset:

1. **Adaptive Wiener Spatial Denoising:** Suppresses sensor quantum mottle and digitization noise while preserving high-frequency microcalcification boundaries.
2. **Contrast-Limited Adaptive Histogram Equalization (CLAHE):** Enhances local tissue density gradients in dense parenchymal regions.
3. **High-Resolution U-KAN Lesion Localization ($768\times 768$):** Leverages Kolmogorov-Arnold Network (KAN) B-spline activation functions with a dedicated high-resolution detail pathway for lesion localization.
4. **Deterministic Machine Connected-Component Proposals:** Extracts and ranks candidate lesion regions using inference-only morphological and confidence metrics.
5. **Multi-Scale Concentric RoI Extraction:** Extracts concentric receptive fields:
   - **Local ($1.2\times$):** Lesion interior & microcalcification architecture
   - **Medium ($1.8\times$):** Perilesional boundary margins
   - **Large ($2.5\times$):** Radiating spiculation & architectural distortion
   - **Context ($4.0\times$):** Background parenchymal density
   - **Calcification Patch:** High-frequency spatial filter
   - **Full-Mammogram Canvas ($224\times 224$):** Global context
6. **MultiScaleViTV6 Joint Classification:** Fuses concentric RoIs, calcification features, and global mammogram context into a $4,608$-dimensional latent representation for Benign vs Malignant classification.
7. **Authentic Vision Transformer Attention Rollout:** Produces interpretable token saliency maps across all 12 transformer layers.

---

## 🏗️ System Architecture & Pipeline Flow

```
Input Mammogram (PNG, JPG, BMP, DICOM)
                ↓
    Adaptive Wiener Filtering (5x5)
                ↓
      CLAHE + Normalization [0, 1]
                ↓
    V6 U-KAN Segmentation (768x768)
                ↓
      Connected Component Proposals
                ↓
    Multi-Scale RoI Extraction (4 Scales)
                ↓
Calcification ROI + Full Mammogram Context
                ↓
  V6 Vision Transformer (Arm C, 4608-dim)
                ↓
  Benign / Malignant Probability Output
                ↓
AI-Assisted Research Prediction & Attention Rollout
```

---

## 🔒 Final Locked Test Evaluation (V6 Benchmark)

Evaluated on the **locked held-out test cohort** ($526$ scans / $235$ patients) with **zero patient leakage**:

| Metric | Locked Test Value | 95% Bootstrap CI |
| :--- | :---: | :---: |
| **Accuracy** | **64.45%** | [60.46% - 68.25%] |
| **Precision (PPV)** | **55.38%** | [49.42% - 61.40%] |
| **Recall / Sensitivity** | **66.98%** | [60.38% - 73.61%] |
| **Specificity** | **62.70%** | [57.14% - 67.88%] |
| **Binary F1-Score** | **60.63%** | — |
| **Macro-F1 Score** | **64.11%** | [59.82% - 67.93%] |
| **ROC-AUC** | **0.7087** | [0.6653 - 0.7522] |
| **PR-AUC** | **0.5975** | [0.5338 - 0.6707] |

### Locked Test Confusion Matrix ($N=526$)
- **True Negatives (TN):** $195$
- **False Positives (FP):** $116$
- **False Negatives (FN):** $71$
- **True Positives (TP):** $144$

---

## 📊 V7 Validation-Only Development

> **Governance Notice:** V7 results are validation-only explorations on the isolated validation cohort ($541$ scans / $235$ patients). The test split was strictly quarantined ($0$ reads). These numbers must **never** be cited as final test performance.

| Arm | Configuration | Val Accuracy (%) | Val Macro-F1 (%) | Val ROC-AUC | Val Sensitivity (%) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **Arm A** | V6 Reference (Single ROI) | 71.90% | 71.05% | 0.7787 | 60.14% |
| **Arm B** | $K=3$ + Frozen ViT Backbone | 71.16% | 70.69% | 0.7671 | 74.88% |
| **Arm C** | $K=3$ + Last 2 ViT Blocks | **78.56%** | **77.13%** | 0.8248 | 68.72% |
| **Arm D** | $K=3$ + Last 4 ViT Blocks | 75.42% | 74.75% | **0.8423** | **75.83%** |
| **Arm E2** | $K=5$ + Last 2 ViT Blocks | 74.68% | 73.74% | 0.8186 | 71.56% |

- **Arm C** achieved the highest validation Accuracy ($78.56\%$) and Macro-F1 ($77.13\%$).
- **Arm D** achieved the highest validation ROC-AUC ($0.8423$) and Sensitivity ($75.83\%$).
- **Arm E2 ($K=5$)** demonstrated that expanding to $5$ proposals did not improve validation performance over the $K=3$ Last-2-block configuration.

---

## 🚀 Installation & Launch Guide

### 1. Environment Setup
```bash
# Clone or navigate to the repository directory
cd AI_CANCER_DETECTION

# Install required dependencies
pip install -r requirements.txt
```

### 2. Verify Checkpoint Integrity & Inference Smoke Test
```bash
python test_app_smoke.py
```

### 3. Launch the Streamlit Research Dashboard
```bash
streamlit run app/app.py
```

Open your browser at `http://localhost:8501`.

---

## 📁 Repository Structure

```
AI_CANCER_DETECTION/
├── app/
│   ├── app.py              # Streamlit interactive multi-page dashboard
│   ├── components.py       # Styling, risk cards, hero headers, flowchart
│   ├── config.py           # Constants, checkpoint paths, MD5s, metrics
│   ├── inference.py        # Checkpoint loader, U-KAN & ViT execution engine
│   ├── preprocessing.py    # Multi-format image loader, Wiener filter, CLAHE
│   └── visualization.py    # Overlays, heatmaps, RoI panels, confusion matrix
├── classification/
│   └── v6/                 # MultiScaleViTV6 model, Top-K proposals, RoI generator
├── segmentation/
│   └── v6/                 # MultiScaleUKANV6 Kolmogorov-Arnold architecture
├── explainability/
│   └── attention.py        # Authentic ViT attention rollout extraction
├── models/                 # Cryptographically locked checkpoints
├── results/                # Locked V6 test reports & V7 validation reports
├── requirements.txt        # Python package dependencies
├── README.md               # Project documentation
└── test_app_smoke.py       # End-to-end verification smoke test
```

---

## 🔐 Model Checkpoint Hashes

- **V6 U-KAN Checkpoint:** `models/v6/segmentation/final/ukan_v6_arm_g_best.pth`  
  `MD5: 68cfc38cfbddd93d6e4a6e692fffbb34`
- **V6 ViT Checkpoint:** `models/v6/classification/vit_v6_arm_c_best.pth`  
  `MD5: 508250cfc1c07af1ea7d81cc2e5a7418`

---

## ⚖️ Academic Safety & Ethical Statement

This platform was built strictly for academic research and education. Predictions should never be utilized as autonomous clinical decisions. Clinical diagnosis must always be established by qualified healthcare professionals.
