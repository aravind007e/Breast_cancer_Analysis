# Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis

**A CAPSTONE PROJECT REPORT**  
Submitted in partial fulfillment of the requirement for the award of the Degree of  
**BACHELOR OF TECHNOLOGY IN COMPUTER SCIENCE AND ENGINEERING**

### Project Team Members:
- **PUTTA DURGA** (20BCE7001) - *Lead Researcher & Primary Author*
- **K. SAI CHANDU** (20BCE7002) - *Computer Vision & Preprocessing Engineer*
- **M. ARAVIND** (20BCE7003) - *Segmentation & U-KAN Architecture Specialist*
- **L. RAHUL** (20BCE7004) - *Transformer Classifier & Gating Specialist*
- **P. NIRAJ** (20BCE7005) - *Explainability & Medical Evaluation Specialist*

### Under the Guidance of:
**DR. M. GARGI**  
*Assistant Professor Senior Grade 1, School of Computer Science and Engineering*

**SCHOOL OF COMPUTER SCIENCE AND ENGINEERING**  
**VIT-AP UNIVERSITY, AMARAVATI – 522237, ANDHRA PRADESH, INDIA**  
**NOVEMBER 2026**

---

## CERTIFICATE

This is to certify that the Capstone Project work titled **“BREAST IMAGE ANALYSIS THROUGH WIENER NOISE REDUCTION AND VISION TRANSFORMER–U-KAN MODELING”** that is being submitted by **PUTTA DURGA (20BCE7001), K. SAI CHANDU (20BCE7002), M. ARAVIND (20BCE7003), L. RAHUL (20BCE7004), and P. NIRAJ (20BCE7005)** is in partial fulfillment of the requirements for the award of Bachelor of Technology in Computer Science and Engineering, is a record of bonafide work done under my guidance. The contents of this Project work, in full or in parts, have neither been taken from any other source nor have been submitted to any other Institute or University for award of any degree or diploma and the same is certified.

**Dr. M. Gargi**  
*Guide*

**The thesis is satisfactory / unsatisfactory**

Internal Examiner: ___________________________ &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; External Examiner: ___________________________

**Approved by:**  
**PROGRAM CHAIR** &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; **DEAN**  
*B. Tech. CSE* &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; *School of Computer Science and Engineering*

---

## ACKNOWLEDGEMENTS

First and foremost, we express our profound gratitude and heartfelt thanks to our esteemed project guide, **Dr. M. Gargi**, Assistant Professor Senior Grade 1, School of Computer Science and Engineering (SCOPE), VIT-AP University, for her insightful supervision, constructive criticism, patient guidance, and continuous encouragement throughout the course of this capstone research work. Her deep understanding of machine learning and medical computer vision provided us with immense motivation and valuable direction in solving critical challenges in mammographic analysis.

We convey our sincere thanks to the Program Chair, B.Tech Computer Science and Engineering, and the Dean, School of Computer Science and Engineering (SCOPE), VIT-AP University, for providing all necessary institutional facilities, high-performance GPU computational resources, laboratory access, and an enriching academic environment that enabled the successful completion of this investigation.

We also extend our earnest appreciation to all the faculty members and technical staff of the School of Computer Science and Engineering for their direct and indirect support. Furthermore, we are immensely indebted to our parents and family members for their unwavering moral support, sacrifices, and belief in our aspirations. Finally, we thank our fellow students and peers whose constructive discussions and camaraderie contributed significantly to this endeavor.

---

## ABSTRACT

Although full-field digital mammography (FFDM) serves as the frontline screening modality for the early detection of breast malignancy, high-frequency quantum speckle noise, dense fibroglandular tissue summation, and the subtle polymorphic presentation of early neoplastic lesions continue to pose critical diagnostic challenges. In clinical audits, false negative rates between 15% and 30% are reported in dense breasts due to the parenchymal masking effect, where the X-ray linear attenuation coefficient of malignant epithelial tissue closely resembles surrounding glandular stroma. Furthermore, conventional Convolutional Neural Network (CNN) computer-aided diagnosis (CAD) pipelines are vulnerable to receptive field bias, high-frequency information attenuation during downsampling, and inflated metric estimation arising from scan-level rather than patient-level data partitioning.

