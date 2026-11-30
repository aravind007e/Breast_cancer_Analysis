"""
================================================================================
Breast Cancer AI Analysis - Configuration & Constants (V6 / V7 Governance)
================================================================================
Academic Project:
"Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer,
and U-KAN-Based Medical Image Analysis"

GOVERNANCE:
- Locked V6 Test Benchmark is the ONLY final test result.
- V7 results are strictly validation-only.
- Cryptographic verification enforced for all model checkpoints.
================================================================================
"""

import os
import hashlib
from typing import Dict, Any, List, Tuple

# -----------------------------------------------------------------------------
# Base Directories & System Paths
# -----------------------------------------------------------------------------
APP_DIR = os.path.abspath(os.path.dirname(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(APP_DIR, ".."))

PROJECT_ROOTS = [
    PROJECT_ROOT,
    r"C:\Users\sys\OneDrive\Desktop\AI_CANCER_DETECTION",
    r"C:\Users\sys\Desktop\AI_CANCER_DETECTION"
]

def resolve_path(relative_or_abs_path: str) -> str:
    """Resolves path across primary OneDrive workspace and secondary local Desktop."""
    if os.path.isabs(relative_or_abs_path) and os.path.exists(relative_or_abs_path):
        return relative_or_abs_path
    
    # Try relative to current project root
    candidate = os.path.join(PROJECT_ROOT, relative_or_abs_path)
    if os.path.exists(candidate):
        return candidate
        
    for r in PROJECT_ROOTS:
        cand = os.path.join(r, relative_or_abs_path)
        if os.path.exists(cand):
            return cand
            
    return relative_or_abs_path

# -----------------------------------------------------------------------------
# Protected Model Checkpoints & Cryptographic MD5 Hashes
# -----------------------------------------------------------------------------
UKAN_V6_PATH = resolve_path(os.path.join("models", "v6", "segmentation", "final", "ukan_v6_arm_g_best.pth"))
VIT_V6_PATH = resolve_path(os.path.join("models", "v6", "classification", "vit_v6_arm_c_best.pth"))

EXPECTED_MD5 = {
    'ukan_v6': '68cfc38cfbddd93d6e4a6e692fffbb34',
    'vit_v6': '508250cfc1c07af1ea7d81cc2e5a7418'
}

def verify_file_md5(filepath: str, expected_hash: str) -> Tuple[bool, str]:
    """Computes MD5 hash of file and returns verification status."""
    if not os.path.exists(filepath):
        return False, "FILE_NOT_FOUND"
    h = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096 * 1024), b""):
            h.update(chunk)
    actual_hash = h.hexdigest().lower()
    return (actual_hash == expected_hash.lower()), actual_hash

# -----------------------------------------------------------------------------
# Image Resolution & Model Dimensions
# -----------------------------------------------------------------------------
SEGMENTATION_INPUT_SIZE = (768, 768)
SEGMENTATION_WORKING_SIZE = (512, 512)
CLASSIFIER_CROP_SIZE = (224, 224)
PRIMARY_ROI_SCALES = {'local': 1.2, 'medium': 1.8, 'large': 2.5, 'context': 4.0}
TOP_K_PROPOSALS = 3
SEGMENTATION_THRESHOLD = 0.15

# -----------------------------------------------------------------------------
# Locked V6 Held-Out Independent Test Benchmark (Strictly Reported)
# -----------------------------------------------------------------------------
LOCKED_V6_TEST_METRICS = {
    "title": "Locked V6 Independent Held-Out Test Benchmark",
    "description": "Formally locked evaluation on 526 independent test scans from 235 quarantined patients. Zero patient leakage.",
    "n_scans": 526,
    "n_patients": 235,
    "patient_leakage": 0,
    "accuracy": 0.6445,
    "precision": 0.5538,
    "recall": 0.6698,
    "specificity": 0.6270,
    "binary_f1": 0.6063,
    "macro_f1": 0.6411,
    "roc_auc": 0.7087,
    "pr_auc": 0.5975,
    "confusion_matrix": {
        "tn": 195,
        "fp": 116,
        "fn": 71,
        "tp": 144
    },
    "ci_95": {
        "accuracy": "[60.46% - 68.25%]",
        "precision": "[49.42% - 61.40%]",
        "recall": "[60.38% - 73.61%]",
        "specificity": "[57.14% - 67.88%]",
        "macro_f1": "[59.82% - 67.93%]",
        "roc_auc": "[0.6653 - 0.7522]",
        "pr_auc": "[0.5338 - 0.6707]"
    }
}

# -----------------------------------------------------------------------------
# V7 Phase 6 Validation-Only Ablation Benchmark (Validation Cohort Only)
# -----------------------------------------------------------------------------
V7_VALIDATION_ARMS = [
    {
        "arm": "Arm A",
        "name": "V6 Reference",
        "description": "V6 Arm-C reference (Single ROI + Multi-Scale ViT)",
        "best_epoch": "Locked",
        "accuracy": 71.90,
        "macro_f1": 71.05,
        "roc_auc": 0.7787,
        "sensitivity": 60.14
    },
    {
        "arm": "Arm B",
        "name": "K3 Frozen",
        "description": "K=3 + Frozen ViT Backbone",
        "best_epoch": 13,
        "accuracy": 71.16,
        "macro_f1": 70.69,
        "roc_auc": 0.7671,
        "sensitivity": 74.88
    },
    {
        "arm": "Arm C",
        "name": "K3 Last2",
        "description": "K=3 + Last 2 ViT blocks fine-tuned (Blocks 10-11)",
        "best_epoch": 11,
        "accuracy": 78.56,
        "macro_f1": 77.13,
        "roc_auc": 0.8248,
        "sensitivity": 68.72
    },
    {
        "arm": "Arm D",
        "name": "K3 Last4",
        "description": "K=3 + Last 4 ViT blocks fine-tuned (Blocks 8-11)",
        "best_epoch": 5,
        "accuracy": 75.42,
        "macro_f1": 74.75,
        "roc_auc": 0.8423,
        "sensitivity": 75.83
    },
    {
        "arm": "Arm E2",
        "name": "K5 Last2",
        "description": "K=5 + Last 2 ViT blocks fine-tuned",
        "best_epoch": 1,
        "accuracy": 74.68,
        "macro_f1": 73.74,
        "roc_auc": 0.8186,
        "sensitivity": 71.56
    }
]

