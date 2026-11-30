import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, average_precision_score, confusion_matrix

df = pd.read_csv('results/v6/test/v6_test_predictions.csv')
y_true = df['true_label'].values
y_pred = df['predicted_label'].values
y_prob = df['malignant_probability'].values

cm = confusion_matrix(y_true, y_pred)
tn, fp, fn, tp = cm.ravel()
acc = accuracy_score(y_true, y_pred)
prec = precision_score(y_true, y_pred)
rec = recall_score(y_true, y_pred)
spec = tn / (tn + fp)
f1_bin = f1_score(y_true, y_pred, average='binary')
f1_mac = f1_score(y_true, y_pred, average='macro')
roc = roc_auc_score(y_true, y_prob)
pr = average_precision_score(y_true, y_prob)

print('INDEPENDENTLY RECALCULATED METRICS:')
print(f'Total scans: {len(y_true)}, Unique patients: {df["patient_id"].nunique()}')
print(f'TN: {tn}, FP: {fp}, FN: {fn}, TP: {tp}')
print(f'Accuracy: {acc:.4f} ({acc*100:.2f}%)')
print(f'Precision: {prec:.4f} ({prec*100:.2f}%)')
print(f'Recall: {rec:.4f} ({rec*100:.2f}%)')
print(f'Specificity: {spec:.4f} ({spec*100:.2f}%)')
print(f'Binary F1: {f1_bin:.4f} ({f1_bin*100:.2f}%)')
print(f'Macro F1: {f1_mac:.4f} ({f1_mac*100:.2f}%)')
print(f'ROC-AUC: {roc:.4f}')
print(f'PR-AUC: {pr:.4f}')

# Subgroup: Mass
df_mass = df[df['abnormality_type'].str.upper() == 'MASS']
y_m_true = df_mass['true_label'].values
y_m_pred = df_mass['predicted_label'].values
y_m_prob = df_mass['malignant_probability'].values
cm_m = confusion_matrix(y_m_true, y_m_pred)
tn_m, fp_m, fn_m, tp_m = cm_m.ravel()
print('\nMass Subgroup:')
print(f'Count: {len(df_mass)}, Acc: {accuracy_score(y_m_true, y_m_pred)*100:.2f}%, Sens: {recall_score(y_m_true, y_m_pred)*100:.2f}%, Spec: {(tn_m/(tn_m+fp_m))*100:.2f}%, ROC: {roc_auc_score(y_m_true, y_m_prob):.4f}')

# Subgroup: Calcification
df_calc = df[df['abnormality_type'].str.upper() != 'MASS']
y_c_true = df_calc['true_label'].values
y_c_pred = df_calc['predicted_label'].values
y_c_prob = df_calc['malignant_probability'].values
cm_c = confusion_matrix(y_c_true, y_c_pred)
tn_c, fp_c, fn_c, tp_c = cm_c.ravel()
print('\nCalcification Subgroup:')
print(f'Count: {len(df_calc)}, Acc: {accuracy_score(y_c_true, y_c_pred)*100:.2f}%, Sens: {recall_score(y_c_true, y_c_pred)*100:.2f}%, Spec: {(tn_c/(tn_c+fp_c))*100:.2f}%, ROC: {roc_auc_score(y_c_true, y_c_prob):.4f}')