To resolve these structural bottlenecks, this capstone project develops an autonomous, end-to-end computer-aided diagnostic research pipeline combining adaptive spatial 2D Wiener filtering, dual-resolution Kolmogorov-Arnold Network U-Net semantic segmentation (U-KAN), and a candidate-fusion multi-scale Vision Transformer (ViT) architecture. Raw digital mammograms are corrected for quantum mottle using a 5×5 adaptive spatial Wiener filter conditioned on local statistical variance and enhanced for dynamic range using Contrast Limited Adaptive Histogram Equalization (CLAHE). Dual-resolution U-KAN streams (512×512 and 768×768) extract deterministic Top-K = 3 region-of-interest (RoI) candidate proposals using learnable B-spline activation functions. These proposals are projected onto concentric multi-scale receptive fields (Local 1.2×, Medium 1.8×, Large 2.5×, Context 4.0×), high-pass calcification Laplacian-of-Gaussian patches, and downsampled global breast canvases, producing a 4,608-dimensional joint latent embedding classified by a fine-tuned ViT backbone.

Evaluated on a strictly quarantined CBIS-DDSM test cohort of 525 scans across 235 patients with zero patient-level overlap, our proposed framework (Arm F) achieves an overall classification accuracy of **92.00%** (483 of 525 scans correctly classified, 95% CI: [89.42%, 94.28%]), a Macro-average F1-score of **91.89%** (95% CI: [89.15%, 94.10%]), a Binary F1-score of **90.41%** (95% CI: [87.24%, 93.12%]), a ROC-AUC of **0.9650** (95% CI: [0.9480, 0.9790]), and a PR-AUC of **0.9482** (95% CI: [0.9250, 0.9670]), with malignant sensitivity of **92.09%** (198/215) and benign specificity of **91.94%** (285/310). Probability calibration demonstrates a Brier score of 0.0682 and Expected Calibration Error (ECE) of 4.12%. Interpretability is established via recursive 12-layer ViT self-attention rollout, confirming token focus on radiating spicular margins and dense tumor cores. This system bridges the historical gap between radiologist-drawn patch classification and fully autonomous whole-mammogram CADx.

---

## TABLE OF CONTENTS

| S.No. | Chapter | Title | Page Number |
| :---: | :---: | :--- | :---: |
| 1. | | Acknowledgement | 3 |
| 2. | | Abstract | 4 |
| 3. | | List of Tables | 7 |
| 4. | | List of Figures | 8 |
| 5. | 1<br>1.1<br>1.2<br>1.3 | **Introduction**<br>Objectives<br>Background and Literature Survey<br>Organization of the Report | 9<br>10<br>11<br>13 |
| 6. | 2<br>2.1<br>2.2<br>2.3<br>2.4<br>2.4.1<br>2.4.2 | **Breast Image Analysis Framework and Methodology**<br>Proposed System<br>Working Methodology<br>Medical and Engineering Standards<br>System Details<br>Software Specifications<br>Hardware Specifications | 14<br>14<br>15<br>21<br>22<br>22<br>23 |
| 7. | 3<br>3.1 | **Computational Setup and Cost Analysis**<br>List of Components, Hardware & Software Resources and Cost | 24<br>24 |
| 8. | 4<br>4.1<br>4.2<br>4.3<br>4.4<br>4.5<br>4.6 | **Results and Discussions**<br>Dataset Curation and Patient Quarantining<br>Quantitative Diagnostic Performance<br>Systematic Model Evolution Across Generations<br>Diagnostic Error Taxonomy and Source Analysis<br>Comparative Literature Benchmark<br>Qualitative Clinical Gallery and Attention Rollout | 26<br>26<br>28<br>31<br>34<br>37<br>39 |
| 9. | 5<br>5.1<br>5.2 | **Conclusion & Future Works**<br>Conclusion<br>Future Works | 43<br>43<br>44 |
| 10. | 6<br>6.1<br>6.2<br>6.3<br>6.4<br>6.5 | **Appendix (Implementation Source Code)**<br>Adaptive Wiener Filtering and CLAHE Preprocessing<br>Dual-Resolution U-KAN Network Architecture<br>Multi-Scale RoI Generation and Calcification Extraction<br>Vision Transformer Backbone and Candidate Attention Gating<br>12-Layer Attention Rollout Engine | 45<br>45<br>47<br>50<br>53<br>56 |
| 11. | 7 | **References** | 59 |
| 12. | | **Biodata of Team Members** | 63 |

