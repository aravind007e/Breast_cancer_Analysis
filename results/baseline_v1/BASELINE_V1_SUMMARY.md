# Protected Baseline V1 Summary: Integrated Breast Cancer Diagnosis Pipeline

**Creation Date:** 2026-09-20 12:23:08  
**Project:** Autonomous CBIS-DDSM Breast Cancer Screening Pipeline  
**Version:** Baseline V1 (Official Frozen Benchmark)  

---

## 1. Official Baseline V1 Results Summary

### A. Stage 1: U-KAN Segmentation (Full Mammogram $\rightarrow$ Lesion Mask)
Evaluated across all 525 valid native-ROI test scans on downsampled $512\times512$ enhanced mammograms:

- **Mean Dice Similarity Coefficient (DSC):** `0.1845` (18.45%)
- **Mean Intersection-over-Union (IoU / Jaccard):** `0.1309` (13.09%)
- **Mean Precision (Lesion Pixels):** `0.3226` (32.26%)
- **Mean Recall / Sensitivity (Lesion Pixels):** `0.2669` (26.69%)
- **Mean Specificity (Background Pixels):** `0.9941` (99.41%)
- **Mean Pixel Accuracy:** `0.9869` (98.69%)
- **Successful ROI Detections ($\ge 50$ px):** 453 / 525 (86.29%)
- **Fallback Center Crops ($< 50$ px):** 72 / 525 (13.71%)

---

### B. Stage 2: Standalone Vision Transformer (Native Radiologist ROI Crop Baseline)
Evaluated strictly on radiologist-annotated native DICOM crops ($3\times224\times224$):

- **Accuracy:** `0.6533` (65.33%)
- **Precision (Malignant):** `0.5708` (57.08%)
- **Recall / Sensitivity (Malignant):** `0.6186` (61.86%)
- **Specificity (Benign):** `0.6774` (67.74%)
- **Binary F1-Score:** `0.5938`
- **Macro-F1 Score:** `0.6457`
- **ROC-AUC:** `0.6940`
- **PR-AUC (Average Precision):** `0.6056`
- **Confusion Matrix:** $TN = 210, FP = 100, FN = 82, TP = 133$

---

### C. End-to-End Autonomous Pipeline (U-KAN Predicted ROI $\rightarrow$ Frozen ViT)
Evaluated on the full autonomous pipeline without radiologist guidance:

- **Accuracy:** `0.5257` (52.57%)
- **Precision (Malignant):** `0.2821` (28.21%)
- **Recall / Sensitivity (Malignant):** `0.1023` (10.23%)
- **Specificity (Benign):** `0.8194` (81.94%)
- **Binary F1-Score:** `0.1502`
- **Macro-F1 Score:** `0.4106`
- **ROC-AUC:** `0.3972`
- **PR-AUC (Average Precision):** `0.3732`

---

## 2. Official End-to-End Confusion Matrix & Test Cohort

```
========================================================================================
                                    PREDICTED BENIGN (0)       PREDICTED MALIGNANT (1)
ACTUAL BENIGN (0)   [N = 310]             TN = 254                    FP =  56
ACTUAL MALIGNANT (1)[N = 215]             FN = 193                    TP =  22
========================================================================================
TOTAL EVALUATED: 525 scans across 235 unique patients
```

- **Total Test Cohort:** Exactly 525 valid native-ROI scans across 235 unique patients.
- **Excluded Sample:** 1 sample (`CALCIFICATION_P_01563_RIGHT_MLO_ab2`) excluded due to missing native DICOM crop metadata in the original CBIS-DDSM dataset.

---

## 3. Data Integrity & Model Governance Protocol

To maintain scientific rigor and prevent data leakage:

1. **U-KAN Checkpoint is Frozen:**
   - Path: `models/ukan_best.pth`
   - File Size: `150,941,131` bytes
   - SHA-256 / MD5: `3007cd864bb6d78f93d010b5ddeb8f12`
   - Status: Read-Only / Immutable
2. **ViT Checkpoint is Frozen:**
   - Path: `models/vit_best.pth`
   - File Size: `1,029,790,757` bytes
   - SHA-256 / MD5: `d674ae94f9666d2a4b77ec6a8a63114f`
   - Status: Read-Only / Immutable
3. **Locked Test Set:**
   - The 525-scan patient-level test cohort is permanently quarantined.
   - **Zero test samples** may be used in training, validation, or prompt tuning in future development.
   - **Zero test labels** may be accessed for threshold optimization or hyperparameter selection.
4. **Immutability of Baseline V1:**
   - All results recorded in `results/baseline_v1/` and `results/end_to_end/` represent the fixed historical baseline.
5. **Isolation of Future V2 Experiments:**
   - All future experiments (e.g. multi-scale calcification segmentation, jittered ViT training, ROI-Align joint optimization) must save checkpoints under `models/v2/` (or distinct names such as `models/ukan_v2.pth`, `models/vit_v2.pth`) and output evaluation results under `results/v2/`.

---

## 4. Snapshot File Manifest

The `results/baseline_v1/` repository contains:
- `BASELINE_V1_SUMMARY.md` — This official governance and metrics summary.
- `baseline_v1_metrics.json` — Machine-readable consolidated metrics.
- `end_to_end/` — Snapshot of `end_to_end_predictions.csv`, `end_to_end_metrics.json`, confusion matrix, ROC/PR curves, and evaluation report.
- `error_analysis/` — Snapshot of `error_analysis_report.md`, sub-cohort CSVs, false positive/negative cases, and diagnostic distribution plots.
- `standalone_vit/` — Snapshot of standalone ViT evaluation predictions, metrics, confusion matrix, and report.
- `segmentation/` — Snapshot of U-KAN training history, curves, and test metrics.
- `preprocessing/` — Snapshot of enhancement and normalization verification reports.
