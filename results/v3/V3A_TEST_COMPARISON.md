# V3-A Benchmark Comparison Summary: V1 vs. V2-A vs. V3-A (Primary & Secondary)

**Evaluation Dataset:** Locked 525-Scan / 235-Patient CBIS-DDSM Test Cohort (310 Benign, 215 Malignant)  
**Strict Protocol:** Fixed 0.50 Malignant Classification Threshold | No Test-Time Augmentation | Zero Patient Overlap  

---

## 1. Locked Test Set Benchmark Comparison Table

| Metric | V1 End-to-End Pipeline (Frozen Baseline) | V2-A Machine-ROI ViT (Frozen Baseline) | V3-A Stage 1 Best (Primary Candidate) | V3-A Stage 2 Best (Joint Fine-Tuning) |
| :--- | :---: | :---: | :---: | :---: |
| **Model Checkpoint** | `models/vit_best.pth` | `models/v2/vit_v2a_best.pth` | `models/v3/checkpoints/vit_v3a_stage1_best.pth` | `models/v3/checkpoints/vit_v3a_stage2_best.pth` |
| **Backbone Status** | Fully Fine-Tuned (Single Crop) | Fully Fine-Tuned (Single Machine ROI) | **Frozen ViT Backbone** (3 Concentric Crops) | **Top 2 Blocks Unfrozen** (3 Concentric Crops) |
| **Validation Macro-F1** | 64.57% | 57.48% | **69.98%** (Epoch 7) | 65.98% (Epoch 17) |
| **Test Accuracy** | 52.57% (276/525) | 56.76% (298/525) | **53.90%** (283/525) | **58.86%** (309/525) |
| **95% Bootstrap CI (Acc)** | `[48.19%, 56.76%]` | `[52.57%, 60.95%]` | `[49.71%, 57.90%]` | `[54.86%, 63.05%]` |
| **Test Macro-F1** | 41.06% | 56.46% | **53.47%** | **57.85%** |
| **95% Bootstrap CI (F1)** | `[36.42%, 45.33%]` | `[52.18%, 60.52%]` | `[49.13%, 57.37%]` | `[53.72%, 61.85%]` |
| **Test ROC-AUC** | 0.3972 | 0.6223 | **0.5567** | **0.6041** |
| **95% Bootstrap CI (AUC)** | `[0.3470, 0.4485]` | `[0.5742, 0.6698]` | `[0.5059, 0.6078]` | `[0.5550, 0.6553]` |
| **Test PR-AUC** | 0.3732 | 0.5627 | **0.4910** | **0.5458** |
| **Malignant Recall (Sens)** | 10.23% (22/215) | 59.07% (127/215) | **53.95%** (116/215) | **53.02%** (114/215) |
| **Benign Specificity** | 81.94% (254/310) | 55.16% (171/310) | **53.87%** (167/310) | **62.90%** (195/310) |
| **Malignant Precision** | 28.21% (22/78) | 47.74% (127/266) | **44.79%** (116/259) | **49.78%** (114/229) |
| **Benign Precision** | 56.82% (254/447) | 66.02% (171/259) | **62.78%** (167/266) | **65.88%** (195/296) |
| **Confusion Matrix** | `TN=254, FP=56, FN=193, TP=22` | `TN=171, FP=139, FN=88, TP=127` | `TN=167, FP=143, FN=99, TP=116` | `TN=195, FP=115, FN=101, TP=114` |

---

## 2. Key Takeaways & Scientific Comparison

1. **Validation Performance $\neq$ Test Generalization (Stage 1 Finding):**
   - Stage 1 achieved the highest validation performance of all models (**71.90% Accuracy**, **69.98% Macro-F1**), but dropped to **53.90% Accuracy** on the locked test cohort.
   - Restricting training strictly to the classification head over multi-scale ImageNet-21k feature concatenations led to feature-distribution overfitting on the validation set that failed to transfer to unseen mammographic cases.

2. **Stage 2 Joint Fine-Tuning Provides Superior Test Generalization:**
   - When the top 2 transformer blocks were unfrozen in Stage 2, the model adapted its visual attention mechanisms to mammographic multi-scale context.
   - Stage 2 achieved **58.86% Accuracy** and **57.85% Macro-F1**, achieving the **highest test accuracy across all experiments to date** (+2.10% over V2-A, +6.29% over V1).

3. **Mass vs. Calcification Asymmetry:**
   - **Mass Lesions:** Stage 2 reached **59.93% Accuracy**, **58.14% Malignant Recall**, **61.59% Specificity**, and **0.6463 ROC-AUC** (outperforming V2-A's 52.81% accuracy on masses).
   - **Calcifications:** 46.90% of calcifications defaulted to fallback crops due to small lesion area, limiting calcification accuracy to 57.75%.

4. **Recommendation:**
   - Proceed to **V3-B** investigating cross-attention token fusion (replacing MLP feature concatenation) and a multi-scale / high-resolution patch encoder for calcifications.
