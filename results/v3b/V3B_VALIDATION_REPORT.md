# V3-B Validation Training & Evaluation Report

## Experiment Summary
- **Model:** V3-B Multi-Scale ViT with Cross-Attention Token Fusion
- **Upstream Segmentor:** Frozen V2-B MultiScaleUKAN (`models/v2b/segmentation/ukan_v2b_best.pth`)
- **Global Best Checkpoint:** Stage 2 (Epoch 19)
- **Validation Dataset:** 541 mammograms (235 patients, strictly patient-level isolated)
- **Test Set Status:** 100% QUARANTINED (0 evaluations performed)

## Overall Validation Metrics
- **Accuracy:** 69.32%
- **Macro-F1:** 66.65%
- **ROC-AUC:** 0.6933
- **PR-AUC:** 0.5814
- **Malignant Recall (Sensitivity):** 52.61%
- **Specificity:** 80.00%

## Confusion Matrix
- **True Positives:** 111
- **True Negatives:** 264
- **False Positives:** 66
- **False Negatives:** 100

## Error Analysis & Subgroup Performance
- **Pathology - BENIGN (N=209):** Acc=77.03%, F1=43.51%, AUC=nan
- **Pathology - MALIGNANT (N=211):** Acc=52.61%, F1=34.47%, AUC=nan
- **Abnormality - MASS (N=244):** Acc=68.85%, F1=68.31%, AUC=0.7061
- **Abnormality - CALCIFICATION (N=297):** Acc=69.70%, F1=63.67%, AUC=0.6711
- **ROI_Source - machine_roi (N=362):** Acc=64.36%, F1=63.32%, AUC=0.6509
- **ROI_Source - fallback (N=179):** Acc=79.33%, F1=71.91%, AUC=0.7381
