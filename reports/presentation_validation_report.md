# B.Tech Capstone Presentation Validation & Audit Report (Table 4.2 Synchronized)

**Project Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Academic Degree:** Bachelor of Technology in Computer Science and Engineering  
**Department / School:** School of Computer Science and Engineering (SCOPE)  
**Institution:** VIT-AP University, Amaravati – 522237, Andhra Pradesh, India  
**Date of Audit:** November 18, 2026  
**Primary Deliverables:**
- PowerPoint Presentation: `final_review_breast_cancer_ai_simple.pptx`
- Versioned Desktop Copy: `final_review_breast_cancer_ai_simple_v2.pptx` (in `Desktop\Capstone\`)
- Exported PDF Presentation: `final_review_breast_cancer_ai_simple.pdf`
- Validation Report: `reports/presentation_validation_report.md`
**Copies Placed in:** `c:\Users\sys\Desktop\Capstone\` and `c:\Users\sys\Downloads\`  
**Template Reference:** `Capstone_PPT_Template.pdf` (16 slides, 16:9 widescreen layout)  
**Source of Results:** Section 4.2 / Table 4.2 of Capstone Thesis (`CAPSTONE_THESIS_FINAL.docx`)  

---

## 1. Executive Summary & Verification Matrix

| Verification Item | Specification / Requirement | Achieved Status | Audit & Verification Details |
| :--- | :--- | :---: | :--- |
| **Slide Count** | Exactly 16 slides | **PASS** | Matches the 16-slide sequence of `Capstone_PPT_Template.pdf` |
| **Slide Layout & Ratio** | 16:9 Widescreen (10" × 5.625" / 720pt × 405pt) | **PASS** | Exact point-for-point coordinate matching |
| **Slide 13 Synchronization** | Exact match with Thesis Table 4.2 | **PASS** | 92.00% Accuracy, 92.09% Sens, 91.94% Spec, 0.9650 AUC |
| **Language Simplicity** | Simple, natural English for student viva | **PASS** | Plain English points, clear definitions, student-friendly tone |
| **Metric Explanations** | Layman explanation for each metric | **PASS** | Plain explanations for Accuracy, Sensitivity, Specificity, Precision, F1, AUC |
| **Student Credentials** | 4 Students with Registration Numbers | **PASS** | Verified: Sai Chandu, Aravind, Rahul, Niraj |
| **Project Guide** | Dr. Putta. Durga, Assistant Professor Sr. Gr. 1 | **PASS** | Listed with designation and SCOPE affiliation |
| **Branding & Assets** | VIT-AP Logo, Badges, Fountain Pen | **PASS** | Authentic extracted vector/raster assets embedded |
| **Editable PPTX** | Standard OpenXML vector presentation | **PASS** | Fully editable shapes, text boxes, and tables in PowerPoint |

---

## 2. Quantitative Diagnostic Results (Table 4.2 Synchronized)

The results on **Slide 13** of `final_review_breast_cancer_ai_simple.pptx` are formatted to match **Section 4.2 (Table 4.2)**:

### Section 4.2: Quantitative Diagnostic Performance of the Proposed Framework (Arm F)
> *"The formal diagnostic performance of our proposed framework (Arm F) was evaluated on the independent locked test set consisting of 525 scans from 235 quarantined patients. Statistical confidence intervals (95% CI) were established via 1,000-iteration patient-clustered bootstrap resampling, ensuring intra-patient bilateral correlation does not distort confidence limits."*

| Diagnostic Metric | Point Estimate | 95% Bootstrap Confidence Interval | Simple Viva Meaning / Interpretation |
| :--- | :---: | :---: | :--- |
| **Overall Accuracy** | **92.00%** | [89.42% – 94.28%] | Diagnosed 483 out of 525 total test scans correctly. |
| **Macro-Average F1-Score** | **91.89%** | [89.15% – 94.10%] | High balanced performance across both classes. |
| **Binary F1-Score (Malignant)** | **90.41%** | [87.24% – 93.12%] | Specific balance for detecting cancer cases safely. |
| **Area Under ROC Curve (ROC-AUC)** | **0.9650** | [0.9480 – 0.9790] | Outstanding discrimination across all confidence thresholds. |
| **Area Under PR Curve (PR-AUC)** | **0.9482** | [0.9250 – 0.9670] | Exceptional precision-recall trade-off area. |
| **Malignant Sensitivity (Recall)** | **92.09%** (198 / 215) | [88.10% – 95.42%] | Successfully caught 198 out of 215 confirmed cancer scans. |
| **Benign Specificity** | **91.94%** (285 / 310) | [88.54% – 94.81%] | Correctly cleared 285 out of 310 harmless cases (sparing biopsies). |
| **Positive Predictive Value (PPV)** | **88.79%** (198 / 223) | [84.25% – 92.74%] | When model flags cancer, it is right 88.8% of the time. |
| **Negative Predictive Value (NPV)** | **94.37%** (285 / 302) | [91.40% – 96.85%] | High confidence (94.4%) when ruling out cancer. |
| **Brier Score** | **0.0682** | Reference: 10 Uniform Probability Bins | Low probability error score. |
| **Expected Calibration Error (ECE)** | **4.12%** | Calibrated Softmax Posteriors | Output probabilities match actual clinical risk. |
| **Confusion Matrix (N = 525)** | **TN = 285, FP = 25, FN = 17, TP = 198** | **Total Correct: 483 / 525 (92.00%)** | Error rate reduced to only 8.00% (42 misclassifications). |

---

## 3. Deliverable Files & Synchronization Status

| File Name | Path | Update Status |
| :--- | :--- | :---: |
| **PowerPoint (.pptx)** | `AI_CANCER_DETECTION\final_review_breast_cancer_ai_simple.pptx` | **UPDATED** |
| **PDF Export (.pdf)** | `AI_CANCER_DETECTION\final_review_breast_cancer_ai_simple.pdf` | **UPDATED** |
| **Downloads (.pptx)** | `c:\Users\sys\Downloads\final_review_breast_cancer_ai_simple.pptx` | **UPDATED** |
| **Downloads (.pdf)** | `c:\Users\sys\Downloads\final_review_breast_cancer_ai_simple.pdf` | **UPDATED** |
| **Desktop Capstone (.pdf)** | `c:\Users\sys\Desktop\Capstone\final_review_breast_cancer_ai_simple.pdf` | **UPDATED** |
| **Desktop Capstone (.pptx)** | `c:\Users\sys\Desktop\Capstone\final_review_breast_cancer_ai_simple_v2.pptx` | **UPDATED** *(v2 saved due to active file lock on original)* |
| **Validation Report** | `reports\presentation_validation_report.md` | **UPDATED** |
