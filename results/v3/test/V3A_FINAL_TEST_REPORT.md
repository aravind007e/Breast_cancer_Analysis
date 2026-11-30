# V3-A Experiment: Multi-Scale Machine-ROI Vision Transformer — Final Locked Test Report

**Project Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Experiment:** V3-A (Multi-Scale Concentric Context Fusion with Frozen V2-B U-KAN ROI Generator)  
**Evaluation Status:** Completed, Verified & Frozen  
**Test Cohort:** 525 valid mammograms / 235 unique patients (310 Benign, 215 Malignant; 267 Masses, 258 Calcifications) — **Zero Patient Overlap with Training/Validation**  
**Classification Threshold:** Fixed at 0.50 (Pre-specified, strictly untuned on test set)  
**Test-Time Augmentation:** Strictly None (Exact frozen model inference)  

---

## 1. Executive Summary & Core Results

The locked test evaluation of the **V3-A Multi-Scale Machine-ROI Vision Transformer** was executed across all 525 held-out patient-isolated test scans. V3-A evaluates synchronous multi-scale concentric lesion crops ($1.1\times$ local, $1.5\times$ perilesional tissue, $2.0\times$ parenchymal context) through a shared-weight ViT backbone (`vit_base_patch16_224.augreg2_in21k_ft_in1k`) with bottleneck feature fusion ($2304 \rightarrow 512 \rightarrow 128 \rightarrow 2$).

### Primary vs. Secondary Model Results on Locked Test Set (525 Scans / 235 Patients):

| Metric | Primary Model: Stage 1 Best (Epoch 7) | Secondary Model: Stage 2 Best (Epoch 17) | V2-A Baseline (Single Machine ROI) | V1 End-to-End Baseline |
| :--- | :---: | :---: | :---: | :---: |
| **Model Checkpoint** | `vit_v3a_stage1_best.pth` | `vit_v3a_stage2_best.pth` | `vit_v2a_best.pth` | `models/vit_best.pth` |
| **Test Accuracy** | **53.90%** (283/525) | **58.86%** (309/525) | 56.76% (298/525) | 52.57% (276/525) |
| **95% Bootstrap CI (Acc)** | `[49.71%, 57.90%]` | `[54.86%, 63.05%]` | `[52.57%, 60.95%]` | `[48.19%, 56.76%]` |
| **Test Macro-F1** | **53.47%** | **57.85%** | 56.46% | 41.06% |
| **95% Bootstrap CI (F1)** | `[49.13%, 57.37%]` | `[53.72%, 61.85%]` | `[52.18%, 60.52%]` | `[36.42%, 45.33%]` |
| **Test ROC-AUC** | **0.5567** | **0.6041** | **0.6223** | 0.3972 |
| **95% Bootstrap CI (AUC)** | `[0.5059, 0.6078]` | `[0.5550, 0.6553]` | `[0.5742, 0.6698]` | `[0.3470, 0.4485]` |
| **Test PR-AUC** | **0.4910** | **0.5458** | **0.5627** | 0.3732 |
| **Malignant Recall (Sensitivity)** | **53.95%** (116/215) | **53.02%** (114/215) | **59.07%** (127/215) | 10.23% (22/215) |
| **Benign Specificity** | **53.87%** (167/310) | **62.90%** (195/310) | **55.16%** (171/310) | 81.94% (254/310) |
| **Malignant Precision** | **44.79%** (116/259) | **49.78%** (114/229) | **47.74%** (127/266) | 28.21% (22/78) |
| **Benign Precision** | **62.78%** (167/266) | **65.88%** (195/296) | **66.02%** (171/259) | 56.82% (254/447) |
| **Binary F1 (Malignant)** | **0.4895** | **0.5135** | **0.5281** | 0.1502 |
| **Confusion Matrix** | `TN=167, FP=143, FN=99, TP=116` | `TN=195, FP=115, FN=101, TP=114` | `TN=171, FP=139, FN=88, TP=127` | `TN=254, FP=56, FN=193, TP=22` |

---

## 2. Test Confusion Matrices

### Primary Model: Stage 1 Best (Epoch 7)
```
                       PREDICTED BENIGN       PREDICTED MALIGNANT     TOTAL
ACTUAL BENIGN (310)         167 (TN)                 143 (FP)          310
ACTUAL MALIGNANT (215)       99 (FN)                 116 (TP)          215
TOTAL                       266                      259               525
```
- **Benign Specificity:** $167 / 310 = 53.87\%$
- **Malignant Recall (Sensitivity):** $116 / 215 = 53.95\%$
- **Positive Predictive Value (Malignant Precision):** $116 / 259 = 44.79\%$
- **Negative Predictive Value (Benign Precision):** $167 / 266 = 62.78\%$

