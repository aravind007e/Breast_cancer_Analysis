# CBIS-DDSM Dataset Integrity and Quality Audit Report

**Audit Execution Date**: 2026-09-17

**Dataset Location**: `C:\Users\sys\OneDrive\Desktop\Capstone\datasets`

**Total Registered Case Records**: 3,568

**Total Unique Patients**: 1,566

## 1. Executive Summary & Verification Highlights

| Integrity Metric | Value | Percentage | Status |
| :--- | :--- | :--- | :--- |
| **Total Master Records** | `3,568` | 100.0% | Complete Cohort Analyzed |
| **Valid Segmentation Pairs (U-KAN)** | `3,566` | **99.94%** | Verified On Disk & Anatomically Aligned |
| ↳ Exact 1:1 Pixel Dimensions | `3,486` | 97.70% | Exact Spatial Grid |
| ↳ Proportional Aspect-Ratio Aligned | `80` | 2.24% | 1.15x Digitizer Scale Maintained |
| **Valid Classification Samples (ViT)** | `3,568` | **100.0%** | Verified On Disk with Labels |
| **Missing Ground-Truth Masks** | `1` | 0.03% | Excluded from U-KAN Training |
| **Corrupted Images / Masks** | `0` | 0.00% | Zero Corruption Detected |
| **Patient Leakage Across Splits** | `0` | 0.00% | **PASS (Strictly Disjoint Cohorts)** |
| **Image / View Leakage Across Splits** | `0` | 0.00% | **PASS (Strictly Disjoint Cohorts)** |

## 2. Deep-Dive: Missing Ground-Truth Mask Investigation

A single case record across all 3,568 CBIS-DDSM records lacks an ROI mask on disk:

- **Patient ID**: `P_01563`
- **Case ID**: `CALCIFICATION_P_01563_RIGHT_MLO_ab2`
- **Breast Side / View**: `RIGHT MLO`
- **Abnormality Type**: `CALCIFICATION` (Abnormality ID: `2`)
- **Pathology / Label**: `BENIGN_WITHOUT_CALLBACK` (Label `0` - Benign)
- **Source CSV**: `calc_case_description_train_set.csv`
- **Full Mammogram DICOM Path**: `Calc-Training_P_01563_RIGHT_MLO/1.3.6.1.4.1.9590.100.1.2.207050203610851829116719448543755653682/1.3.6.1.4.1.9590.100.1.2.390445679911979677723186008730880664974/000000.dcm`
- **Referenced Mask DICOM Path**: `Calc-Training_P_01563_RIGHT_MLO_2/1.3.6.1.4.1.9590.100.1.2.30641077412269695712292719894178697599/1.3.6.1.4.1.9590.100.1.2.348822970413183698610798947061334416506/000000.dcm`

### Strict Protocol & Actions Taken for Missing Mask Record:
1. **Traceability & Root Cause**: Abnormality 2 of patient `P_01563` in `calc_case_description_train_set.csv` references series UID `1.3.6.1.4.1.9590.100.1.2.348822970413183698610798947061334416506`. In `dicom_info.csv` and the JPEG file repository, this series folder is missing from the original DDSM release archive.
2. **Zero Fabrication Commitment**: Under no circumstances was any synthetic mask or copied annotation created. Medical ground truth is preserved with zero artificial fabrication.
3. **U-KAN Segmentation Isolation**: This record is explicitly assigned `mask_status = 'missing'` and `is_valid_for_segmentation = False`. It is **strictly excluded** from U-KAN supervised training and evaluation.
4. **Classification Retention**: The full mammogram scan is fully intact on disk and has a verified clinical pathology diagnosis of `BENIGN_WITHOUT_CALLBACK` (Label 0). It is safely retained for classification (`is_valid_for_classification = True`).

## 3. Multi-Abnormality & Duplicate Full-Mammogram Strategy

In CBIS-DDSM, **293 full mammogram scans** contain multiple distinct abnormality annotations (representing **758 total records**):

- **Pathology Consistency**: 276 of 293 multi-abnormality mammograms (94.2%) have uniform pathology across all lesions.
- **Mixed Pathology**: 17 mammograms have co-occurring benign and malignant lesions.
- **U-KAN Segmentation Handling**: Every record in `verified_metadata.csv` maps to its individual verified lesion mask. For whole-mammogram multi-lesion segmentation, masks from the same mammogram scan can be combined via Boolean union ($M_{union} = \bigvee M_i$) without coordinate conflict.
- **ViT Classification Handling**: Each abnormality is indexed as an independent lesion record with its own bounding ROI, subtle clinical descriptors (`calc_type`, `mass_shape`, etc.), and diagnosis label, preserving full lesion granularity.

## 4. Patient-Level Stratification & Zero Leakage Verification

Patients are strictly partitioned at the `patient_id` level to guarantee zero data leakage across all views (CC and MLO) and all lesions:

| Split | Unique Patients | Total Records | Valid Segmentation | Benign (0) | Malignant (1) | Malignant Ratio |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Train** | 1,096 (70.0%) | 2,501 | 2,500 | 1,470 | 1,031 | 41.2% |
| **Val** | 235 (15.0%) | 541 | 541 | 330 | 211 | 39.0% |
| **Test** | 235 (15.0%) | 526 | 525 | 311 | 215 | 40.9% |
| **Total** | **1,566** | **3,568** | **3,566** | **2,111** | **1,457** | **40.8%** |

### Rigorous Disjointness Audit Results:
- $\text{Train Patients} \cap \text{Val Patients} = 0$ (**PASS**)
- $\text{Train Patients} \cap \text{Test Patients} = 0$ (**PASS**)
- $\text{Val Patients} \cap \text{Test Patients} = 0$ (**PASS**)
- $\text{Train Images} \cap \text{Val Images} = 0$ (**PASS**)
- $\text{Train Images} \cap \text{Test Images} = 0$ (**PASS**)
- $\text{Val Images} \cap \text{Test Images} = 0$ (**PASS**)

## 5. Summary of Manifests and Verified Artifacts

- **Full Manifest**: `data/processed/verified_metadata.csv`
- **Train Manifest**: `data/processed/verified_train.csv`
- **Validation Manifest**: `data/processed/verified_val.csv`
- **Test Manifest**: `data/processed/verified_test.csv`
- **Machine-Readable Audit**: `results/dataset_analysis/data_integrity_report.json`
- **Human-Readable Audit**: `results/dataset_analysis/data_integrity_report.md`
