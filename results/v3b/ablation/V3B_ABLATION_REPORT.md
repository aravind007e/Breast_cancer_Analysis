# V3-B Multi-Scale ROI Classification Ablation Suite Report

## Controlled Validation Ablations (Quarantined Test Cohort)

| Ablation ID | Configuration | Fusion Mode | Local Res | Val Acc (%) | Val Macro-F1 (%) | Val ROC-AUC | Val PR-AUC | Malignant Recall (%) | Specificity (%) |
|---|---|---|---|---|---|---|---|---|---|
| **A** | Baseline Single ROI (Local Only 224x224) | `single_roi` | 224x224 | 64.14% | **62.44%** | 0.6751 | 0.5534 | 54.98% | 70.00% |
| **B** | Machine-ROI Local Only (224x224) | `single_roi` | 224x224 | 64.14% | **62.44%** | 0.6751 | 0.5534 | 54.98% | 70.00% |
| **C** | Local + Medium Context (MLP Fusion 224x224) | `mlp` | 224x224 | 68.02% | **66.42%** | 0.7511 | 0.6352 | 59.24% | 73.64% |
| **D** | Local + Medium + Large Context (MLP Fusion 224x224) | `mlp` | 224x224 | 67.10% | **65.91%** | 0.7441 | 0.6287 | 62.09% | 70.30% |
| **E** | Cross-Attention Fusion (Local attends to Medium+Large 224x224) | `cross_attention` | 224x224 | 65.80% | **63.04%** | 0.7133 | 0.6133 | 49.29% | 76.36% |
| **F** | Cross-Attention + High-Res Local (384x384 Local + 224x224 Context) | `cross_attention` | 384x384 | 66.73% | **64.98%** | 0.7001 | 0.5996 | 56.87% | 73.03% |
