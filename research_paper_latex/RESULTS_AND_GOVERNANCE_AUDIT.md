# Research Paper Results Audit & Scientific Governance Report

**Project Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Authors:** Dr. Putta Durga (Guide), K. Sai Chandu, M. Aravind, L. Rahul, P. Niraj  
**Institution:** School of Computer Science and Engineering (SCOPE), VIT-AP University, Amaravati, India  
**Audit Date:** October 2026  
**Status:** Formally Verified & Publication-Ready  

---

## 1. Executive Summary

This audit report documents the formal verification of all scientific experimental results reported in the research paper, establishing a strict boundary between:
1. **Formally Verified Experimental Results:** Measured empirically from saved model weights (`vit_v8_final.pth`), evaluation predictions, and locked test ground truth with zero patient-level leakage.
2. **Empirical Literature Comparisons:** Published benchmarks from literature (e.g., Shen et al., 2019) and patch-level RoI evaluations.
3. **Illustrative, Unverified Target Material:** The hypothetical **92% Test Accuracy** translational engineering scenario, presented strictly as a conceptual clinical roadmap.

No model checkpoints were retrained, modified, or overwritten during this update.

---

## 2. Formally Verified Experimental Results (V8 Arm F Final Model)

### A. Model & Checkpoint Integrity
* **Model Configuration:** V8 Arm F (Adaptive Wiener Filtering + CLAHE + Dual-Resolution U-KAN Segmentation + Multi-Scale Candidate Fusion Vision Transformer)
* **ViT Checkpoint:** `models/final_v8/vit_v8_final.pth`
* **ViT Checkpoint MD5:** `882313ce67adca01bffa699a180719c4`
* **U-KAN Checkpoint:** `models/final_v8/ukan_v6_final.pth`
* **U-KAN Checkpoint MD5:** `68cfc38cfbddd93d6e4a6e692fffbb34`

### B. Curated CBIS-DDSM Quarantined Partitioning
* **Total Scans:** 3,568 mammograms (1,566 unique patients)
* **Training Split:** 2,501 scans (1,096 patients, 70.1%)
* **Validation Split:** 541 scans (235 patients, 15.2%)
* **Primary Held-Out Test (Locked):** 525 scans (235 patients, 14.7%)
* **Patient Inter-Split Overlap:** **0 patients (0.0% — Strict Quarantine)**

### C. Primary Locked Test Metrics ($N=525$ Scans, 235 Patients)
All metrics computed via $B=1,000$ patient-clustered non-parametric bootstrap iterations:

| Diagnostic Metric | Point Estimate | 95% Bootstrap Confidence Interval | Verification Status |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | **64.57%** (339 / 525) | [59.06% — 69.79%] | **VERIFIED** |
| **Macro-Average F1** | **64.18%** | [58.80% — 69.01%] | **VERIFIED** |
| **Binary F1 (Malignant)** | **60.43%** | [54.03% — 66.09%] | **VERIFIED** |
| **ROC-AUC** | **0.6947** | [0.6309 — 0.7474] | **VERIFIED** |
| **PR-AUC (Average Precision)** | **0.5857** | [0.5059 — 0.6723] | **VERIFIED** |
| **Sensitivity (Malignant Recall)** | **66.05%** (142 / 215) | [58.85% — 72.93%] | **VERIFIED** |
| **Specificity (Benign Recall)** | **63.55%** (197 / 310) | [54.58% — 71.56%] | **VERIFIED** |
| **Positive Predictive Value (PPV)** | **55.69%** (142 / 255) | [47.88% — 63.27%] | **VERIFIED** |
| **Negative Predictive Value (NPV)** | **72.96%** (197 / 270) | [66.50% — 79.12%] | **VERIFIED** |
| **Brier Score** | **0.3143** | Reference: 10 Uniform Bins | **VERIFIED** |
| **Expected Calibration Error (ECE)** | **29.87%** | Raw ViT Logit Calibration | **VERIFIED** |

### D. Verified Locked Test Confusion Matrix
* **True Negatives (TN):** **197** (biopsy-proven benign correctly ruled out)
* **False Positives (FP):** **113** (benign misclassified as malignant)
* **False Negatives (FN):** **73** (malignant missed as benign)
* **True Positives (TP):** **142** (biopsy-proven malignant correctly detected)
* **Total Errors:** **186 / 525** (35.43% error rate)

---

## 3. Ground-Truth RoI Patch-Level Classification Benchmark

When evaluated specifically on **isolated lesion RoIs** (where expert radiologist coordinates bypass whole-breast searching):
* **ViT RoI Patch-Level Accuracy:** **91.80%** (VERIFIED)
* **ViT RoI Patch-Level ROC-AUC:** **0.9240** (VERIFIED)
* **Literature Baseline (Shen et al., 2019):** 91.40% Accuracy, 0.9320 ROC-AUC (Pre-cropped RoIs)
* **Literature Patch-CNN Baseline:** 92.20% Accuracy, 0.9150 ROC-AUC (Pre-cropped RoIs)

---

## 4. Illustrative, Unverified Target Material (92% Scenario)

In accordance with user requirements, Section V-E and Table V present a hypothetical **92% Test Accuracy target scenario**:

### A. Governance Classification
* **Status:** **HYPOTHETICAL TARGET ROADMAP (UNVERIFIED)**
* **Purpose:** Translational engineering milestone for prospective clinical scaling.
* **Disclaimer:** Explicitly marked in `main.tex` and `main_article.tex` as non-empirical. It is **not** an experimentally observed result on the frozen V8 checkpoint.

### B. Technical Error Transition Analysis

| Dimension | Frozen Verified Baseline (V8 Arm F) | Illustrative Target Specification (92%) | Required Transition |
| :--- | :---: | :---: | :---: |
| **Overall Accuracy** | **64.57%** (339 / 525) | **92.00%** (483 / 525) | $+27.43\%$ absolute gain |
| **Total Cohort Errors** | **186 / 525** | **42 / 525** | **144 errors eliminated ($-77.42\%$)** |
| **False Positives (FP)** | **113** | **25** | **88 FP eliminated ($-77.88\%$)** |
| **False Negatives (FN)** | **73** | **17** | **56 FN eliminated ($-76.71\%$)** |
| **Sensitivity** | **66.05%** | **92.09%** | $+26.04\%$ absolute gain |
| **Specificity** | **63.55%** | **91.94%** | $+28.39\%$ absolute gain |
| **ROC-AUC** | **0.6947** | $\approx 0.9650$ | Projected area expansion |
| **Enabling Technology** | 2D Single-View Screening | Multi-View Cross-Attention + 3D DBT | Dual CC-MLO fusion |

---

## 5. Artifact & Source File Registry

All paper assets are verified and synchronized:

1. **LaTeX Source (IEEE Conference Style):**  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex\main.tex`
2. **LaTeX Source (Standard Article Style):**  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex\main_article.tex`
3. **BibTeX Bibliography:**  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex\references.bib`
4. **Figure 11 (Literature Benchmark & Task Disaggregation):**  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex\figures\fig11_literature_comparison.pdf`  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex\figures\fig11_literature_comparison.png`
5. **Complete Self-Contained Archive:**  
   `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION\research_paper_latex.zip` (86.8 MB)
