# Final End-to-End Evaluation Report: Integrated Breast Cancer Diagnostic Pipeline

**Date:** 2026-09-20 12:08:22  
**Pipeline Architecture:** `Full CBIS-DDSM Mammogram` $\rightarrow$ `Resizing 512x512` $\rightarrow$ `Wiener Filtering (5,5)` $\rightarrow$ `CLAHE (clip 2.5, grid 8x8)` $\rightarrow$ `U-KAN Segmentation` $\rightarrow$ `Predicted ROI Bounding Box Extraction (20% margin)` $\rightarrow$ `ViT Input (3x224x224, ImageNet norm)` $\rightarrow$ `Frozen ViT Classification` $\rightarrow$ `Benign / Malignant Prediction`

---

## 1. Executive Summary & Protocol Adherence Verification

The proposed end-to-end deep learning diagnostic pipeline integrates the **U-KAN** segmentation network with the **Vision Transformer (ViT)** classifier into a completely autonomous, single-pass screening pipeline.

### Verification of Critical Constraints:
1. **Strict Predicted ROI Usage (Zero Ground-Truth Contamination):**  
   - The ViT classifier received **strictly the ROI generated from the U-KAN predicted segmentation mask**.
   - Zero ground-truth radiologist masks or native DICOM crops were fed to the ViT classifier during this end-to-end evaluation.
2. **Frozen Model Weights (Zero Retraining / Modification):**  
   - **U-KAN Checkpoint:** `models/ukan_best.pth` | Size: `150,941,131` bytes | Initial MD5: `3007cd864bb6d78f93d010b5ddeb8f12` | Post-eval MD5: `3007cd864bb6d78f93d010b5ddeb8f12` (**100% Immutable and Unchanged**).  
   - **ViT Checkpoint:** `models/vit_best.pth` | Size: `1,029,790,757` bytes | Initial MD5: `d674ae94f9666d2a4b77ec6a8a63114f` | Post-eval MD5: `d674ae94f9666d2a4b77ec6a8a63114f` (**100% Immutable and Unchanged**).
3. **Fixed Decision Threshold:**  
   - Predictions were generated using the fixed $0.5$ malignant class probability threshold ($P(\text{Malignant}) \ge 0.5$).
   - Zero test-based threshold tuning or hyperparameter calibration was performed on the held-out test cohort.
4. **Cohort Isolation & Patient-Level Integrity:**  
   - Evaluated exactly the **525 valid native-ROI held-out test cohort** spanning **235 unique patients**.
   - The single missing-native-ROI case (`CALCIFICATION_P_01563_RIGHT_MLO_ab2`) was excluded from the primary benchmark in strict accordance with the benchmark definition.

---

## 2. Quantitative Benchmark Results

### A. Stage 1: U-KAN Segmentation Performance (Full Mammogram $\rightarrow$ Lesion Mask)
Evaluated across all 525 primary held-out test mammograms:

| Segmentation Metric | Measured Value | Percentage |
| :--- | :--- | :--- |
| **Mean Dice Coefficient** | `0.1845` | **18.45%** |
| **Mean Intersection-over-Union (IoU / Jaccard)** | `0.1309` | **13.09%** |
| **Mean Precision (Lesion Pixels)** | `0.3226` | **32.26%** |
| **Mean Recall / Sensitivity (Lesion Pixels)** | `0.2669` | **26.69%** |
| **Mean Specificity (Background Pixels)** | `0.9941` | **99.41%** |
| **Mean Pixel Accuracy** | `0.9869` | **98.69%** |

### B. Stage 2: End-to-End ViT Classification Performance (Full Mammogram $\rightarrow$ Benign / Malignant)
Evaluated on the predicted ROIs extracted from Stage 1:

| Classification Metric | End-to-End Value | Standalone Native-ROI Baseline | Absolute Delta |
| :--- | :--- | :--- | :--- |
| **Accuracy** | **52.57%** (`0.5257`) | 65.33% (`0.6533`) | $-12.76\%$ |
| **Precision (Malignant)** | **28.21%** (`0.2821`) | 57.08% (`0.5708`) | $-28.87\%$ |
| **Recall / Sensitivity (Malignant)** | **10.23%** (`0.1023`) | 61.86% (`0.6186`) | $-51.63\%$ |
| **Specificity (Benign)** | **81.94%** (`0.8194`) | 67.74% (`0.6774`) | $+14.20\%$ |
| **Binary F1-Score (Malignant)** | **`0.1502`** | `0.5938` | $-0.4436$ |
| **Macro-F1 Score** | **`0.4106`** | `0.6457` | $-0.2351$ |
| **ROC-AUC** | **`0.3972`** | `0.6940` | $-0.2968$ |
| **PR-AUC (Average Precision)** | **`0.3732`** | `0.6056` | $-0.2324$ |

---

## 3. Detailed Confusion Matrix Analysis

```
=========================================================================
                      PREDICTED BENIGN (0)       PREDICTED MALIGNANT (1)
ACTUAL BENIGN (0)         TN = 254                  FP = 56  
ACTUAL MALIGNANT (1)      FN = 193                  TP = 22  
=========================================================================
```

- **True Negatives (TN):** 254 benign scans correctly classified as benign.
- **False Positives (FP):** 56 benign scans incorrectly flagged as malignant.
- **False Negatives (FN):** 193 malignant scans misclassified as benign.
- **True Positives (TP):** 22 malignant scans correctly identified as malignant.

---

## 4. ROI Extraction Diagnostics & Cascading Dynamics

The automated ROI extractor incorporates a 20% spatial margin. When U-KAN detects a candidate lesion ($\ge 50$ px above threshold 0.5), it extracts the bounding box. When no lesion is detected, the pipeline automatically falls back to central 50% context cropping:

| ROI Diagnostic Category | Count | Percentage | Description |
| :--- | :--- | :--- | :--- |
| **Successful U-KAN Mask Detections** | **453** | **86.29%** | U-KAN detected a coherent lesion candidate $\ge 50$ px. |
| **Fallback ROI Crops (`center_crop`)** | **72** | **13.71%** | Empty or sub-threshold predicted mask; central 50% tissue context cropped. |
| **Total Test Cohort Processed** | **525** | **100.00%** | Zero pipeline crashes or unhandled exceptions. |

### Technical Analysis of Findings:
1. **Segmentation Sensitivity Impact:** U-KAN successfully localized ROIs in 453 cases (86.29%). In 72 cases (13.71%), no reliable mask was found, triggering central fallback crops.
2. **Domain Gap Between Standalone ROI and Predicted ROI:** Because ViT was trained on radiologist-centered crops, feeding predicted crops with imperfect margins or central fallback tissue shifts the feature distribution, biasing ViT toward the majority benign class (Specificity increased to 81.94%, while Recall dropped to 10.23%).
3. **Clinical Implication:** The experiment empirically reveals that autonomous two-stage pipelines require either higher-recall segmentation guidance (e.g. multi-scale proposal generation) or end-to-end joint fine-tuning to mitigate cascading localization errors.

---

## 5. Artifact Manifest

All artifacts are persisted under `results/end_to_end/`:
- `end_to_end_predictions.csv`: Full per-scan results for all 525 test cases.
- `end_to_end_metrics.json`: Aggregated metrics for segmentation, classification, and ROI diagnostics.
- `end_to_end_confusion_matrix.png`: Confusion matrix heatmap.
- `end_to_end_roc_curve.png`: ROC curve for end-to-end classification.
- `end_to_end_pr_curve.png`: Precision-Recall curve for end-to-end classification.
- `qualitative/`: 6-panel diagnostic figures illustrating each step of the pipeline.
