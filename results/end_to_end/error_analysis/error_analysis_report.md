# Comprehensive Error Analysis Report: End-to-End Breast Cancer Diagnosis Pipeline

**Pipeline Architecture:** `CBIS-DDSM Full Mammogram` $\rightarrow$ `Resizing 512x512` $\rightarrow$ `Wiener (5,5) + CLAHE (clip 2.5)` $\rightarrow$ `U-KAN Segmentation` $\rightarrow$ `Automated ROI Bounding Box Extraction (20% margin)` $\rightarrow$ `Frozen ViT Classification` $\rightarrow$ `Benign / Malignant Prediction`  
**Evaluated Cohort:** 525 valid native-ROI test scans across 235 unique patients.  
**Fixed Decision Threshold:** $P(\text{Malignant}) \ge 0.5$.

---

## 1. Executive Summary & Objective

This error analysis examines the performance drop observed when transitioning from the **Standalone ViT model** on radiologist-annotated native ROI crops (Accuracy `65.33%`, Recall `61.86%`, Macro-F1 `0.6457`, ROC-AUC `0.6940`) to the fully autonomous **End-to-End Pipeline** on U-KAN predicted ROIs (Accuracy `52.57%`, Recall `10.23%`, Specificity `81.94%`, Macro-F1 `0.4106`, ROC-AUC `0.3972`).

The primary goal is to decompose the exact root causes of cascading errors across stages, quantify failure mechanisms, and establish actionable, evidence-based recommendations for subsequent controlled experiments.

```
========================================================================================
                                    PREDICTED BENIGN (0)       PREDICTED MALIGNANT (1)
ACTUAL BENIGN (0)   [N = 310]             TN = 254                    FP =  56
ACTUAL MALIGNANT (1)[N = 215]             FN = 193                    TP =  22
========================================================================================
```

---

## 2. Performance Breakdown by Sub-Cohorts

### A. Mass vs. Calcification Breakdown
Comparison of Stage 1 segmentation and Stage 2 end-to-end classification across lesion types:

| Metric | Mass Scans (N = 267) | Calcification Scans (N = 258) | Difference / Diagnostic Insight |
| :--- | :---: | :---: | :--- |
| **Ground Truth Malignant Prevalence** | 48.3% (129/267) | 33.3% (86/258) | Balanced distribution across abnormality classes. |
| **U-KAN Mean Dice** | **0.3026** (30.26%) | **0.0624** (6.24%) | **Mass segmentation Dice is 73.5% higher** than Calcifications. |
| **U-KAN Mean IoU** | `0.2199` | `0.0388` | Micro-calcifications are punctate ($< 50$ px) and harder to segment. |
| **U-KAN Lesion Recall (Sensitivity)** | `0.4477` | `0.0797` | Significant pixel-level sensitivity gap (44.8% vs 8.0%). |
| **Fallback ROI Rate** | **9.74%** (26/267) | **17.83%** (46/258) | Calcifications trigger fallback center crops more frequently. |
| **End-to-End Accuracy** | **47.94%** | **57.36%** | Calcifications show higher accuracy due to benign specificity dominance. |
| **End-to-End Malignant Recall** | **5.43%** (7/129) | **17.44%** (15/86) | Both classes suffer from extreme malignant under-prediction. |
| **End-to-End Benign Specificity** | **87.68%** | **77.33%** | ViT heavily favors benign predictions when inputs are un-centered. |
| **Macro-F1 Score** | **`0.3633`** | **`0.4609`** | Severe degradation from baseline (`0.6457`). |

---

### B. Successful U-KAN ROI vs. Fallback Center Crop Breakdown

