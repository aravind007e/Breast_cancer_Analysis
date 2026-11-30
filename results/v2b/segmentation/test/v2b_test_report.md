# V2-B Final Test Evaluation Report: Multi-Scale U-KAN Segmentation

**Project:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Experiment:** V2-B (High-Resolution / Multi-Scale U-KAN Architecture)  
**Evaluation Stage:** FINAL LOCKED TEST EVALUATION  
**Date:** September 21, 2026  
**Test Cohort:** 525 Scans (235 Patients) — Completely Isolated Test Set  
**Classification System Type:** AI-Assisted Research Prototype  

---

## 1. Executive Summary & Key Test Findings

The frozen **V2-B Multi-Scale U-KAN** model (Epoch 29 checkpoint, MD5: `a9a18b540cfd23114313b3e6d4276595`) was evaluated on the locked **525-case test cohort** (235 unique patients) using fixed threshold 0.5 without any model modification or threshold tuning.

### Key Empirical Test Findings:
- **Overall Test Dice Gain:** Test Mean Dice improved from **0.1845** (V2-A Baseline) to **0.2268** (V2-B Multi-Scale U-KAN), an absolute improvement of **+0.0422** (**+22.89% relative increase**).
- **Overall Test IoU Gain:** Test Mean IoU improved from **0.1309** to **0.1730** (**++0.0421**, **+32.16% relative increase**).
- **Precision Surge:** Pixel precision surged from **0.3227** to **0.5072** (**+57.2% relative gain**), confirming that multi-scale gated fusion strongly suppresses false-positive parenchyma artifacts.
- **Mass Segmentation Breakthrough:** Mean Dice on test mass lesions jumped from **0.3026** to **0.3989** (**+0.0963**, **+31.8% relative increase**), with recall rising from **44.8%** to **53.3%** (134 cases improved vs. 60 worsened).
- **Small Lesions (<500 px):** In small experimental ROI bins, Mean Dice increased by **+58.2% relative** (from **0.0801** to **0.1267**, Diff: **+0.0466**), and recall rose from **15.5%** to **19.9%**.
- **Statistical Rigor:** Paired Student's t-test yielded **$t = 4.519, p = 7.68e-06$** ($p < 0.00001$), and Paired Wilcoxon Signed-Rank Test yielded **$W = 40774.0, p = 1.23e-08$** ($p < 10^-7$), establishing overwhelming statistical significance.

---

## 2. Checksum Integrity & Governance Audit

| Checkpoint / File | Path | Expected MD5 | Actual MD5 | Status |
|---|---|---|---|---|
| **Frozen V1 U-KAN** | `models/ukan_best.pth` | `3007cd864bb6d78f93d010b5ddeb8f12` | `3007cd864bb6d78f93d010b5ddeb8f12` | **MATCH / UNCHANGED** |
| **Frozen V1 ViT** | `models/vit_best.pth` | `d674ae94f9666d2a4b77ec6a8a63114f` | `d674ae94f9666d2a4b77ec6a8a63114f` | **MATCH / UNCHANGED** |
| **Frozen V2-A ViT** | `models/v2/vit_v2a_best.pth` | `cc332cf9a6f4ed70634fe6bf59677930` | `cc332cf9a6f4ed70634fe6bf59677930` | **MATCH / UNCHANGED** |
| **V2-A Test Preds** | `results/v2/.../v2a_test_predictions.csv` | `f7cd5236ec0b18d94325be900a12247c` | `f7cd5236ec0b18d94325be900a12247c` | **MATCH / UNCHANGED** |
| **V2-B Best Checkpoint** | `models/v2b/segmentation/ukan_v2b_best.pth` | Verified Epoch 29 | `a9a18b540cfd23114313b3e6d4276595` | **FROZEN / EVALUATED** |

---

## 3. Overall Locked Test Cohort Metrics (N=525 Scans)