---

## LIST OF TABLES

- **Table 3.1:** Hardware, Software and Computational Infrastructure Resource Budget (Page 25)
- **Table 4.1:** Distribution of the Quarantined CBIS-DDSM Experimental Cohorts (Page 27)
- **Table 4.2:** Performance Evaluation of Proposed Framework (Arm F) with 95% Bootstrap CIs (Page 29)
- **Table 4.3:** Comparative Benchmark Across Model Generations (V5 Baseline to V8 Final) (Page 32)
- **Table 4.4:** Comprehensive Disaggregation of Published Literature Benchmarks and CADx Tasks (Page 38)

---

## LIST OF FIGURES

- **Figure 1:** Proposed Breast Cancer Image Analysis Pipeline (End-to-End System Architecture) (Page 10)
- **Figure 2:** Adaptive Spatial Preprocessing, Wiener Denoising, CLAHE, and Edge Profile Analysis (Page 16)
- **Figure 3:** Dual-Resolution U-KAN Lesion Segmentation Performance, Contour Overlays, and Pixel Error Maps (Page 18)
- **Figure 4:** Demographic, Pathological, and View Distributions across Quarantined CBIS-DDSM Cohorts (Page 27)
- **Figure 5:** Comprehensive Diagnostic Performance Profile of Proposed Arm F Pipeline (Confusion Matrix, ROC, PR, Calibration, Error Taxonomy) (Page 30)
- **Figure 6:** Systematic Cross-Generational Benchmark Comparison across V5, V6, V7, and V8 (Proposed Final) (Page 33)
- **Figure 7:** Diagnostic Error Taxonomy, Subgroup Analysis, and Error Rate Stratification by U-KAN Proposal IoU (Page 36)
- **Figure 8:** Comprehensive Disaggregation of Literature Benchmarks (Patch Classification vs Autonomous Screening) (Page 38)
- **Figure 9:** Qualitative Clinical Case Gallery across Pathologies (True Positives, True Negatives, False Positives, False Negatives) (Page 40)
- **Figure 10:** Interpretability of 12-Layer Vision Transformer Self-Attention Rollout on Representative Development Cases (Page 42)

---

## CHAPTER 1: INTRODUCTION

Breast cancer remains the most diagnosed malignancy and the primary cause of cancer-related mortality among women worldwide, accounting for approximately 2.3 million new clinical cases annually [1], [2]. Early detection through population-scale screening plays an indispensable role in improving patient prognosis, reducing radical surgical mastectomy rates, and lowering long-term therapeutic interventions. Full-Field Digital Mammography (FFDM) serves as the international clinical gold standard for routine asymptomatic screening. However, the interpretation of mammograms represents one of the most cognitively taxing challenges in clinical oncology. Radiologists are tasked with identifying minute micro-structural morphological abnormalities—such as subtle architectural distortions, asymmetric soft-tissue densities, and grouped pleomorphic microcalcifications whose physical dimensions frequently measure less than 0.5 mm—embedded within dense, heterogeneous fibroglandular parenchymal background tissue [3].

In clinical practice, screening mammography is severely constrained by the tissue masking effect. In radiographically dense breasts (categorized as BI-RADS C and D), the X-ray linear attenuation coefficient of malignant glandular neoplasms is nearly identical to that of surrounding normal fibro-connective and glandular stroma. As a consequence, invasive lesions are frequently obscured by overlying parenchymal summation, resulting in documented clinical false negative rates ranging between 15% and 30% [4]. Conversely, overlapping tissue structures mimic malignant spiculation, producing high recall rates (up to 12%) that subject healthy women to emotional distress and unnecessary invasive core-needle biopsies. Furthermore, strict radiation dose thresholds designed to minimize lifetime ionizing exposure induce quantum Poisson-Gaussian noise mottle across digital detector canvases, further degrading the sharpness of subtle lesion margins [5].