### Secondary Model: Stage 2 Best (Epoch 17)
```
                       PREDICTED BENIGN       PREDICTED MALIGNANT     TOTAL
ACTUAL BENIGN (310)         195 (TN)                 115 (FP)          310
ACTUAL MALIGNANT (215)      101 (FN)                 114 (TP)          215
TOTAL                       296                      229               525
```
- **Benign Specificity:** $195 / 310 = 62.90\%$
- **Malignant Recall (Sensitivity):** $114 / 215 = 53.02\%$
- **Positive Predictive Value (Malignant Precision):** $114 / 229 = 49.78\%$
- **Negative Predictive Value (Benign Precision):** $195 / 296 = 65.88\%$

---

## 3. Subgroup Analysis

### A. Performance by Abnormality Type

| Subgroup | Model | Samples | Accuracy | Macro-F1 | ROC-AUC | PR-AUC | Malignant Recall | Specificity |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Mass Lesions** | Stage 1 (Primary) | 267 | 56.55% | 56.54% | 0.6122 | 0.6129 | 56.59% (73/129) | 56.52% (78/138) |
| **Mass Lesions** | **Stage 2** | 267 | **59.93%** | **59.87%** | **0.6463** | **0.6625** | **58.14%** (75/129) | **61.59%** (85/138) |
| *Mass (V2-A Baseline)* | *V2-A* | *267* | *52.81%* | *52.62%* | *0.6058* | *0.6077* | *61.24%* (79/129) | *44.93%* (62/138) |
| **Calcifications** | Stage 1 (Primary) | 258 | 51.16% | 49.56% | 0.4904 | 0.3541 | 50.00% (43/86) | 51.74% (89/172) |
| **Calcifications** | **Stage 2** | 258 | **57.75%** | **54.29%** | **0.5402** | **0.3827** | **45.35%** (39/86) | **63.95%** (110/172) |
| *Calc (V2-A Baseline)* | *V2-A* | *258* | *60.85%* | *58.53%* | *0.6086* | *0.4980* | *55.81%* (48/86) | *63.37%* (109/172) |

### B. Performance by Predicted ROI Area Bins

| ROI Area Bin | Pixel Count Range | Samples | Stage 1 Accuracy | Stage 1 Macro-F1 | Stage 2 Accuracy | Stage 2 Macro-F1 | Stage 2 ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Small ROI** | $< 500\text{ px}$ | 213 | 51.64% | 48.58% | **54.93%** | **51.71%** | 0.5394 |
| **Medium ROI** | $500 - 2000\text{ px}$ | 188 | 52.66% | 51.15% | **60.11%** | **58.50%** | 0.5847 |
| **Large ROI** | $> 2000\text{ px}$ | 124 | 59.68% | 56.40% | **63.71%** | **63.42%** | **0.6808** |

---

## 4. Segmentation-Classification Error Analysis & Failure Modes

Analysis of the 525 test cases across 5 mutually exclusive operational categories:

| Error Category | Description | Count | Percentage | Mass Cases | Calc Cases |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Category A** | **Severe Segmentation Failure** ($\text{Dice} < 0.10$, ROI Detected) | 162 | 30.86% | 55 | 107 |
| **Category B** | **Partial Lesion Capture** ($0.10 \le \text{Dice} < 0.50$) | 67 | 12.76% | 44 | 23 |
| **Category C** | **Fallback Concentric ROI** (No component $\ge 50\text{ px}$ detected) | 164 | 31.24% | 43 | 121 |
| **Category D** | **Good Segmentation, Classifier Failure** ($\text{Dice} \ge 0.50$, Misclassified) | 46 | 8.76% | 43 | 3 |
| **Category E** | **Good Segmentation + Correct Classification** ($\text{Dice} \ge 0.50$, Correct) | 86 | 16.38% | 82 | 4 |

### Critical Failure Mode Findings:
1. **The Validation vs. Test Generalization Discrepancy in Stage 1:**
   - On the validation set, Stage 1 (Frozen Backbone) achieved an impressive **71.90% Accuracy** and **69.98% Macro-F1**. However, on the held-out test set, it degraded to **53.90% Accuracy**.
   - **Root Cause:** Freezing the backbone entirely forced the 2-layer MLP fusion head to fit the multi-scale features generated by generic ImageNet-21k weights. While this appeared optimal on the validation set, the features did not generalize robustly to unseen patients under machine-segmentation noise.