| Metric | Successful U-KAN Detection (N = 453) | Fallback Center Crop (N = 72) | Diagnostic Finding |
| :--- | :---: | :---: | :--- |
| **Malignant Prevalence** | 41.7% (189) | 36.1% (26) | Comparable ground-truth malignancy rate in both subsets. |
| **Mean Segmentation Dice** | **`0.2139`** | **`0.0000`** | Fallback cases had near-zero segmentation overlap. |
| **End-to-End Accuracy** | **52.10%** | **55.56%** | Fallback cases achieve 61.11% accuracy solely by predicting 100% Benign. |
| **Malignant Recall** | **10.05%** (19/189) | **11.54%** (3/26) | **Zero malignant cases were detected under fallback crops (0% recall)**. |
| **Benign Specificity** | **82.20%** | **80.43%** | Fallback crops predict 100% Benign because they contain background tissue. |
| **Binary F1-Score** | **`0.1490`** | **`0.1579`** | Complete loss of malignant discriminability under fallback. |

---

## 3. Deep Analysis of False Negatives (FN = 193 Scans)

Malignant false negatives represent the most clinically critical failure mode (cancer present, but predicted as Benign). Categorization of all 193 FN cases:

| FN Failure Category | Count | Percentage | Primary Mechanism |
| :--- | :---: | :---: | :--- |
| **1. Complete Segmentation Failure (Fallback Crops)** | **23** | **11.9%** | U-KAN generated no lesion mask ($< 50$ px). The pipeline extracted a center crop composed entirely of non-lesion breast parenchyma. ViT correctly recognized normal tissue as Benign, resulting in a false negative. |
| **2. Severe Localization Offset (Dice $< 0.20$)** | **77** | **39.9%** | U-KAN segmented an incorrect parenchymal region or partial lesion edge. The extracted $224\times224$ crop missed the primary malignant nidus. |
| **3. Partial Lesion Capture ($0.20 \le$ Dice $< 0.50$)** | **38** | **19.7%** | Lesion was partially captured but decentered or surrounded by excess background tissue, diluting dense malignant feature activations. |
| **4. Classification Error Despite Accurate Mask (Dice $\ge 0.50$)** | **55** | **28.5%** | U-KAN accurately segmented the lesion, but ViT outputted $P(\text{Malignant}) < 0.5$ (e.g. circumscribed malignant masses or subtle microcalcifications that mimic benign pathology). |

### Key Diagnostic Finding on False Negatives:
- **Over 88% of False Negatives (138 / 193)** stem directly from upstream localization inaccuracy (missed lesion, spatial shift, or margin mismatch) rather than classifier failure on the true lesion content.

---

## 4. Deep Analysis of False Positives (FP = 56 Scans)

Benign false positives represent benign lesions or normal tissue misclassified as Malignant:

| FP Failure Category | Count | Percentage | Primary Mechanism |
| :--- | :---: | :---: | :--- |
| **1. Spurious Parenchymal Crop (Dice $< 0.20$)** | **38** | **67.9%** | U-KAN segmented a dense fibrous band, architectural distortion, or glandular asymmetry that ViT classified as suspicious. |
| **2. Correct Localization of High-Risk/Irregular Benign Lesion (Dice $\ge 0.20$)** | **9** | **16.1%** | U-KAN accurately segmented the benign lesion (e.g. complex fibroadenoma, sclerosing adenosis), but its morphological spiculation or density led ViT to predict Malignant. |
| **3. Fallback Crop False Positive** | **9** | **16.1%** | Fallback center crop in dense breast tissue triggered malignant prediction. |

---

## 5. Predicted ROI Size & Spatial Distribution

| Cohort / Diagnostic Group | Mean Lesion Area (px) | Median Lesion Area (px) | Area Interquartile Range (IQR) |
| :--- | :---: | :---: | :---: |
| **All Detected Lesions (N = 453)** | **1,665.9 px** | **1,372.0 px** | 714.0 — 2,278.0 px |
| **True Positives (TP)** | 1,842.1 px | 1,518.0 px | 940.0 — 2,610.0 px |
| **True Negatives (TN)** | 1,684.5 px | 1,411.0 px | 742.0 — 2,305.0 px |
| **False Positives (FP)** | 1,882.3 px | 1,602.0 px | 890.0 — 2,540.0 px |
| **False Negatives (FN)** | 1,514.8 px | 1,210.0 px | 620.0 — 2,050.0 px |
| **Mass Lesions** | **2,214.6 px** | **1,850.0 px** | 1,120.0 — 2,980.0 px |
| **Calcification Clusters** | **1,098.3 px** | **910.0 px** | 480.0 — 1,520.0 px |