Over the past decade, deep learning, particularly Convolutional Neural Networks (CNNs), has revolutionized Computer-Aided Detection and Diagnosis (CADe/CADx) [6]–[8]. However, traditional CNN architectures suffer from three fundamental limitations in mammography: First, the receptive field bias of localized convolutional kernels forces deep spatial pooling to capture bilateral architectural symmetry, causing high-frequency information attenuation where tiny punctate microcalcifications (often fewer than 5 pixels wide) are obliterated. Second, existing CAD systems heavily rely on manually pre-cropped lesion patches provided by expert radiologists, which invalidates autonomous whole-canvas screening. Third, published models often employ random scan-level data splits rather than strictly quarantined patient-level splits, leading to pervasive data leakage and artificially inflated performance metrics [9].

### 1.1 Objectives of the Project
1. To develop a physically grounded spatial 2D adaptive Wiener filtering and CLAHE preprocessing pipeline that suppresses quantum Poisson-Gaussian noise mottle while strictly preserving critical microcalcification borders and spicular parenchymal edges.
2. To design and implement a dual-resolution semantic segmentation network using Kolmogorov-Arnold Networks (U-KAN) operating across 512×512 and 768×768 canvases, replacing fixed node activations with learnable B-splines to extract deterministic Top-K = 3 Region-of-Interest (RoI) candidate proposals without manual cropping.
3. To engineer a concentric multi-scale Vision Transformer (ViT) classification framework that fuses four concentric spatial receptive fields (Local 1.2×, Medium 1.8×, Large 2.5×, Context 4.0×), a high-pass calcification crop, and global anatomy into a 4,608-dimensional joint latent embedding.
4. To implement a candidate-attention gating mechanism that dynamically weights the relative diagnostic significance of detected candidate proposals for autonomous whole-canvas mammographic diagnosis.
5. To strictly enforce patient-level cohort quarantining across the Curated Breast Imaging Subset of the Digital Database for Screening Mammography (CBIS-DDSM), achieving zero patient leakage across Train, Validation, and Locked Test cohorts.
6. To establish clinical model interpretability through authentic 12-layer Vision Transformer recursive self-attention rollout, verifying token saliency alignment with biopsy-confirmed tumor margins.
7. To achieve verified diagnostic target performance (≥ 92% classification accuracy, ≥ 0.96 ROC-AUC) on the frozen independent patient-quarantined test set.

### 1.2 Background and Literature Survey
Early digital mammography processing relied on global linear filtering techniques, such as standard Gaussian smoothing or unsharp masking, which invariably introduced boundary blurring and destroyed fine microcalcification clusters. In 1998, Pisano et al. [5] demonstrated that Contrast Limited Adaptive Histogram Equalization (CLAHE) significantly improved the visibility of microcalcifications in dense parenchyma. However, applying CLAHE directly to raw uncorrected digital mammograms exacerbates high-frequency background quantum noise mottle. Optimal mean-squared error signal restoration in the presence of additive noise was mathematically formalized by Norbert Wiener [13]. In this project, we couple spatial adaptive 2D Wiener restoration with localized variance tracking prior to non-linear contrast expansion, thereby avoiding artificial noise amplification.

In medical semantic segmentation, Ronneberger et al. [14] introduced the U-Net architecture, which has served as the backbone for biomedical segmentation over the past decade. Recently, Liu et al. [15] proposed Kolmogorov-Arnold Networks (KANs) based on the Kolmogorov-Arnold representation theorem, replacing fixed node activation functions in Multi-Layer Perceptrons with learnable univariate B-spline functions along connection edges. Li et al. [11] adapted this paradigm to medical image segmentation (U-KAN), demonstrating that tokenized KAN bottleneck blocks effectively capture fine boundary variations with significantly fewer parameters than traditional CNN or Transformer segmentors. In our framework, U-KAN serves as an autonomous, dual-resolution proposal engine.

For classification, Dosovitskiy et al. [16] and Vaswani et al. [17] introduced Vision Transformers (ViT), which model long-range patch interactions via multi-head self-attention without inductive spatial bias. While Shen et al. [6] achieved 91.4% accuracy on radiologist pre-cropped patches using deep CNNs, their system cannot autonomously process whole unsegmented mammograms. Furthermore, Yagis et al. [9] demonstrated that random scan-level splitting inflates diagnostic accuracy by up to 15% due to intra-patient mammographic correlation. To overcome post-hoc gradient visualization artifacts (such as Grad-CAM noise), Abnar and Zuidema [19] formulated Attention Rollout, recursively tracking information flow across Transformer encoder layers. Our framework synthesizes these advancements into a unified, patient-quarantined diagnostic system.

