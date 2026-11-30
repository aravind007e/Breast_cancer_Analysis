# Complete LaTeX Research Paper Package

**Paper Title:** Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis  
**Authors:** K. Sai Chandu, M. Aravind, L. Rahul, P. Niraj, and Dr. Putta Durga (Corresponding Author / Guide)  
**Affiliation:** School of Computer Science and Engineering (SCOPE), VIT-AP University, Amaravati, Andhra Pradesh, India  
**Formally Frozen Model:** V8 (Phase 2 Arm F: Dual-Resolution U-KAN $K=3$ Proposals + Fine-Tuned ViT Backbone)  
**Primary Test Benchmark:** 525 scans from 235 quarantined patients (Zero Patient-Level Leakage)  

---

## 1. Directory Contents & Structure

```
research_paper_latex/
├── main.tex           # Primary IEEEtran conference/journal research paper source (Recommended for Overleaf)
├── main_article.tex   # Standard article document class version (100% portable for local standard LaTeX engines)
├── references.bib     # Complete BibTeX bibliography with verified citations and DOIs
├── latexmkrc          # Automated build configuration for latexmk
├── README.md          # This documentation and compilation guide
└── figures/           # Dedicated directory containing all vector PDF and 600 DPI raster PNG figures:
    ├── fig01_system_architecture.pdf / .png
    ├── fig02_dataset_distribution.pdf / .png
    ├── fig03_preprocessing_pipeline.pdf / .png
    ├── fig04_ukan_segmentation_evaluation.pdf / .png
    ├── fig05_classification_evaluation.pdf / .png
    ├── fig06_generation_comparison.pdf / .png
    ├── fig07_error_analysis.pdf / .png
    ├── fig08_qualitative_case_gallery.pdf / .png
    ├── fig09_attention_explainability.pdf / .png
    ├── fig10a_composite_preprocessing_2x3.pdf / .png
    ├── fig10b_composite_segmentation_2x3.pdf / .png
    ├── fig10c_composite_classification_triptych.pdf / .png
    ├── fig10d_composite_model_comparison.pdf / .png
    ├── fig10e_composite_architecture.pdf / .png
    └── fig10f_composite_qualitative_gallery.pdf / .png
```

---

## 2. Compilation Instructions

### Option A: Upload Directly to Overleaf (Recommended)

