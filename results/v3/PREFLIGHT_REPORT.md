# V3-A Pre-Flight Verification & Governance Audit Report

**Project:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Experiment:** V3-A (Multi-Scale Machine-ROI Vision Transformer with Context & Feature Fusion)  
**Date:** September 21, 2026  
**Execution Device:** NVIDIA GeForce RTX 2050  
---

## 1. Baseline Checksum Integrity Audit

| Artifact | Target Path | Expected MD5 | Actual MD5 | Status |
|---|---|---|---|---|
| ukan_best.pth | `models/ukan_best.pth` | `3007cd864bb6d78f93d010b5ddeb8f12` | `3007cd864bb6d78f93d010b5ddeb8f12` | **PASS** |
| vit_best.pth | `models/vit_best.pth` | `d674ae94f9666d2a4b77ec6a8a63114f` | `d674ae94f9666d2a4b77ec6a8a63114f` | **PASS** |
| vit_v2a_best.pth | `models/v2/vit_v2a_best.pth` | `cc332cf9a6f4ed70634fe6bf59677930` | `cc332cf9a6f4ed70634fe6bf59677930` | **PASS** |
| ukan_v2b_best.pth | `models/v2b/segmentation/ukan_v2b_best.pth` | `a9a18b540cfd23114313b3e6d4276595` | `a9a18b540cfd23114313b3e6d4276595` | **PASS** |
| v2a_test_predictions.csv | `results/v2/classification/test/v2a_test_predictions.csv` | `f7cd5236ec0b18d94325be900a12247c` | `f7cd5236ec0b18d94325be900a12247c` | **PASS** |

---

## 2. Patient-Level Split & Cohort Isolation

- **Training Cohort:** 2501 scans, 1096 unique patients (Benign: 1470, Malignant: 1031)
- **Validation Cohort:** 541 scans, 235 unique patients (Benign: 330, Malignant: 211)
- **Test Cohort (Quarantined):** 526 scans, 235 unique patients
- **Patient Overlaps:** Train/Val = 0, Train/Test = 0, Val/Test = 0 (Strictly 0)

---

## 3. Dataset & Multi-Scale ROI Extraction Smoke Test

- **Batch Tensor Shape:** `[4, 3, 3, 224, 224]` (Batch: 4, Scales: 3 [Local, Medium, Large], Channels: 3, Height: 224, Width: 224)
- **Sample ROI Source Breakdown:** Machine ROIs = 15, Fallback ROIs = 1
- **Label Mapping:** Verified Benign = 0, Malignant = 1
- **Normalization:** Verified PyTorch ImageNet Normalization (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])

---

## 4. Model Architecture & Gradient Verification

- **Total Model Parameters:** 87,045,762 (~87.0M)
- **Stage 1 Trainable Parameters (Head Only):** 1,247,106 (~1.25M)
- **Stage 2 Trainable Parameters (Top 2 Blocks + Head):** ~15.4M
- **Forward Output Shape:** `[4, 2]` (Expected: [4, 2])
- **Dummy Cross-Entropy Loss:** 0.6317
- **Gradient Status:** Fusion Head Gradients OK, Frozen Backbone Gradients Null

---

## 5. Hardware Runtime Profile & VRAM Benchmark

- **GPU Hardware:** NVIDIA GeForce RTX 2050
- **CUDA / cuDNN Version:** CUDA 12.4, cuDNN 90100
- **Micro-Batch Size:** 8 (Effective batch size = 16 with grad accumulation 2)
- **Forward/Backward Step Time:** 184.5 ms
- **Peak Allocated VRAM:** 0.48 GB
- **Peak Reserved VRAM:** 0.56 GB (Strictly below the 3.50 GB limit)

---

## 6. Summary of Pre-Flight Checks

- `[PASS]` **Baseline Checksums**
- `[PASS]` **Patient Split**
- `[PASS]` **Zero Patient Overlap**
- `[PASS]` **Test Quarantine**
- `[PASS]` **Dataset Shapes [B, 3, 3, 224, 224]**
- `[PASS]` **Coordinate Bounds & Normalization**
- `[PASS]` **Binary Labels (0/1)**
- `[PASS]` **ROI Extraction & Fallback**
- `[PASS]` **Model Forward Pass**
- `[PASS]` **Model Backward Pass**
- `[PASS]` **Gradient Integrity (No NaN/Inf)**
- `[PASS]` **AMP Memory (<3.5 GB VRAM)**
- `[PASS]` **No Baseline Mutation**

---

### Status: `[READY] V3-A TRAINING MAY START`