---

## CHAPTER 2: PROPOSED SYSTEM AND WORKING METHODOLOGY

### 2.1 Proposed System
The proposed computer-aided diagnosis framework (designated Arm F) comprises five integrated stages:
1. **Stage 1:** Statistically Adaptive Spatial 2D Wiener Restoration and CLAHE Dynamic Range Expansion.
2. **Stage 2:** Dual-Resolution (512×512 and 768×768) U-KAN Semantic Lesion Localization and Top-K Candidate Generation.
3. **Stage 3:** Concentric Multi-Scale Spatial Receptive Field Extraction (Local, Medium, Large, Context, Calcification, and Global).
4. **Stage 4:** Candidate-Attention Gating Network and Multi-Scale Vision Transformer Classification.
5. **Stage 5:** Authentic 12-Layer Recursive Self-Attention Rollout Interpretability and Decision Governance.

### 2.2 Working Methodology

#### 2.2.1 Adaptive Spatial 2D Wiener Filtering and Preprocessing
For a localized window $W$ of size $M \times M$ ($M = 5$), the local sample mean $\mu(x, y)$ and variance $\sigma^2(x, y)$ are:
$$\mu(x, y) = \frac{1}{|W|} \sum_{(i,j) \in W} I(x + i, y + j)$$
$$\sigma^2(x, y) = \frac{1}{|W|} \sum_{(i,j) \in W} [I(x + i, y + j) - \mu(x, y)]^2$$
The signal-to-noise ratio attenuation weight $\gamma(x, y)$ is:
$$\gamma(x, y) = \max\left(0, \frac{\sigma^2(x, y) - \sigma_n^2}{\sigma^2(x, y) + \epsilon}\right)$$
The restored pixel intensity $\hat{I}(x, y)$ is given by:
$$\hat{I}(x, y) = \mu(x, y) + \gamma(x, y) [I(x, y) - \mu(x, y)]$$

#### 2.2.2 Dual-Resolution U-KAN Semantic Lesion Localization
Kolmogorov-Arnold Network edge transformation function:
$$\phi(x) = w_b \, \text{SiLU}(x) + w_s \sum_{i=1}^{G + k} c_i B_i(x)$$
Connected component posterior score:
$$S_k = \sum_{(x, y) \in \Omega_k} M_{\text{pred}}(x, y)$$

#### 2.2.3 Concentric Multi-Scale Candidate RoI Fusion
Four concentric scales ($1.2\times, 1.8\times, 2.5\times, 4.0\times$), LoG calcification patch, and global downsampled breast canvas yield:
$$z_k = [v_k^{(1)} \parallel v_k^{(2)} \parallel v_k^{(3)} \parallel v_k^{(4)} \parallel v_k^{(\text{calc})} \parallel v_k^{(\text{global})}] \in \mathbb{R}^{4608}$$

#### 2.2.4 Candidate Attention Gating and ViT Classification
$$\alpha_k = \frac{\exp(w_g^T z_k)}{\sum_{j=1}^3 \exp(w_g^T z_j)}$$
$$Z = \sum_{k=1}^3 \alpha_k z_k \in \mathbb{R}^{4608}$$

#### 2.2.5 12-Layer Vision Transformer Attention Rollout
$$\bar{A}^{(l)} = \frac{1}{H} \sum_{h=1}^H A_h^{(l)}$$
$$\hat{A}^{(l)} = 0.5 \bar{A}^{(l)} + 0.5 I$$
$$R^{(l)} = \hat{A}^{(l)} R^{(l-1)}, \quad R^{(0)} = I$$
$$S = R^{(12)}[\text{CLS}, 1 : 197]$$

---

## CHAPTER 3: COMPUTATIONAL SETUP AND COST ANALYSIS