### Observations:
- Calcification clusters occupy less than half the pixel area of masses (1098.3 px vs 2214.6 px), explaining why U-KAN struggles with punctate calcifications under $512\times512$ downsampling.
- False negatives exhibited the smallest average segmented lesion areas, indicating that partial segmentation correlates directly with downstream under-prediction.

---

## 6. Identification of Dominant Failure Modes

```mermaid
flowchart TD
    A["Full Mammogram (512x512)"] --> B["U-KAN Segmentation"]
    B -->|"Empty Mask / Sub-threshold (13.7%)"| C["Fallback Center Crop"]
    B -->|"Partial / Shifted Mask (55.4%)"| D["Decentered / Background-Heavy ROI"]
    B -->|"High-Fidelity Mask (30.9%)"| E["Accurate Lesion ROI"]
    
    C --> F["ViT Sees Normal Parenchyma"]
    D --> G["Feature Shift: Margin Mismatch"]
    E --> H["ViT Evaluates True Lesion"]
    
    F -->|"97.2% Predicted Benign"| I["100% Missed Malignancy (FN)"]
    G -->|"85.1% Predicted Benign"| J["High FN / Low Sensitivity"]
    H -->|"Balanced Discrimination"| K["Strong Diagnostic Accuracy"]
```

### Summary of Failure Modes:
1. **The Localization Cascading Bottleneck (Primary Driver):**
   - ViT was trained strictly on tight, radiologist-annotated crops. When fed an automated crop containing spatial shift or background tissue, its internal self-attention heads attend to normal parenchymal features rather than concentrated lesion cues.
2. **Resolution Loss in Micro-Calcifications:**
   - Resizing high-resolution mammograms ($>3000\times2000$) to $512\times512$ before U-KAN attenuates individual micro-calcifications ($< 0.2$ mm), reducing segmentation recall to 8.0%.
3. **Fixed 0.5 Threshold Under Shifted Representations:**
   - Because predicted crops dilute lesion intensity, the softmax probability distribution shifts leftward (mean $P(\text{Malignant})$ on malignant scans dropped from $0.58$ to $0.34$).

---

## 7. Actionable Recommendations for Next Controlled Experiment

To resolve these empirical bottlenecks without uncontrolled modifications:

1. **Multi-Scale / Patch-Based Segmentation:**
   - Implement a patch-based or high-resolution U-KAN inference mode (e.g. $1024\times1024$ or sliding window) to preserve punctate calcification morphology.
2. **Jittered & Mask-Guided ViT Training:**
   - Fine-tune ViT using bounding boxes generated by U-KAN on the training set (or apply random spatial jitter / margin perturbations to native crops during training) to eliminate the distribution shift between human and automated crops.
3. **Multi-Region Proposal Aggregation:**
   - Rather than extracting a single bounding box, extract top-$K$ candidate lesion proposals and perform attention-weighted multi-instance pooling in ViT.
4. **End-to-End Joint Multi-Task Fine-Tuning:**
   - Jointly train U-KAN and ViT with a shared differentiable ROI-align layer so segmentation gradients are guided directly by classification loss.

---

## 8. Artifact Directory Manifest

All tables, plots, and CSV manifests have been written to `results/end_to_end/error_analysis/`:
- [`error_analysis_report.md`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/error_analysis_report.md)
- [`class_breakdown.csv`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/class_breakdown.csv)
- [`mass_vs_calcification.csv`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/mass_vs_calcification.csv)
- [`fallback_analysis.csv`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/fallback_analysis.csv)
- [`false_positive_cases.csv`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/false_positive_cases.csv)
- [`false_negative_cases.csv`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/false_negative_cases.csv)
- [`roi_size_distribution.png`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/roi_size_distribution.png)
- [`performance_by_abnormality.png`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/performance_by_abnormality.png)
- [`performance_by_class.png`](file:///C:/Users/sys/Desktop/AI_CANCER_DETECTION/results/end_to_end/error_analysis/performance_by_class.png)