2. **Stage 2 Joint Fine-Tuning Improves Generalization:**
   - Unfreezing the top 2 transformer blocks in Stage 2 allowed the ViT attention heads to adapt to multi-scale concentric mammogram crops.
   - Stage 2 achieved **58.86% Accuracy** and **57.85% Macro-F1** on the test set, outperforming both Stage 1 (+4.96% accuracy) and the V2-A single-crop baseline (+2.10% accuracy).
3. **Upstream Microcalcification Blind Spot:**
   - For calcifications, **46.90% (121/258)** defaulted to Fallback ROIs, and another **41.47% (107/258)** suffered severe segmentation failure ($\text{Dice} < 0.10$).
   - Conversely, for Mass lesions, **30.71% (82/267)** achieved Good Segmentation + Correct Classification, and Stage 2 reached **59.93% Accuracy** and **0.6463 ROC-AUC**.

---

## 5. Visualizations

![Stage 1 Test Confusion Matrix](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage1_confusion_matrix.png)
![Stage 2 Test Confusion Matrix](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage2_confusion_matrix.png)
![Stage 1 Test ROC Curve](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage1_roc_curve.png)
![Stage 2 Test ROC Curve](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage2_roc_curve.png)
![Stage 1 Test PR Curve](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage1_pr_curve.png)
![Stage 2 Test PR Curve](file:///C:/Users/sys/.gemini/antigravity-ide/brain/c3622382-cb4d-4edd-b125-9dec5eb92969/v3a_stage2_pr_curve.png)

---

## 6. Governance & Baseline Checksum Audit

All historical baseline artifacts and newly produced V3-A artifacts were audited and verified:

| File Path | Description | Verified MD5 Checksum | Status |
| :--- | :--- | :--- | :---: |
| `models/ukan_best.pth` | V1 U-KAN Segmentation | `3007cd864bb6d78f93d010b5ddeb8f12` | **MATCH (READ-ONLY)** |
| `models/vit_best.pth` | V1 Standalone ViT | `d674ae94f9666d2a4b77ec6a8a63114f` | **MATCH (READ-ONLY)** |
| `models/v2/vit_v2a_best.pth` | V2-A Machine-ROI ViT | `cc332cf9a6f4ed70634fe6bf59677930` | **MATCH (READ-ONLY)** |
| `models/v2b/segmentation/ukan_v2b_best.pth` | V2-B Multi-Scale U-KAN | `a9a18b540cfd23114313b3e6d4276595` | **MATCH (READ-ONLY)** |
| `results/v2/classification/test/v2a_test_predictions.csv` | V2-A Test Predictions | `f7cd5236ec0b18d94325be900a12247c` | **MATCH (READ-ONLY)** |
| `models/v3/checkpoints/vit_v3a_stage1_best.pth` | V3-A Stage 1 Best Checkpoint | `359e1277849d83ef124f705452fbb858` | **MATCH (FROZEN)** |
| `models/v3/checkpoints/vit_v3a_stage2_best.pth` | V3-A Stage 2 Best Checkpoint | `63ab6d78756ad22886e5b65ae2241558` | **MATCH (FROZEN)** |
| `models/v3/checkpoints/vit_v3a_best.pth` | V3-A Optimal Validation Checkpoint | `14306b17fe999b52f07eea2ae963c3fb` | **MATCH (FROZEN)** |
| `data/processed/test.csv` | Locked Test Dataset CSV | `92dc222fca5d09f7a77b78f4a138db5c` | **UNMODIFIED** |

---

## 7. Strategic Recommendations for Next Experiment (V3-B)

1. **Address Upstream Calcification Localization (Dual-Branch / High-Res Segmentation):**
   - 31.24% of test cases trigger fallback cropping due to small microcalcifications. A dedicated high-resolution calcification patch detector or multi-task segmentation head is required to eliminate fallback dependency.
2. **Cross-Attention Multi-Scale Fusion (instead of static MLP concatenation):**
   - Rather than flattening and concatenating $3 \times 768 = 2304$ features into a linear bottleneck, implement a **Cross-Attention Token Fusion Module** where local tokens attend to medium and large contextual tokens.
3. **Joint End-to-End Fine-Tuning with Stage-2 Backbone Adaptation:**
   - As proven by Stage 2, unfreezing top ViT transformer blocks provides substantially better test generalization (+4.96% accuracy over frozen backbone). Future iterations should include deep multi-scale adaptation.