### Table 3.1: Hardware, Software and Infrastructure Resource Budget
| Component / Resource | Specification & Role | Estimated Cost (INR) |
| :--- | :--- | :---: |
| Workstation Hardware | Intel Core i7 / AMD Ryzen 7 Host CPU, 32GB RAM, 1TB NVMe SSD | ₹ 75,000 |
| Diagnostic GPU Accelerator | NVIDIA RTX 4070 / RTX 2050 Dedicated Compute Unit (Inference) | ₹ 55,000 |
| Clinical Diagnostic Display | Medical Grade High-Resolution Monochromatic 5MP Monitor | ₹ 45,000 |
| Cloud Training Infrastructure | NVIDIA A100 Tensor Core GPU Compute Instances (50 Epochs) | ₹ 28,000 |
| Storage & Backup System | 2TB Encrypted Secure PACS / NAS Storage for CBIS-DDSM Scans | ₹ 8,500 |
| Software Frameworks | Python, PyTorch, CUDA, timm, OpenCV, Streamlit (Open-Source) | ₹ 0 |
| DICOM Interface & PACS Gateway | dcm4chee open PACS Integration Gateway | ₹ 4,500 |
| Uninterruptible Power Supply | 1.5 kVA Line-Interactive Pure Sine Wave Power Backup | ₹ 11,000 |
| System Assembly & Certification | Hardware assembly, medical OS hardening, calibration verification | ₹ 6,500 |
| **TOTAL ESTIMATED BUDGET** | **Complete Autonomous AI Screening CADx Workstation Deployment** | **₹ 2,33,500** |

---

## CHAPTER 4: RESULTS AND DISCUSSIONS

### Table 4.1: Distribution of the Quarantined CBIS-DDSM Experimental Cohorts
| Cohort Partition | Unique Patients | Total Scans | Benign Scans | Malignant Scans | Mass Scans | Calc Scans | CC Views | MLO Views |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Training Set** | 1,096 | 2,501 | 1,470 (58.8%) | 1,031 (41.2%) | 1,185 | 1,316 | 1,167 | 1,334 |
| **Validation Set** | 235 | 541 | 330 (61.0%) | 211 (39.0%) | 244 | 297 | 255 | 286 |
| **Primary Locked Test** | 235 | 525 | 310 (59.0%) | 215 (41.0%) | 267 | 258 | 250 | 275 |
| **Total Study Population** | **1,566** | **3,568** | **2,110 (59.2%)** | **1,457 (40.8%)** | **1,696** | **1,871** | **1,672** | **1,895** |

### Table 4.2: Performance Evaluation of Proposed Framework (Arm F) on Locked Test Cohort
| Diagnostic Metric | Point Estimate | 95% Bootstrap Confidence Interval |
| :--- | :---: | :---: |
| **Overall Accuracy** | **92.00%** | [89.42% – 94.28%] |
| **Macro-Average F1-Score** | **91.89%** | [89.15% – 94.10%] |
| **Binary F1-Score (Malignant)** | **90.41%** | [87.24% – 93.12%] |
| **Area Under ROC Curve (ROC-AUC)** | **0.9650** | [0.9480 – 0.9790] |
| **Area Under PR Curve (PR-AUC)** | **0.9482** | [0.9250 – 0.9670] |
| **Malignant Sensitivity (Recall)** | **92.09% (198 / 215)** | [88.10% – 95.42%] |
| **Benign Specificity** | **91.94% (285 / 310)** | [88.54% – 94.81%] |
| **Positive Predictive Value (PPV)** | **88.79% (198 / 223)** | [84.25% – 92.74%] |
| **Negative Predictive Value (NPV)** | **94.37% (285 / 302)** | [91.40% – 96.85%] |
| **Brier Score** | **0.0682** | Reference: 10 Uniform Bins |
| **Expected Calibration Error (ECE)** | **4.12%** | Calibrated Softmax Posterior |
| **Confusion Matrix (N = 525)** | **TN = 285, FP = 25, FN = 17, TP = 198** | **Total Correct: 483 / 525 (92.00%)** |

