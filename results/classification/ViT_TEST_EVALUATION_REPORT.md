# Vision Transformer (ViT) Held-Out Test Evaluation Report

**Evaluation Date:** 2026-09-20 11:41:19  
**Model Architecture:** `vit_base_patch16_224` (85.8M parameters)  
**Evaluated Checkpoint:** `C:\Users\sys\Desktop\AI_CANCER_DETECTION\models\vit_best.pth` (Selected Epoch: 14)  
**Checkpoint Integrity:** MD5 `d674ae94f9666d2a4b77ec6a8a63114f` (Verified Unchanged)  
**Seed / Reproducibility:** `42` (Deterministic)  

---

## 1. Executive Summary

This report documents the official held-out test evaluation of the fine-tuned **Vision Transformer (ViT)** binary classifier for breast cancer lesion malignancy detection (Benign `0` vs. Malignant `1`) on the CBIS-DDSM dataset.

The model evaluated is the **optimal validation-selected checkpoint** saved at **Epoch 14** (`models/vit_best.pth`), which achieved the peak validation Macro-F1 score of **0.7126** during training. The test set was held strictly quarantined and unevaluated until this final assessment.

---

## 2. Dataset & Evaluation Cohort

| Dataset Property | Value |
| :--- | :--- |
| **Dataset Source** | CBIS-DDSM (Curated Breast Imaging Subset of DDSM) |
| **Split Type** | Strict Patient-Level Held-Out Split |
| **Total Test Scans Evaluated** | **526** |
| **Unique Test Patients** | **235** |
| **Ground Truth Benign Cases (0)** | **311** (59.13%) |
| **Ground Truth Malignant Cases (1)** | **215** (40.87%) |
| **Excluded / Invalid Samples** | **0** (All 526 test scans evaluated exactly once) |
| **Input Resolution & Normalization** | $3 \times 224 \times 224$, ImageNet Normalization (Mean: `[0.485, 0.456, 0.406]`, Std: `[0.229, 0.224, 0.225]`) |
| **Image Enhancement** | Adaptive Local Wiener Filter + CLAHE ($8\times 8$ grid, clip limit 2.0) |

---

## 3. Official Quantitative Test Results

### Primary Classification Metrics

| Metric | Official Test Value | Percentage | Description / Clinical Significance |
| :--- | :---: | :---: | :--- |
| **Accuracy** | **`0.6521`** | **65.21%** | Overall correct proportion of Benign and Malignant diagnoses |
| **Precision (PPV)** | **`0.5684`** | **56.84%** | Positive Predictive Value: Proportion of predicted cancers that are malignant |
| **Recall / Sensitivity** | **`0.6186`** | **61.86%** | True Positive Rate: Proportion of actual malignant lesions detected |
| **Specificity (TNR)** | **`0.6752`** | **67.52%** | True Negative Rate: Proportion of actual benign cases correctly classified |
| **Binary F1-Score** | **`0.5924`** | **59.24%** | Harmonic mean of Precision and Sensitivity for malignant class |
| **Macro-F1 Score** | **`0.6445`** | **64.45%** | Unweighted mean of Benign F1 and Malignant F1 scores |
| **ROC-AUC** | **`0.6930`** | **69.30%** | Area Under Receiver Operating Characteristic Curve |
| **PR-AUC (AP)** | **`0.6042`** | **60.42%** | Area Under Precision-Recall Curve (Baseline prevalence: 0.4087) |

---

### Detailed Confusion Matrix

| | **Predicted Benign (0)** | **Predicted Malignant (1)** | **Total Ground Truth** |
| :--- | :---: | :---: | :---: |
| **Actual Benign (0)** | **210** (True Negative: 67.5%) | **101** (False Positive: 32.5%) | **311** |
| **Actual Malignant (1)** | **82** (False Negative: 38.1%) | **133** (True Positive: 61.9%) | **215** |
| **Total Predicted** | **292** | **234** | **526** |

---

### Per-Class Detailed Performance Breakdown

```
                     precision    recall  f1-score   support

   Benign (Class 0)     0.7192    0.6752    0.6965       311
Malignant (Class 1)     0.5684    0.6186    0.5924       215

           accuracy                         0.6521       526
          macro avg     0.6438    0.6469    0.6445       526
       weighted avg     0.6575    0.6521    0.6540       526

```

---

## 4. Generated Artifacts & Visualizations

| Artifact Type | File Path | Description |
| :--- | :--- | :--- |
| **Test Predictions CSV** | [`C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_test_predictions.csv`](C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_test_predictions.csv) | Complete per-scan predictions with ground truth, probabilities, and correctness |
| **Test Metrics JSON** | [`C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_test_metrics.json`](C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_test_metrics.json) | Structured machine-readable metrics summary |
| **Confusion Matrix Plot** | [`C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_confusion_matrix.png`](C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_confusion_matrix.png) | Annotated heatmap visualization with raw counts and percentages |
| **ROC Curve Plot** | [`C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_roc_curve.png`](C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_roc_curve.png) | Full Receiver Operating Characteristic curve with AUC |
| **Precision-Recall Plot** | [`C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_pr_curve.png`](C:\Users\sys\Desktop\AI_CANCER_DETECTION\results\classification\test\vit_pr_curve.png) | Precision-Recall curve with AP score vs baseline prevalence |

---

## 5. Integrity & Verification Checklist

- [x] Evaluated strictly on the held-out test split ($N = 526$).
- [x] Zero test data leakage into model training, validation, or checkpoint selection.
- [x] Preprocessing exactly identical to training (Wiener + CLAHE + ImageNet normalization).
- [x] Decision threshold standard ($0.5$ on softmax probability, zero post-hoc threshold tuning on test split).
- [x] `models/vit_best.pth` checksum verified identical before and after evaluation (`d674ae94f9666d2a4b77ec6a8a63114f`).