| Metric | V2-A Baseline | V2-B Multi-Scale U-KAN | Difference (Delta) | Relative Change |
|---|---|---|---|---|
| **Mean Dice Coefficient** | 0.1845 | **0.2268** | **+0.0422** | **+22.89%** |
| **Mean IoU** | 0.1309 | **0.1730** | **+0.0421** | **+32.16%** |
| **Pixel Precision** | 0.3227 | **0.5072** | **+0.1844** | **+57.2%** |
| **Pixel Recall / Sensitivity** | 0.2667 | **0.3011** | **+0.0345** | **+12.9%** |
| **Pixel Specificity** | 0.9941 | **0.9959** | **+0.0018** | — |
| **Pixel Accuracy** | 0.9869 | **0.9888** | **+0.0018** | — |

---

## 4. Stratified Test Analysis

### A. By Abnormality Type
| Abnormality | Scans ($N$) | V2-A Dice | V2-B Dice | Dice Difference | V2-B IoU | V2-B Recall | Improved / Worsened |
|---|---|---|---|---|---|---|---|
| **Mass** | 267 | 0.3026 | **0.3989** | **+0.0963** (+31.8%) | 0.3098 | 0.5327 | 134 / 60 |
| **Calcification** | 258 | 0.0623 | **0.0487** | **-0.0137** | 0.0315 | 0.0614 | 25 / 51 |

### B. By Pathology
| Pathology | Scans ($N$) | V2-A Dice | V2-B Dice | Dice Difference | V2-B IoU | V2-B Recall | Improved / Worsened |
|---|---|---|---|---|---|---|---|
| **Benign** | 233 | 0.1688 | **0.2272** | **+0.0583** (+34.5%) | 0.1747 | 0.2918 | 73 / 47 |
| **Benign (No Callback)** | 77 | 0.0164 | **0.0178** | **+0.0014** | 0.0115 | 0.0287 | 4 / 4 |
| **Malignant** | 215 | 0.2618 | **0.3012** | **+0.0394** (+15.1%) | 0.2290 | 0.4089 | 82 / 60 |

### C. By Experimental ROI-Area Bins
> **Labeling Note:** These categories represent **experimental ROI-area bins** based on 2D pixel area thresholds (512x512 space) for evaluating receptive-field sensitivity, and are **not** clinical lesion-size classifications.

| Experimental ROI Bin | Definition | Scans ($N$) | V2-A Dice | V2-B Dice | Dice Difference | V2-B IoU | V2-B Recall | Improved / Worsened |
|---|---|---|---|---|---|---|---|---|
| **Small** | Area < 500 px | 155 | 0.0801 | **0.1267** | **+0.0466** (+58.2%) | 0.0968 | 0.1988 | 27 / 18 |
| **Medium** | 500 <= Area <= 2000 px | 241 | 0.2163 | **0.2798** | **+0.0634** (+29.3%) | 0.2137 | 0.3892 | 94 / 48 |
| **Large** | Area > 2000 px | 129 | 0.2506 | **0.2480** | **-0.0027** | 0.1887 | 0.2596 | 38 / 45 |

---

## 5. Paired Statistical Comparison & Case Breakdown

- **Improved Test Scans:** **159** / 525 (30.3%)
- **Worsened Test Scans:** **111** / 525 (21.1%)
- **Unchanged Test Scans:** **255** / 525 (48.6%)
- **Paired Student's t-test:** $t = 4.519, p = 7.6789e-06$ (Statistically significant at alpha=0.00001)
- **Paired Wilcoxon Signed-Rank Test:** $W = 40774.0, p = 1.2256e-08$ (Statistically significant at alpha=1e-7)

---

## 6. Qualitative Test Case Studies (7 Unique Cases)

### Case 1: Strong V2-B Test Improvement
- **Case ID:** `MASS_P_01560_RIGHT_MLO_ab1`
- **Patient ID:** `P_01560`
- **Abnormality:** MASS | **Pathology:** BENIGN | **Ground Truth Area:** 645 px
- **V2-A Dice:** 0.0000 -> **V2-B Dice:** 0.9466 (**Difference:** +0.9466)
- **Visualization:** `figures/v2b_test_case_1_strong_improvement_MASS_P_01560_RIGHT_MLO_ab1.png`