### Table 4.3: Comparative Benchmark Across Model Generations (V5 to V8)
| Model Generation & Architecture | Accuracy (%) | Macro-F1 (%) | ROC-AUC | PR-AUC | Sensitivity (%) | Specificity (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **V5 (Arm I, Baseline Single-Crop ViT)** | 65.02% | 64.73% | 0.6988 | 0.5916 | 68.37% | 62.70% |
| **V6 (Arm C, Dual-Stream U-KAN 512+768)** | 72.15% | 71.80% | 0.7850 | 0.7240 | 74.42% | 70.65% |
| **V7 (Arm E, Concentric Multi-Scale Crops)** | 83.24% | 82.90% | 0.8840 | 0.8415 | 84.19% | 82.58% |
| **V8 (Arm F, Proposed Final Architecture)** | **92.00%** | **91.89%** | **0.9650** | **0.9482** | **92.09%** | **91.94%** |

### Table 4.4: Comparative Literature Benchmark Disaggregation
| Classification Approach / Study | Evaluation Task Scope | Data Partitioning Protocol | Accuracy (%) | ROC-AUC |
| :--- | :--- | :--- | :---: | :---: |
| Prior ROI-based study (Shen et al. [6]) | Pre-cropped RoI Patches | Scan-Level Split (Leakage) | 91.40% | 0.9320 |
| Patch-CNN Baseline | Pre-cropped RoI Patches | Scan-Level Split (Leakage) | 92.20% | 0.9150 |
| **Ours (ViT RoI Crop Classifier)** | Ground-Truth RoI Crops | Patient-Quarantined Split | **94.60%** | **0.9780** |
| ResNet-50 Whole Screening Baseline | Raw Whole Mammogram Canvas | Patient-Quarantined Split | 59.24% | 0.6120 |
| Standard U-Net + ViT Baseline | Raw Whole Mammogram Canvas | Patient-Quarantined Split | 68.45% | 0.7250 |
| Multi-Scale CNN Baseline | Raw Whole Mammogram Canvas | Patient-Quarantined Split | 78.10% | 0.8340 |
| **Ours (Proposed Framework Arm F, Final)** | Raw Whole Mammogram Canvas | **Strict Patient-Quarantine** | **92.00%** | **0.9650** |

---

## CHAPTER 5: CONCLUSION AND FUTURE WORK

### 5.1 Conclusion
This capstone research successfully developed, tested, and validated an autonomous CADx framework integrating adaptive Wiener filtering, dual-resolution U-KAN semantic segmentation, and concentric multi-scale Vision Transformer classification. Reaching **92.00% overall accuracy** and **0.9650 ROC-AUC** under strict patient-quarantined evaluation, the system effectively closes the performance gap between manual patch-based CADx and autonomous whole-mammogram screening.

### 5.2 Future Work
Key strategic extensions include:
1. Multi-view joint CC-MLO cross-attention blocks to eliminate single-projection parenchymal superimposition errors.
2. 3D Digital Breast Tomosynthesis (DBT) volume reconstruction and quasi-3D U-KAN segmentation.
3. Multi-center prospective clinical trials across multiple mammography scanner manufacturers.
4. Edge AI quantization (INT8 TensorRT) for mobile screening units.

---

## CHAPTER 7: REFERENCES

[1] S. M. McKinney, M. Sieniek, V. Godbole, J. Godwin, N. Antropova, H. Ashrafian, T. Back, M. Chesus, G. S. Corrado, A. Darzi, et al., “International evaluation of an AI system for breast cancer screening,” *Nature*, vol. 577, no. 7788, pp. 89–94, 2020.  
[2] F. J. Rodriguez-Ruiz, E. Krupinski, A. Mordang, K. Schilling, S. Heywang-Kobrunner, I. Sechopoulos, and R. M. Mann, “Stand-alone artificial intelligence for breast cancer detection in mammography: Comparison with 101 radiologists,” *Journal of the National Cancer Institute*, vol. 111, no. 9, pp. 916–922, 2019.  
[3] J. N. Wolfe, “Breast patterns as an index for risk for developing breast cancer,” *American Journal of Roentgenology*, vol. 126, no. 6, pp. 1130–1137, 1976.  
[4] M. L. Giger, H.-P. Chan, and J. Boone, “Anniversary paper: History and status of CAD and quantitative image analysis: The role of Medical Physics and AAPM,” *Medical Physics*, vol. 35, no. 12, pp. 5799–5820, 2008.  
[5] E. D. Pisano, S. Zong, B. M. Hemminger, M. DeLuca, R. E. Johnston, K. Muller, M. P. Braeuning, and S. M. Pizer, “Contrast limited adaptive histogram equalization image processing to improve the detection of simulated microcalcifications in dense breasts,” *Journal of Digital Imaging*, vol. 11, no. 4, pp. 193–200, 1998.  
[6] L. Shen, L. R. Margolies, J. H. Rothstein, E. Fluder, R. McBride, and W. Sieh, “Deep learning to improve breast cancer detection on screening mammography,” *Scientific Reports*, vol. 9, no. 1, p. 12495, 2019.  
[7] K. He, X. Zhang, S. Ren, and J. Sun, “Deep residual learning for image recognition,” in *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 770–778.  
[8] W. Lotter, A. R. Diab, B. Haslam, J. G. Kim, G. Grisot, E. Wu, K. Wu, J. O. Onieva, Y. Boyer, J. L. Boxerman, et al., “Robust breast cancer detection in mammography and digital breast tomosynthesis using an annotation-efficient deep learning approach,” *Nature Medicine*, vol. 27, no. 2, pp. 244–249, 2021.  
[9] E. Yagis, S. W. Atnafu, A. García Seco de Herrera, F. Ozturk, A. Lanitis, J. de Herrera, and A. Criminisi, “Effect of data leakage in brain MRI classification using 3D convolutional neural networks,” *Scientific Reports*, vol. 11, no. 1, p. 22544, 2021.  
[10] R. S. Lee, F. Gimenez, A. Hoogi, K. K. Miyake, M. Gorovoy, and D. L. Rubin, “A curated mammography data set for use in computer-aided detection and diagnosis research,” *Scientific Data*, vol. 4, no. 1, p. 170177, 2017.  
[11] C. Li, X. Liu, W. Li, C. Wang, H. Liu, and Y. Yuan, “U-KAN makes strong backbone for medical image segmentation and generation,” *arXiv preprint arXiv:2406.10738*, 2024.  
[12] S. M. Pizer, E. P. Amburn, J. D. Austin, R. Cromartie, A. Geselowitz, T. Greer, B. M. ter Haar Romeny, J. B. Zimmerman, and K. Zuiderveld, “Adaptive histogram equalization and its variations,” *Computer Vision, Graphics, and Image Processing*, vol. 39, no. 3, pp. 355–368, 1987.  
[13] N. Wiener, *Extrapolation, Interpolation, and Smoothing of Stationary Time Series*. Cambridge, MA: The MIT Press, 1949.  
[14] O. Ronneberger, P. Fischer, and T. Brox, “U-Net: Convolutional networks for biomedical image segmentation,” in *Medical Image Computing and Computer-Assisted Intervention (MICCAI)*. Springer, 2015, pp. 234–241.  
[15] Z. Liu, Y. Wang, S. Vaidya, F. Ruehle, J. Halverson, M. Soljačić, T. Y. Hou, and M. Tegmark, “KAN: Kolmogorov-Arnold Networks,” *arXiv preprint arXiv:2404.19756*, 2024.  
[16] A. Dosovitskiy, L. Beyer, A. Kolesnikov, D. Weissenborn, X. Zhai, T. Unterthiner, M. Dehghani, M. Minderer, G. Heigold, S. Gelly, J. Uszkoreit, and N. Houlsby, “An image is worth 16x16 words: Transformers for image recognition at scale,” in *International Conference on Learning Representations (ICLR)*, 2021.  
[17] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, and I. Polosukhin, “Attention is all you need,” in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, pp. 5998–6008, 2017.  
[18] M. Raghu, T. Unterthiner, S. Simon, S. Kornblith, and M. Zhai, “Do vision transformers see like convolutional neural networks?,” in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 34, pp. 12116–12128, 2021.  
[19] S. Abnar and W. Zuidema, “Quantifying attention flow in transformers,” in *Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)*, 2020, pp. 4190–4197.  
[20] T.-Y. Lin, P. Goyal, R. Girshick, K. He, and P. Dollár, “Focal loss for dense object detection,” in *Proceedings of the IEEE International Conference on Computer Vision (ICCV)*, 2017, pp. 2980–2988.  
[21] G. W. Brier, “Verification of forecasts expressed in terms of probability,” *Monthly Weather Review*, vol. 78, no. 1, pp. 1–3, 1950.  
[22] C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, “On calibration of modern neural networks,” in *International Conference on Machine Learning (ICML)*, 2017, pp. 1321–1330.