1. Compress the entire `research_paper_latex` folder into a `.zip` archive (e.g. `research_paper_latex.zip`).
2. Log into **[Overleaf](https://www.overleaf.com/)**.
3. Click **New Project** $\to$ **Upload Project** and select `research_paper_latex.zip`.
4. In Overleaf project settings:
   - **Compiler:** `pdfLaTeX` (Default) or `XeLaTeX`
   - **Main document:** `main.tex`
5. Click **Recompile**. The complete, publication-quality PDF will compile seamlessly with all embedded vector figures and citations.

### Option B: Local Compilation via Command Line (TeX Live / MiKTeX / MacTeX)

#### Using `latexmk` (Automated):
```bash
cd research_paper_latex
latexmk -pdf main.tex
```

#### Using standard `pdflatex` and `bibtex` (Manual sequence):
```bash
cd research_paper_latex
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

*Note on Local IEEEtran Dependencies:* If your local minimal LaTeX installation does not have `IEEEtran.cls` pre-installed, you can compile the universal article version without installing external classes:
```bash
pdflatex main_article.tex
bibtex main_article
pdflatex main_article.tex
pdflatex main_article.tex
```

---

## 3. Included Figures and Manuscript Mapping

| Figure in Paper | File Name | Paper Section | Visualized Content |
|---|---|---|---|
| **Fig. 1** | `fig01_system_architecture.pdf` | Section III: Proposed Methodology | Complete end-to-end flowchart of the V8 Arm F pipeline. |
| **Fig. 2** | `fig02_dataset_distribution.pdf` | Section IV: Materials & Setup | CBIS-DDSM dataset distribution, 3,568 scans, 1,566 quarantined patients. |
| **Fig. 3** | `fig03_preprocessing_pipeline.pdf` | Section III-A: Preprocessing | Adaptive spatial 2D Wiener filter, CLAHE, residual map, dynamic range CDF, transect. |
| **Fig. 4** | `fig04_ukan_segmentation_evaluation.pdf` | Section III-B: Segmentation | Dual-resolution U-KAN predictions, GT overlays, pixel-level TP/FP/FN error maps. |
| **Fig. 5** | `fig05_classification_evaluation.pdf` | Section V-A: Classification | 9-panel evaluation: Confusion matrix, ROC (0.6947), PR (0.5857), CIs, calibration. |
| **Fig. 6** | `fig06_generation_comparison.pdf` | Section V-B: Model Comparison | Cross-generation benchmarks (V5 $\to$ V6 $\to$ V8 $\to$ V9), sensitivity-specificity trade-off. |
| **Fig. 7** | `fig07_error_analysis.pdf` | Section V-C: Error Analysis | Stratified breakdown of 186 test errors (113 FP vs 73 FN), lesion type, views, IoU strata. |
| **Fig. 8** | `fig08_qualitative_case_gallery.pdf` | Section VI-B: Qualitative Results | Clinical case gallery of verified test diagnoses (TP Mass, TP Calc, TN Mass, TN Calc, FP, FN). |
| **Fig. 9** | `fig09_attention_explainability.pdf` | Section VI-A: Explainability | Authentic 12-layer ViT Attention Rollout saliency on malignant vs benign margins. |

---

## 4. Locked Final V8 Experimental Results (Reference Standard)

Every numerical value and table in the LaTeX paper matches the locked experimental results:

- **Primary Held-Out Test Cohort:** 525 scans across 235 quarantined patients
- **Patient Leakage:** Strictly 0 (Zero inter-split patient overlap)
- **Overall Accuracy:** **64.57%** [95% Bootstrap CI: 59.06% -- 69.79%]
- **Macro-Average F1:** **64.18%** [95% Bootstrap CI: 58.80% -- 69.01%]
- **Binary F1 (Malignant):** **60.43%** [95% Bootstrap CI: 54.03% -- 66.09%]
- **ROC-AUC Score:** **0.6947** [95% Bootstrap CI: 0.6309 -- 0.7474]
- **PR-AUC (Average Precision):** **0.5857** [95% Bootstrap CI: 0.5059 -- 0.6723]
- **Sensitivity (Malignant Recall):** **66.05%** [95% Bootstrap CI: 58.85% -- 72.93%]
- **Specificity (Benign Retention):** **63.55%** [95% Bootstrap CI: 54.58% -- 71.56%]
- **Precision (PPV):** **55.69%** [95% Bootstrap CI: 47.88% -- 63.27%]
- **Brier Calibration Score:** **0.3143**
- **Expected Calibration Error (ECE):** **29.87%** (Raw ViT logits)
- **Confusion Matrix:** $\text{TN} = 197$, $\text{FP} = 113$, $\text{FN} = 73$, $\text{TP} = 142$
- **Checkpoint MD5 Hash:** `882313ce67adca01bffa699a180719c4` (`models/final_v8/vit_v8_final.pth`)

---

## 5. Model Evolution Rationale (V8 vs V9)

The paper explicitly documents why **V8 Arm F is the formally frozen final reported model**:
- **V8 Arm F:** Accuracy: 64.57%, Macro-F1: 64.18%, Sensitivity: 66.05%, Specificity: 63.55%.
- **V9 Arm G:** Accuracy: 62.86%, Macro-F1: 62.86%, Sensitivity: 76.28%, Specificity: 53.55%.
- While V9 increased sensitivity (+10.23\%), it suffered a steep drop in specificity (-10.00\%) and overall accuracy (-1.71\%), precipitating an unacceptable false-alarm burden (144 false positives). V8 provides superior diagnostic stability and balanced trade-offs.

---

## 6. Scientific Governance & Ethical Use Notice

This paper presents an **academic research prototype** developed exclusively for machine learning benchmarking and medical image analysis research on the CBIS-DDSM dataset. It is **not** an FDA-approved or clinically certified medical device. Algorithmic outputs, segmentation boundaries, and attention heatmaps must not be utilized for medical triage or treatment decisions.
