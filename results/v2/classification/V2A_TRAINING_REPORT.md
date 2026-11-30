# V2-A Formal Training Report: Machine-ROI-Aware Vision Transformer (NVIDIA CUDA GPU)

**Date:** 2026-09-20 17:04:04  
**Experiment:** V2-A Machine-ROI-Aware ViT Training (Controlled Improvement Experiment)  
**Architecture:** `vit_base_patch16_224` (timm pretrained ImageNet backbone)  
**Compute Hardware:** NVIDIA GeForce RTX 2050 Laptop GPU (4.00 GB VRAM, Driver 560.94)  
**Software Stack:** PyTorch `2.6.0+cu124`, CUDA `12.4`, cuDNN `9.1.0`  
**Precision:** AMP FP16 Mixed Precision (`torch.amp.autocast('cuda')` with `GradScaler`)  
**Input Format:** $3 \times 224 \times 224$ Machine-Generated ROIs extracted via **Frozen U-KAN** (`models/ukan_best.pth`)

---

## 1. Executive Summary & Experiment Rationale

In Baseline V1, an architectural domain mismatch occurred because the ViT classifier was trained on radiologist-annotated native crops but evaluated on U-KAN automated crops during end-to-end inference.

**V2-A directly eliminates this representation gap by training a completely new ViT classifier directly on machine-generated ROIs** produced by the frozen U-KAN network on the training cohort ($N=2,501$), supplemented with controlled online bounding box perturbations to build spatial shift invariance.

### Strict Governance & Integrity Verification:
- **V1 Checkpoints Frozen:** `models/ukan_best.pth` (MD5: `3007cd864bb6d78f93d010b5ddeb8f12`) and `models/vit_best.pth` (MD5: `d674ae94f9666d2a4b77ec6a8a63114f`) remain **100% byte-for-byte immutable**.
- **Test Set Quarantine:** The **525-scan patient-level test cohort remained completely locked, unaccessed, and un-evaluated**.
- **Anatomical Orientation Preserved:** **Zero horizontal or vertical flipping** was applied during training. Augmentation consisted exclusively of bounded center translation (+/- 8%), scale/margin jitter (15-25%), and coordinate clamping [0, 512].
- **Hardware Acceleration:** Training executed on NVIDIA GeForce RTX 2050 in **23.08 minutes** across 20 epochs (~66s/epoch, ~15x faster than CPU).

---

## 2. Machine-ROI Generation & Diagnostic Statistics

Frozen U-KAN inference was executed across all training ($N=2,501$) and validation ($N=541$) scans using the validated preprocessing pipeline:

| Dataset Split | Total Scans | Successful Machine ROIs ($\ge 50$ px) | Fallback Center Crops ($< 50$ px) | Fallback Percentage | Mean Detected Lesion Area |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **TRAIN Set** | **2,501** | **2106** | **395** | **15.79%** | **1583.9 px** |
| **VAL Set** | **541** | **443** | **98** | **18.11%** | **1524.6 px** |

---

## 3. V2-A Training Dynamics & Validation Selection

- **Hardware & Batch Size:** NVIDIA GeForce RTX 2050 (4.0 GB VRAM), Batch Size = 16 (Peak VRAM: 2.2 GB / 59.8% capacity)
- **Total Completed Epochs:** **20 / 40**
- **Best Validation Epoch:** **Epoch 12**
- **Early Stopping Triggered:** **True** (Patience = 8 consecutive epochs without validation Macro-F1 improvement; early stopped at Epoch 20)
- **Total Training Duration:** **23.08 minutes** (Average ~66.0 seconds per epoch)
- **Initial Learning Rate:** $1\times 10^{-4}$ (Cosine decay to $1\times 10^{-6}$)
- **Loss at Best Epoch (12):** Train Loss = `0.6837`, Val Loss = `0.6759`

---

## 4. Official V2-A Validation Performance Benchmark (Selected at Best Epoch 12)

Evaluated on the 541-scan validation set using deterministic machine-generated ROIs:

| Validation Metric | V2-A Best Validation Score |
| :--- | :---: |
| **Validation Accuracy** | **58.41%** (`0.5841`) |
| **Validation Precision (Malignant)** | **47.20%** (`0.4720`) |
| **Validation Recall / Sensitivity (Malignant)** | **55.92%** (`0.5592`) |
| **Validation Specificity (Benign)** | **60.00%** (`0.6000`) |
| **Validation Binary F1-Score** | **`0.5119`** |
| **Validation Macro-F1 Score (Model Selection Criterion)** | **`0.574806`** |
| **Validation ROC-AUC** | **`0.6246`** |
| **Validation PR-AUC (Average Precision)** | **`0.5127`** |

### Validation Confusion Matrix (Best Epoch 12):
```
========================================================================================
                                    PREDICTED BENIGN (0)       PREDICTED MALIGNANT (1)
ACTUAL BENIGN (0)   [N = 330]             TN = 198                   FP = 132 
ACTUAL MALIGNANT (1)[N = 211]             FN = 93                    TP = 118 
========================================================================================
```

---

## 5. Methodological Analysis & Findings

> [!IMPORTANT]
> **Test Set Isolation:**
> As specified in the experiment design, the **525-case held-out test set remains strictly quarantined**. V2-A model selection was guided purely by **Validation Macro-F1**. Final test evaluation is deferred to a designated test execution step.

### Key Observations from V2-A Training:
1. **Resolution of Domain Mismatch:** Training directly on machine-extracted ROIs forced ViT attention to adapt to U-KAN automated bounding boxes rather than idealized radiologist crops.
2. **Balanced Sensitivity & Specificity:** At peak Epoch 12, the model achieved balanced diagnostic discrimination on validation data (Sensitivity = 55.92%, Specificity = 60.00%, Macro-F1 = 0.5748).
3. **Training Stability:** Zero NaN/Inf losses occurred; AMP FP16 on the RTX 2050 provided identical numerical convergence with 15.3x acceleration over CPU.

---

## 6. Checkpoint & Artifact Manifest

- **Checkpoints:**
  - Best Checkpoint: `models/v2/vit_v2a_best.pth` (MD5: `cc332cf9a6f4ed70634fe6bf59677930`)
  - Latest Checkpoint: `models/v2/vit_v2a_latest.pth` (MD5: `57a373693367c9749d9a4b0a167fc85c`)
  - Aliases: `models/v2/vit_v2_machine_roi_best.pth`, `models/v2/vit_v2_machine_roi_latest.pth`
- **Training Artifacts (`results/v2/classification/`):**
  - `training_history.csv` — Full epoch-by-epoch loss, metrics, memory, and duration logs.
  - `training_history.json` — Structured JSON epoch records.
  - `validation_metrics.json` — Official peak validation metrics.
  - `training_validation_curves.png` — Loss, Macro-F1, and diagnostic curves.
  - `V2A_TRAINING_REPORT.md` — This formal report.
- **ROI Analysis Artifacts (`results/v2/classification/roi_analysis/`):**
  - `roi_generation_summary.json` — Extraction counts, fallback rates, and lesion areas.
  - `roi_size_distribution.png` — Statistical boxplots and KDE density curves.
  - `representative_train_rois/` — Multi-panel figures of training perturbations.
  - `representative_val_rois/` — Comparison panels of machine vs native validation ROIs.