# -----------------------------------------------------------------------------
# CBIS-DDSM Dataset Cohort Statistics
# -----------------------------------------------------------------------------
DATASET_STATS = {
    "total_records": 3568,
    "total_patients": 1566,
    "splits": {
        "train": {"scans": 2501, "patients": 1096, "pct": "70.1%"},
        "validation": {"scans": 541, "patients": 235, "pct": "15.2%"},
        "test": {"scans": 526, "patients": 235, "pct": "14.7%"}
    },
    "patient_overlap": 0,
    "class_distribution": {
        "benign": 2111,
        "malignant": 1457,
        "benign_pct": "59.16%",
        "malignant_pct": "40.84%"
    },
    "abnormality_types": {
        "calcification": 1780,
        "mass": 1788
    },
    "modality": "Screening & Diagnostic Full-Field Digital Mammography (FFDM)",
    "views": ["CC (Craniocaudal)", "MLO (Mediolateral Oblique)"]
}

# -----------------------------------------------------------------------------
# Curated Clinical Benchmark Demo Cases
# -----------------------------------------------------------------------------
DEMO_SCANS = {
    "Select a preloaded clinical benchmark case...": None,
    "Case 1: MASS_P_00001_LEFT_CC (Malignant Spiculated Mass)": {
        "type": "Mass",
        "ground_truth": "MALIGNANT",
        "local_path": resolve_path(os.path.join("data", "demo_scans", "case1_mass_malignant.jpg")),
        "image_path": r"C:\Users\sys\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.342386194811267636608694132590482924515\1-211.jpg",
        "alt_path": r"C:\Users\sys\OneDrive\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.342386194811267636608694132590482924515\1-211.jpg",
        "desc": "High-density irregular mass with radiating spiculation and parenchymal architectural distortion."
    },
    "Case 2: MASS_P_00004_LEFT_CC (Benign Circumscribed Mass)": {
        "type": "Mass",
        "ground_truth": "BENIGN",
        "local_path": resolve_path(os.path.join("data", "demo_scans", "case2_mass_benign.jpg")),
        "image_path": r"C:\Users\sys\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.89180046211022531834352631483669346540\1-250.jpg",
        "alt_path": r"C:\Users\sys\OneDrive\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.89180046211022531834352631483669346540\1-250.jpg",
        "desc": "Well-circumscribed oval mass with smooth boundaries, classic benign fibroadenoma appearance."
    },
    "Case 3: CALC_P_00005_RIGHT_CC (Malignant Microcalcifications)": {
        "type": "Calcification",
        "ground_truth": "MALIGNANT",
        "local_path": resolve_path(os.path.join("data", "demo_scans", "case3_calc_malignant.jpg")),
        "image_path": r"C:\Users\sys\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.47414316010368386519740343172775938548\1-188.jpg",
        "alt_path": r"C:\Users\sys\OneDrive\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.47414316010368386519740343172775938548\1-188.jpg",
        "desc": "Clustered fine pleomorphic microcalcifications with linear ductal branching distribution."
    },
    "Case 4: CALC_P_00011_LEFT_CC (Benign Punctate Calcifications)": {
        "type": "Calcification",
        "ground_truth": "BENIGN",
        "local_path": resolve_path(os.path.join("data", "demo_scans", "case4_calc_benign.jpg")),
        "image_path": r"C:\Users\sys\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.389208391412680785736990872734216560014\1-198.jpg",
        "alt_path": r"C:\Users\sys\OneDrive\Desktop\Capstone\datasets\jpeg\1.3.6.1.4.1.9590.100.1.2.389208391412680785736990872734216560014\1-198.jpg",
        "desc": "Scattered round punctate microcalcifications consistent with benign fibrocystic/adenosis changes."
    }
}

# -----------------------------------------------------------------------------
# Research & Safety Disclaimer
# -----------------------------------------------------------------------------
SAFETY_DISCLAIMER_SHORT = (
    "Research prototype only. This system is not a clinical diagnostic tool. "
    "Predictions are AI-assisted research outputs and should not replace evaluation by a qualified medical professional."
)

SAFETY_DISCLAIMER_FULL = (
    "NOTICE: This web platform is an experimental academic prototype developed exclusively "
    "for peer-reviewed machine learning research and computer-assisted diagnostic exploration. "
    "It is NOT an FDA-approved or CE-marked medical device. All localized segmentation boundaries, "
    "risk likelihood estimates, and attention saliency heatmaps are algorithmic research artifacts "
    "and MUST NOT be utilized for medical triage, clinical decision-making, or treatment planning."
)