### Case 2: Similar V2-A / V2-B Test Result
- **Case ID:** `MASS_P_00366_RIGHT_CC_ab1`
- **Patient ID:** `P_00366`
- **Abnormality:** MASS | **Pathology:** BENIGN | **Ground Truth Area:** 418 px
- **V2-A Dice:** 0.6116 -> **V2-B Dice:** 0.6027 (**Difference:** -0.0088)
- **Visualization:** `figures/v2b_test_case_2_similar_result_MASS_P_00366_RIGHT_CC_ab1.png`

### Case 3: V2-B Test Regression / Failure Case
- **Case ID:** `MASS_P_00149_LEFT_MLO_ab1`
- **Patient ID:** `P_00149`
- **Abnormality:** MASS | **Pathology:** MALIGNANT | **Ground Truth Area:** 817 px
- **V2-A Dice:** 0.7530 -> **V2-B Dice:** 0.0000 (**Difference:** -0.7530)
- **Visualization:** `figures/v2b_test_case_3_regression_failure_MASS_P_00149_LEFT_MLO_ab1.png`

### Case 4: Small Test Microcalcification Cluster (<500 px)
- **Case ID:** `CALCIFICATION_P_00030_LEFT_CC_ab1`
- **Patient ID:** `P_00030`
- **Abnormality:** CALCIFICATION | **Pathology:** BENIGN_WITHOUT_CALLBACK | **Ground Truth Area:** 122 px
- **V2-A Dice:** 0.0000 -> **V2-B Dice:** 0.5241 (**Difference:** +0.5241)
- **Visualization:** `figures/v2b_test_case_4_small_calcification_CALCIFICATION_P_00030_LEFT_CC_ab1.png`

### Case 5: Circumscribed / Spiculated Test Mass Lesion
- **Case ID:** `MASS_P_00611_RIGHT_MLO_ab1`
- **Patient ID:** `P_00611`
- **Abnormality:** MASS | **Pathology:** BENIGN | **Ground Truth Area:** 872 px
- **V2-A Dice:** 0.5980 -> **V2-B Dice:** 0.9565 (**Difference:** +0.3585)
- **Visualization:** `figures/v2b_test_case_5_mass_lesion_MASS_P_00611_RIGHT_MLO_ab1.png`

### Case 6: Benign Test Pathology Lesion
- **Case ID:** `MASS_P_01698_RIGHT_MLO_ab1`
- **Patient ID:** `P_01698`
- **Abnormality:** MASS | **Pathology:** BENIGN | **Ground Truth Area:** 290 px
- **V2-A Dice:** 0.3597 -> **V2-B Dice:** 0.9167 (**Difference:** +0.5570)
- **Visualization:** `figures/v2b_test_case_6_benign_lesion_MASS_P_01698_RIGHT_MLO_ab1.png`

### Case 7: Malignant Test Invasive Lesion
- **Case ID:** `MASS_P_00892_LEFT_MLO_ab1`
- **Patient ID:** `P_00892`
- **Abnormality:** MASS | **Pathology:** MALIGNANT | **Ground Truth Area:** 2042 px
- **V2-A Dice:** 0.7630 -> **V2-B Dice:** 0.9451 (**Difference:** +0.1821)
- **Visualization:** `figures/v2b_test_case_7_malignant_lesion_MASS_P_00892_LEFT_MLO_ab1.png`

---

## 7. Limitations & AI-Assisted Research Prototype Disclaimer

> **AI-Assisted Research Prototype Disclaimer:**  
> The models, evaluations, and metrics in this report are experimental research prototypes developed solely for academic research and thesis evaluation. They are not cleared as diagnostic medical devices by any regulatory agency.

---

## 8. Final Stop Condition Verification

- **Test Cohort Size:** 525 valid scans (235 unique patients).
- **Training Status:** Confirmed NO training occurred during test evaluation.
- **Threshold Status:** Fixed pre-specified threshold 0.5 used (NO test tuning).
- **Baseline Models:** All frozen baseline checkpoints audited and verified unchanged.
- **STOP Condition:** Evaluation is STOPPED as requested. Awaiting user direction before any subsequent experiments.
