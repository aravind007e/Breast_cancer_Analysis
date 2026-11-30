# Environment & System Compatibility Report

**Project Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Date of Audit:** November 2026  
**Auditor:** Senior ML QA Automation Engineer & Medical Image Analysis Researcher  

---

## 1. Operating System & Platform Architecture

| Parameter | Detected Value | Verification Method |
| :--- | :--- | :--- |
| **Operating System** | Windows 10/11 x64 (Build 10.0.26100) | Python `sys.platform`, PowerShell |
| **System Architecture** | AMD64 / x86_64 | Python `platform.machine()` |
| **Working Directory** | `c:\Users\sys\Desktop\AI_CANCER_DETECTION` | Workspace Root |
| **Mirror Directory** | `c:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION` | Resolved in `app/config.py` |

---

## 2. Hardware Compute Acceleration & Device Profile

| Hardware Component | Detected Specification | Operational Status |
| :--- | :--- | :--- |
| **Compute Device** | `NVIDIA GeForce RTX 2050 Laptop GPU` | **Active & Accelerated** |
| **Dedicated VRAM** | 4,096 MB (4.0 GB GDDR6) | Verified via `torch.cuda` |
| **CUDA Runtime** | CUDA 12.4 | Active (`torch.cuda.is_available() == True`) |
| **CUDA Device Count** | 1 | Verified |
| **CPU Architecture** | x86_64 Multi-Core Host Processor | Verified with CPU Fallback Mode |
| **CPU Fallback Support** | Verified Cleanly (`torch.device('cpu')`) | Validated in Step 10 of Smoke Test |

---

## 3. Python Runtime & Core Dependency Inventory

All dependencies were verified in the active project Python environment without unnecessary package reinstalls or breaking upgrades.

| Package | Detected Version | Required Version (req.txt) | Status | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Python** | **3.12.10** | `>= 3.10` | **PASS** | Official 64-bit CPython release |
| **PyTorch (`torch`)** | **2.6.0+cu124** | `>= 2.0.0` | **PASS** | Native CUDA 12.4 acceleration enabled |
| **`torchvision`** | **0.21.0+cu124** | `>= 0.15.0` | **PASS** | Tensor vision operations functional |
| **`timm`** | **1.0.15** | `>= 0.9.0` | **PASS** | Vision Transformer (`vit_base_patch16_224`) backbone |
| **`numpy`** | **2.2.3** | `>= 1.24.0` | **PASS** | Core array manipulation |
| **`scipy`** | **1.15.2** | `>= 1.10.0` | **PASS** | Wiener filter 2D local variance & statistics |
| **`pandas`** | **2.2.3** | `>= 2.0.0` | **PASS** | Metadata and cohort split ingestion |
| **`scikit-learn`** | **1.6.1** | `>= 1.2.0` | **PASS** | ROC-AUC, PR-AUC, confusion matrix, bootstrap CIs |
| **`opencv-python`** | **4.11.0.86** | `>= 4.8.0` | **PASS** | CLAHE, morphological connected components, resizing |
| **`Pillow`** | **11.1.0** | `>= 9.5.0` | **PASS** | Image I/O and format decoding |
| **`matplotlib`** | **3.10.0** | `>= 3.7.0` | **PASS** | Research figures, ROC/PR curves, confusion matrices |
| **`seaborn`** | **0.13.2** | `>= 0.12.0` | **PASS** | Heatmap rendering and statistical plots |
| **`pyyaml`** | **6.0.2** | `>= 6.0` | **PASS** | `config.yaml` configuration parsing |
| **`streamlit`** | **1.42.0** | `>= 1.28.0` | **PASS** | Interactive multi-page research dashboard |
| **`altair`** | **5.5.0** | `>= 5.0.0` | **PASS** | Streamlit interactive chart rendering |
| **`pydicom`** | **3.0.1** | `>= 2.4.0` | **PASS** | Native DICOM medical mammography parser |
| **`unittest`** | Standard Library | Built-in | **PASS** | Automated test framework |

---

## 4. Cryptographic Model Checkpoint Integrity

All model weight files are cryptographically locked using MD5 hashes to guarantee zero weight tampering or silent corruption:

| Checkpoint Name | File Path | Expected MD5 Hash | Actual MD5 Hash | Verification |
| :--- | :--- | :---: | :---: | :---: |
| **V6 U-KAN (Arm G Best)** | `models/v6/segmentation/final/ukan_v6_arm_g_best.pth` | `68cfc38cfbddd93d6e4a6e692fffbb34` | `68cfc38cfbddd93d6e4a6e692fffbb34` | **PASS (Exact Match)** |
| **V6 ViT Classifier (Arm C Best)** | `models/v6/classification/vit_v6_arm_c_best.pth` | `508250cfc1c07af1ea7d81cc2e5a7418` | `508250cfc1c07af1ea7d81cc2e5a7418` | **PASS (Exact Match)** |
| **V5 Classifier (Arm I Best)** | `models/v5/classification/vit_v5_arm_i_best.pth` | `ec80689a43a906f89a15d7148cf7b05e` | `ec80689a43a906f89a15d7148cf7b05e` | **PASS (Exact Match)** |

---

## 5. Missing Tools & Platform Limitations

1. **LaTeX Compiler (`pdflatex` / `xelatex`):**
   - *Status:* **BLOCKED / NOT INSTALLED**.
   - *Detail:* The command `pdflatex` is not in the system `PATH`. A local TeX distribution (e.g. MiKTeX or TeX Live) is not installed on the Windows host.
   - *Mitigation:* All figure paths, citations, labels, and bib entries were programmatically verified via automated Python test suite `tests/test_research_paper.py`.
2. **`pytest` Test Framework:**
   - *Status:* `pytest` CLI not installed in Python environment.
   - *Mitigation:* The project's existing test framework (`unittest`) is fully supported and executed all 42 automated tests.
3. **GPU VRAM Ceiling (4.0 GB):**
   - The laptop GPU (RTX 2050) has a dedicated 4.0 GB VRAM limit. Memory tests confirmed that inference on $768\times 768$ U-KAN and 6-token MultiScale ViT uses $\approx 1.2\text{ GB}$ VRAM, running safely within limits.

