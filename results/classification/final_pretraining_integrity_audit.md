# Vision Transformer (ViT) Final Pre-Training Integrity Audit

**Project:** Advanced Breast Cancer Diagnosis Pipeline (Wiener + U-KAN + ViT)  
**Document:** Final Pre-Training Classification Integrity Audit  
**Date:** September 18, 2026  
**Status:** 100% Verified — Training Standby  

---

## 1. Multi-Lesion & Duplicate Mammogram Analysis

An audit was performed across the **3,568 classification records** to analyze physical mammogram reuse:

- **Total Unique Physical Mammograms:** **3,103 image files**
- **Single-Lesion Mammograms:** **2,810 images** (1 lesion per scan)
- **Multi-Lesion Mammograms:** **293 images** representing **758 lesion records** (a net 465 secondary/tertiary abnormality records):
  - 2 lesions per scan: 191 mammograms (382 records)
  - 3 lesions per scan: 66 mammograms (198 records)
  - 4 lesions per scan: 15 mammograms (60 records)
  - 5 lesions per scan: 10 mammograms (50 records)
  - 6 lesions per scan: 9 mammograms (54 records)
  - 7 lesions per scan: 2 mammograms (14 records)
- **Lesion Input Disambiguation:** Each multi-lesion record possesses its own unique abnormality metadata, radiologist ground-truth mask (`mask_path`), and dedicated high-resolution lesion crop (`crop_path`). Thus, multiple records referencing the same mammogram focus on distinct anatomical sub-regions.

---

## 2. Patient-Level Split Containment

All records belonging to the same patient are strictly contained within exactly one split:

$$\begin{aligned}
\text{Train Patients (1,096)} \cap \text{Validation Patients (235)} &= \emptyset\ (\mathbf{0\ overlap}) \\
\text{Train Patients (1,096)} \cap \text{Test Patients (235)} &= \emptyset\ (\mathbf{0\ overlap}) \\
\text{Validation Patients (235)} \cap \text{Test Patients (235)} &= \emptyset\ (\mathbf{0\ overlap})
\end{aligned}$$

- **Multi-Split Patients:** **0** (Zero patients span multiple partitions).
- Multi-lesion mammograms and contralateral views from a patient are strictly quarantined to that patient's partition.

---

## 3. Patient P_01563 Audit & Treatment

Patient `P_01563` (Test Split) was audited in detail:
- **Total Records:** 9 abnormality records, all confirmed as `BENIGN_WITHOUT_CALLBACK` (Label 0).
- **8 Valid Records:** Possess full mammogram, native lesion crop, and segmentation mask on disk (`Seg Valid = True, Cls Valid = True`).
- **1 Missing Record (`CALCIFICATION_P_01563_RIGHT_MLO_ab2`):**
  - **Reason for Missing Crop/Mask:** The original CBIS-DDSM DICOM source dataset did not include a segmented crop or mask file for this specific secondary calcification (`crop_path: NaN`, `mask_path: NaN`).
  - **Fallback Execution:** The dataset loader applies a central 50% contextual crop of the full preprocessed mammogram.
  - **Zero Mask Leakage:** The fallback does **not** access or infer any ground-truth mask coordinates.
  - **Scientific Recommendation:** For strict ROI-based evaluation benchmarks, `P_01563_RIGHT_MLO_ab2` should be excluded ($N_{\text{test}} = 525$ valid ROI scans) to avoid evaluating an unverified central crop, matching the $N = 525$ segmentation benchmark.

---

## 4. Input Information Sources & Workflow Segregation

Three distinct information sources are formalized:
- **Source A (Full Mammogram):** Raw $512 \times 512$ preprocessed full-field mammogram.
- **Source B (Ground-Truth ROI Crop):** High-resolution $224 \times 224$ radiologist-delineated lesion crop.
- **Source C (U-KAN Predicted ROI Crop):** Bounding box crop extracted from Source A using the U-KAN predicted segmentation mask ($\sigma(\text{logit}) \ge 0.5$).

### Operational Usage by Stage:

| Stage | Input Source Used | Supervisory Signal | Ground-Truth Mask Role |
| :--- | :--- | :--- | :--- |
| **ViT Training** | **Source B** (Native ROI Crops) | Pathology Label ($0/1$) | Bounding box definition (pre-extracted) |
| **ViT Validation** | **Source B** (Native ROI Crops) | Pathology Label ($0/1$) | Validation F1 model selection |
| **ViT Test (Standalone)** | **Source B** (Native ROI Crops) | Pathology Label ($0/1$) | Standalone classifier benchmark |
| **End-to-End Pipeline Test** | **Source C** (U-KAN Predicted ROI) | Pathology Label ($0/1$) | **NOT USED** (Evaluates true autonomous workflow) |

> [!IMPORTANT]
> **No Ground-Truth Mask Leakage:** Ground-truth segmentation masks are **never** provided as inputs or features to the Vision Transformer during end-to-end test inference.

---

## 5. Test Split Isolation

The test cohort ($N = 525$ valid scans, 235 patients) remains completely untouched:
- **Zero gradient updates** or loss calculations on test data.
- **Zero hyperparameter selection** or learning rate tuning on test data.
- **Early stopping is strictly driven by the Validation split** (Patience = 8 on Validation Macro-F1).
- **Classification decision threshold** is not fit to test data.

---

## 6. Classification Target & Class Weights

- **Pathology Mapping:** Derived solely from verified CBIS-DDSM metadata:
  $$\text{BENIGN} \cup \text{BENIGN\_WITHOUT\_CALLBACK} \longrightarrow 0 \quad (\text{Benign: } 2,111\text{ records, } 59.16\%)$$
  $$\text{MALIGNANT} \longrightarrow 1 \quad (\text{Malignant: } 1,457\text{ records, } 40.84\%)$$
- **Class Weights Calculation:**
  Calculated strictly from the **training split only** ($N = 2,501$):
  $$w_0 = \frac{2501}{2 \times 1470} = \mathbf{0.8507}, \quad w_1 = \frac{2501}{2 \times 1031} = \mathbf{1.2129}$$
  Zero validation or test label contamination exists in class weight calculation.

---

## 7. Normalization & Attention Hook Verification

1. **Preprocessing Consistency:**
   - 3-channel conversion and ImageNet normalization ($\mu = [0.485, 0.456, 0.406], \sigma = [0.229, 0.224, 0.225]$) are applied identically across train, validation, and test splits.
2. **Attention Hook Non-Interference:**
   - Mathematically verified: $\max |\text{logits}_{\text{standard}} - \text{logits}_{\text{hooked}}| = \mathbf{0.00000000\text{e}+00}$.
   - Hooks capture attention maps in detached mode without modifying tensor values or gradient flow.

---

## 8. Final Pipeline Verdict

| Check | Result | Verdict |
| :--- | :---: | :---: |
| **Patient-Level Data Leakage** | 0 overlapping patients across all splits | **PASS** |
| **Test Set Isolation** | Strict isolation maintained; zero test leakage | **PASS** |
| **Label Integrity** | 100% metadata-derived binary targets | **PASS** |
| **Class Weight Isolation** | Computed strictly from training split | **PASS** |
| **Attention Hook Invariance** | Exactly 0.0 logit difference | **PASS** |
| **Overall Pipeline Readiness** | All modules verified & ready | **SAFE TO TRAIN** |

---
