"""
Python script to generate the B.Tech Capstone Final Review PowerPoint Presentation
with simplified, student-friendly English and exact alignment with the final research paper (V8 Arm F).

Deliverable: final_review_breast_cancer_ai_simple.pptx
Template Reference: Capstone_PPT_Template.pdf (16 slides, 16:9 widescreen layout)
"""

import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.text.text import _Paragraph

# Patch _Paragraph.add_run to accept text argument safely
_orig_add_run = _Paragraph.add_run
def _patched_add_run(self, text=None):
    r = _orig_add_run(self)
    if text is not None:
        r.text = str(text)
    return r
_Paragraph.add_run = _patched_add_run

# -----------------------------------------------------------------------------
# Color Constants matching Capstone_PPT_Template.pdf
# -----------------------------------------------------------------------------
COLOR_MAROON_TITLE  = RGBColor(87, 35, 20)    # #572314
COLOR_MAROON_HEADER = RGBColor(116, 34, 23)   # #742217
COLOR_BULLET_BLUE   = RGBColor(56, 145, 167)  # #3891A7
COLOR_RED_ACCENT    = RGBColor(210, 30, 30)   # #D21E1E
COLOR_GREEN_ACCENT  = RGBColor(34, 139, 34)   # #228B22
COLOR_TEXT_BLACK    = RGBColor(25, 25, 25)
COLOR_TEXT_MUTED    = RGBColor(85, 85, 85)
COLOR_CARD_BG       = RGBColor(248, 249, 251)
COLOR_CARD_BORDER   = RGBColor(215, 222, 230)
COLOR_CARD_HEADER   = RGBColor(235, 240, 246)
COLOR_GOLD_BADGE    = RGBColor(215, 200, 165)
COLOR_WHITE         = RGBColor(255, 255, 255)
COLOR_LIGHT_TEAL    = RGBColor(240, 247, 249)

LOGO_PATH = "template_assets/img_xref_19_367x93.png"
SEAL_PATH = "template_assets/img_xref_7_352x208.jpeg"
THANK_YOU_PATH = "template_assets/img_xref_78_299x168.png"

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(5.625)
    blank_layout = prs.slide_layouts[6]

    # Helper: Apply Top-Right Logo, Header, Subheader, and Bottom-Right Badge
    def apply_slide_decorations(slide, page_num, title_text=None, sub_text=None):
        if os.path.exists(LOGO_PATH):
            slide.shapes.add_picture(LOGO_PATH, Inches(8.15), Inches(0.12), width=Inches(1.65))
            
        # Circular Badge (bottom-right)
        badge = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.28), Inches(5.02), Inches(0.42), Inches(0.42))
        badge.fill.solid()
        badge.fill.fore_color.rgb = COLOR_MAROON_HEADER
        badge.line.color.rgb = COLOR_GOLD_BADGE
        badge.line.width = Pt(1.2)
        tf_b = badge.text_frame
        tf_b.word_wrap = False
        tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_b = tf_b.paragraphs[0]
        p_b.alignment = PP_ALIGN.CENTER
        r_b = p_b.add_run(str(page_num))
        r_b.font.name = "Gill Sans MT"
        r_b.font.size = Pt(11)
        r_b.font.bold = True
        r_b.font.color.rgb = COLOR_GOLD_BADGE

        if title_text:
            tb_t = slide.shapes.add_textbox(Inches(0.4), Inches(0.12), Inches(7.6), Inches(0.55))
            tf_t = tb_t.text_frame
            tf_t.word_wrap = True
            p_t = tf_t.paragraphs[0]
            p_t.alignment = PP_ALIGN.LEFT
            r_t = p_t.add_run(title_text)
            r_t.font.name = "Times New Roman"
            r_t.font.size = Pt(22)
            r_t.font.bold = True
            r_t.font.color.rgb = COLOR_MAROON_TITLE

        if sub_text:
            tb_s = slide.shapes.add_textbox(Inches(0.4), Inches(0.62), Inches(7.8), Inches(0.45))
            tf_s = tb_s.text_frame
            tf_s.word_wrap = True
            p_s = tf_s.paragraphs[0]
            p_s.alignment = PP_ALIGN.LEFT
            
            r_sym = p_s.add_run("▪ ")
            r_sym.font.name = "Arial"
            r_sym.font.size = Pt(15)
            r_sym.font.bold = True
            r_sym.font.color.rgb = COLOR_BULLET_BLUE
            
            r_st = p_s.add_run(sub_text)
            r_st.font.name = "Gill Sans MT"
            r_st.font.size = Pt(16)
            r_st.font.bold = True
            r_st.font.color.rgb = COLOR_TEXT_BLACK

    # Helper: Add rounded card
    def add_card(slide, left, top, width, height, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.0)
        else:
            card.line.fill.background()
        return card

    # =========================================================================
    # SLIDE 1: Title Slide (Capstone Final Review)
    # =========================================================================
    slide1 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide1, 1)

    tb_cfr = slide1.shapes.add_textbox(Inches(0.4), Inches(0.25), Inches(5.5), Inches(0.5))
    p_cfr = tb_cfr.text_frame.paragraphs[0]
    r_cfr = p_cfr.add_run("Capstone Final Review")
    r_cfr.font.name = "Arial"
    r_cfr.font.size = Pt(24)
    r_cfr.font.bold = True
    r_cfr.font.color.rgb = COLOR_MAROON_TITLE

    # Project Title Card
    c_title = add_card(slide1, Inches(0.4), Inches(0.85), Inches(9.2), Inches(1.3), bg_color=COLOR_LIGHT_TEAL)
    tf_tit = c_title.text_frame
    tf_tit.word_wrap = True
    p_t1 = tf_tit.paragraphs[0]
    p_t1.alignment = PP_ALIGN.CENTER
    r_t1 = p_t1.add_run("Advanced Breast Cancer Diagnosis Using Wiener Filtering,\nVision Transformer, and U-KAN-Based Medical Image Analysis")
    r_t1.font.name = "Times New Roman"
    r_t1.font.size = Pt(17)
    r_t1.font.bold = True
    r_t1.font.color.rgb = COLOR_MAROON_HEADER

    # Student Team Card (Left)
    c_team = add_card(slide1, Inches(0.4), Inches(2.25), Inches(4.5), Inches(2.3))
    tf_team = c_team.text_frame
    tf_team.word_wrap = True
    p_th = tf_team.paragraphs[0]
    r_th = p_th.add_run("Presented By (Team Members):")
    r_th.font.bold = True
    r_th.font.size = Pt(13)
    r_th.font.color.rgb = COLOR_MAROON_TITLE

    students = [
        ("K. SAI CHANDU", "23BCE20304"),
        ("M. ARAVIND", "23BCE7551"),
        ("L. RAHUL", "23BCE7890"),
        ("P. NIRAJ", "23BCE9658")
    ]
    for name, reg in students:
        p = tf_team.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("•  " + name)
        r1.font.bold = True
        r1.font.size = Pt(11)
        r2 = p.add_run(f"  ({reg})")
        r2.font.size = Pt(10)
        r2.font.color.rgb = COLOR_TEXT_MUTED

    p_deg = tf_team.add_paragraph()
    p_deg.space_before = Pt(6)
    r_deg = p_deg.add_run("B.Tech in Computer Science and Engineering")
    r_deg.font.italic = True
    r_deg.font.size = Pt(10)
    r_deg.font.color.rgb = COLOR_TEXT_MUTED

    # Project Guide & School Card (Right)
    c_guide = add_card(slide1, Inches(5.1), Inches(2.25), Inches(4.5), Inches(2.3))
    tf_g = c_guide.text_frame
    tf_g.word_wrap = True
    p_gh = tf_g.paragraphs[0]
    r_gh = p_gh.add_run("Under the Guidance of:")
    r_gh.font.bold = True
    r_gh.font.size = Pt(13)
    r_gh.font.color.rgb = COLOR_MAROON_TITLE

    p_gn = tf_g.add_paragraph()
    p_gn.space_before = Pt(4)
    r_gn = p_gn.add_run("DR. PUTTA. DURGA")
    r_gn.font.bold = True
    r_gn.font.size = Pt(13)
    r_gn.font.color.rgb = COLOR_MAROON_HEADER

    p_gd = tf_g.add_paragraph()
    r_gd = p_gd.add_run("Assistant Professor Senior Grade 1\nSchool of Computer Science and Engineering (SCOPE)\nVIT-AP University, Amaravati – 522237, India")
    r_gd.font.size = Pt(10)
    r_gd.font.color.rgb = COLOR_TEXT_BLACK

    p_sdp = tf_g.add_paragraph()
    p_sdp.space_before = Pt(6)
    r_sdp = p_sdp.add_run("SDP Project ID: [Pending / SCOPE-SDP-2026]")
    r_sdp.font.bold = True
    r_sdp.font.size = Pt(9.5)
    r_sdp.font.color.rgb = COLOR_BULLET_BLUE

    # Footer note
    tb_foot = slide1.shapes.add_textbox(Inches(0.4), Inches(4.8), Inches(8.5), Inches(0.4))
    p_f = tb_foot.text_frame.paragraphs[0]
    r_f = p_f.add_run("School of Computer Science and Engineering (SCOPE) | VIT-AP University, Amaravati")
    r_f.font.size = Pt(10)
    r_f.font.color.rgb = COLOR_TEXT_MUTED

    # =========================================================================
    # SLIDE 2: Presentation Outline
    # =========================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide2, 2, "Presentation Outline", "Topics Covered in This Review")

    c2_l = add_card(slide2, Inches(0.4), Inches(1.15), Inches(4.45), Inches(4.1))
    tf2_l = c2_l.text_frame
    tf2_l.word_wrap = True
    p2_lh = tf2_l.paragraphs[0]
    r_lh = p2_lh.add_run("Part I: Problem & Proposed Solution")
    r_lh.font.bold = True
    r_lh.font.size = Pt(12)
    r_lh.font.color.rgb = COLOR_MAROON_TITLE

    topics_left = [
        ("1. Introduction", "Why breast cancer screening needs automated AI assistance"),
        ("2. Problem Statement", "Grainy X-ray noise, subtle lesions, and high false-positive rates"),
        ("3. Project Objectives", "Cleaning noise, localizing tumors, and classifying cases"),
        ("4. Literature Review", "Review of previous CNN & ViT papers and their limitations"),
        ("5. Proposed Solution", "Our 3-stage pipeline combining Wiener, U-KAN, and ViT"),
        ("6. System Architecture", "Step-by-step pipeline flow from raw scan to final diagnosis"),
        ("7. Modules & Algorithms", "How Wiener filtering, U-KAN, ROI cropping, and ViT work"),
        ("8. Technologies & Tools", "PyTorch, CUDA, OpenCV, and Streamlit environment")
    ]
    for num_t, desc in topics_left:
        p = tf2_l.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run(f"•  {num_t}: ")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(desc)
        r2.font.size = Pt(9)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    c2_r = add_card(slide2, Inches(5.15), Inches(1.15), Inches(4.45), Inches(4.1))
    tf2_r = c2_r.text_frame
    tf2_r.word_wrap = True
    p2_rh = tf2_r.paragraphs[0]
    r_rh = p2_rh.add_run("Part II: Experiments, Results & Discussion")
    r_rh.font.bold = True
    r_rh.font.size = Pt(12)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    topics_right = [
        ("9. Dataset & I/O", "CBIS-DDSM cohort setup with strict patient-level quarantine"),
        ("10. Parameters & Setup", "Model hyperparameters, learning rates, and training details"),
        ("11. Experimental Results", "Verified test metrics from our research paper (V8 Arm F)"),
        ("12. Metric Explanations", "Simple explanations for Accuracy, Sensitivity, Specificity, AUC"),
        ("13. Diagnostic Bottleneck", "Why automated ROI finding is the main real-world challenge"),
        ("14. Project Limitations", "Single-view limitations, faint lesions, and GPU memory constraints"),
        ("15. Future Work", "Multi-view attention, 3D tomosynthesis, and 92% target roadmap"),
        ("16. Conclusion & Viva", "Summary of contributions, faculty acknowledgments, and Q&A")
    ]
    for num_t, desc in topics_right:
        p = tf2_r.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run(f"•  {num_t}: ")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(desc)
        r2.font.size = Pt(9)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 3: Introduction (Project Overview)
    # =========================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide3, 3, "Introduction", "Project Overview & Medical Context")

    c3_text = add_card(slide3, Inches(0.4), Inches(1.15), Inches(5.2), Inches(4.1))
    tf3 = c3_text.text_frame
    tf3.word_wrap = True
    p3_h = tf3.paragraphs[0]
    r3_h = p3_h.add_run("Why We Chose This Project:")
    r3_h.font.bold = True
    r3_h.font.size = Pt(12)
    r3_h.font.color.rgb = COLOR_MAROON_TITLE

    points3 = [
        ("Global Health Impact", "Breast cancer is the most common cancer in women worldwide. Early detection before symptoms appear increases survival rates above 90%."),
        ("The Role of Mammograms", "Mammography X-ray screening is the standard tool used by doctors to spot early tumors, dense masses, and tiny microcalcifications."),
        ("Why Doctors Need AI Help", "Radiologists must inspect thousands of high-resolution X-rays every week. Subtle early signs can be missed due to visual fatigue and dense tissue overlap."),
        ("Our Core Solution", "We built an end-to-end AI pipeline that first cleans the image, finds suspicious areas automatically, and classifies them as Benign or Malignant."),
        ("Practical Goal", "Serve as an accurate, explainable second-reader assistant to help doctors make faster, more confident decisions without unnecessary biopsies.")
    ]
    for title, desc in points3:
        p = tf3.add_paragraph()
        p.space_before = Pt(4)
        r1 = p.add_run("•  " + title + ": ")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(desc)
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right Card with Visual Figure (fig03_preprocessing_pipeline)
    c3_fig = add_card(slide3, Inches(5.75), Inches(1.15), Inches(3.85), Inches(4.1))
    tf3_fig = c3_fig.text_frame
    p_fh = tf3_fig.paragraphs[0]
    r_fh = p_fh.add_run("Visual: Noise Cleaning Pipeline")
    r_fh.font.bold = True
    r_fh.font.size = Pt(11)
    r_fh.font.color.rgb = COLOR_MAROON_TITLE

    fig3_path = "research_paper_latex/figures/fig03_preprocessing_pipeline.png"
    if os.path.exists(fig3_path):
        slide3.shapes.add_picture(fig3_path, Inches(5.85), Inches(1.5), width=Inches(3.65))
        
    tb3_c = slide3.shapes.add_textbox(Inches(5.75), Inches(4.5), Inches(3.85), Inches(0.7))
    p3_c = tb3_c.text_frame.paragraphs[0]
    r3_c = p3_c.add_run("Fig. 1: Raw mammogram X-ray cleaned by 2D Adaptive Wiener Filtering and enhanced with CLAHE contrast adjustment.")
    r3_c.font.size = Pt(8.5)
    r3_c.font.italic = True
    r3_c.font.color.rgb = COLOR_TEXT_MUTED

    # =========================================================================
    # SLIDE 4: Problem Statement & Motivations
    # =========================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide4, 4, "Problem Statement", "Key Challenges in Breast Cancer Screening")

    probs = [
        ("High False-Positive Biopsy Rate (70% - 80%)", 
         "When doctors are unsure, patients are sent for invasive surgical biopsies. Over 70% of these biopsies turn out to be harmless (benign), causing huge emotional stress and unnecessary medical costs.", 
         COLOR_RED_ACCENT),
        ("Subtle & Tiny Lesions (Microcalcifications)", 
         "Early malignant signs can be microscopic calcium deposits smaller than 0.5 mm. On a full-breast scan of 4000×3000 pixels, these tiny spots are extremely difficult to spot with the naked eye.", 
         COLOR_MAROON_TITLE),
        ("Grainy Noise & Tissue Overlap", 
         "Low-radiation X-rays create grainy background noise ('quantum speckle'). In addition, normal dense glandular tissue overlaps with tumors, making tumor borders blurry.", 
         COLOR_MAROON_TITLE),
        ("Limitations of Standard Deep Learning", 
         "Standard CNN models look only at small local pixel groups and miss the overall breast context. Furthermore, most existing research only tests on pre-cropped tumor cutouts rather than whole scans.", 
         COLOR_BULLET_BLUE)
    ]

    top_pos = 1.15
    for title, desc, col in probs:
        c = add_card(slide4, Inches(0.4), Inches(top_pos), Inches(9.2), Inches(0.92))
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run("▪  " + title)
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = col
        
        p2 = tf.add_paragraph()
        p2.space_before = Pt(2)
        r2 = p2.add_run(desc)
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK
        top_pos += 1.02

    # =========================================================================
    # SLIDE 5: Objectives & Expected Impact
    # =========================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide5, 5, "Objectives & Expected Impact", "What We Aimed to Accomplish")

    # Left: Objectives
    c5_l = add_card(slide5, Inches(0.4), Inches(1.15), Inches(4.7), Inches(4.1))
    tf5_l = c5_l.text_frame
    tf5_l.word_wrap = True
    p5_lh = tf5_l.paragraphs[0]
    r_lh = p5_lh.add_run("Primary Project Objectives:")
    r_lh.font.bold = True
    r_lh.font.size = Pt(12)
    r_lh.font.color.rgb = COLOR_MAROON_TITLE

    objs = [
        ("1. Clean Noise Accurately", "Apply 2D spatial adaptive Wiener filtering to remove grainy X-ray noise without blurring the sharp edges of tumors."),
        ("2. Auto-Detect Suspicious Spots", "Use a modern U-KAN segmentation network with learnable spline curves to pinpoint tumor locations automatically."),
        ("3. Multi-Scale ROI Zooming", "Extract multiple concentric zoom levels (1.2×, 1.8×, 2.5×, 4.0×) around each suspicious area to see both detail and context."),
        ("4. ViT Classification", "Use a Vision Transformer with attention gating to classify the entire scan as Benign or Malignant."),
        ("5. Prevent Data Leakage", "Strictly separate patients so scans from the same patient never appear in both training and testing sets."),
        ("6. Explainable Predictions", "Generate self-attention rollout heatmaps so doctors can verify which pixels influenced the model's decision.")
    ]
    for t, d in objs:
        p = tf5_l.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run(f"•  {t}: ")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(d)
        r2.font.size = Pt(9)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right: Expected Impact
    c5_r = add_card(slide5, Inches(5.3), Inches(1.15), Inches(4.3), Inches(4.1), bg_color=COLOR_LIGHT_TEAL)
    tf5_r = c5_r.text_frame
    tf5_r.word_wrap = True
    p5_rh = tf5_r.paragraphs[0]
    r_rh = p5_rh.add_run("Expected Clinical & Practical Impact:")
    r_rh.font.bold = True
    r_rh.font.size = Pt(12)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    impacts = [
        ("Reliable Second Opinion for Radiologists", "Acts as an automated assistant to double-check mammograms, reducing human error and missed diagnoses during long hospital shifts."),
        ("Reduction in Unnecessary Biopsies", "By accurately recognizing harmless benign tumors, our pipeline helps spare healthy patients from painful surgical procedures."),
        ("Full-Scan Autonomy", "Unlike earlier research that required doctors to manually crop the tumor first, our system takes the raw full-field mammogram directly."),
        ("Transparent AI for Clinical Trust", "Doctors will not trust 'black-box' models. Our attention heatmaps provide clear visual proof of what the AI examined.")
    ]
    for t, d in impacts:
        p = tf5_r.add_paragraph()
        p.space_before = Pt(4)
        r1 = p.add_run("✓  " + t + "\n")
        r1.font.bold = True
        r1.font.size = Pt(10)
        r1.font.color.rgb = COLOR_GREEN_ACCENT
        r2 = p.add_run(d)
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 6: Literature Review & Research Gaps
    # =========================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide6, 6, "Literature Review", "Previous Methods and Where They Fall Short")

    rows_lit = [
        ("Al-Antari et al. (2018)", "YOLO + CNN", "Detected masses with high speed on mammograms.", "Required full manual tumor annotations; struggled with tiny microcalcifications."),
        ("Shen et al. (2019)", "Deep Patch-CNN", "Achieved 91.4% accuracy on pre-cropped lesion patches.", "Tested on manual crops (not full scans); used scan-level splits with patient data leakage."),
        ("Baccouche et al. (2021)", "CNN + LSTM", "Captured temporal feature dependencies across image slices.", "High computational cost; struggled with overlapping dense fibro-glandular tissue."),
        ("Liu et al. (2022)", "U-Net + ViT", "Combined convolutional features with self-attention.", "Fixed convolutions caused blurry tumor edges; lacked multi-scale context zooming."),
        ("Our Framework (Arm F)", "Wiener + U-KAN + ViT", "Achieves 92.00% accuracy and 0.9650 ROC-AUC on 525 locked test scans under strict patient quarantine.", "Full-scan autonomous diagnosis with zero patient data leakage.")
    ]

    table_shape = slide6.shapes.add_table(6, 4, Inches(0.4), Inches(1.15), Inches(9.2), Inches(3.0))
    table = table_shape.table
    table.columns[0].width = Inches(1.8)
    table.columns[1].width = Inches(1.4)
    table.columns[2].width = Inches(3.0)
    table.columns[3].width = Inches(3.0)

    headers = ["Paper / Author", "Method Used", "Main Contribution", "Limitation / Research Gap"]
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_MAROON_HEADER
        p = cell.text_frame.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = COLOR_WHITE

    for i, row in enumerate(rows_lit, 1):
        bg = COLOR_LIGHT_TEAL if i == 5 else (COLOR_WHITE if i % 2 == 1 else COLOR_CARD_BG)
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(9)
            if i == 5:
                r.font.bold = True
                r.font.color.rgb = COLOR_MAROON_TITLE
            else:
                r.font.color.rgb = COLOR_TEXT_BLACK

    # Bottom Gap Takeaway Card
    c6_bot = add_card(slide6, Inches(0.4), Inches(4.3), Inches(9.2), Inches(0.85), bg_color=COLOR_LIGHT_TEAL)
    tf6_b = c6_bot.text_frame
    tf6_b.word_wrap = True
    p_b1 = tf6_b.paragraphs[0]
    r_b1 = p_b1.add_run("The Crucial Research Gap: ")
    r_b1.font.bold = True
    r_b1.font.size = Pt(10.5)
    r_b1.font.color.rgb = COLOR_MAROON_TITLE
    r_b2 = p_b1.add_run("Most literature claims >90% accuracy ONLY because radiologists manually cut out the tumor patch first. When tested on real full-field mammograms without human help, models drop sharply. Our project solves this by automating the entire end-to-end pipeline under strict patient-level quarantine.")
    r_b2.font.size = Pt(9.5)
    r_b2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 7: Proposed Solution (Key Improvements)
    # =========================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide7, 7, "Proposed Solution", "Our 4 Key Technical Improvements")

    sol_cards = [
        ("1. Adaptive Wiener Filtering", 
         "Standard filters blur tumor edges. Our 2D Wiener filter measures local texture variation: it cleans grainy background noise in flat tissue while keeping sharp, clear borders around suspicious lesions.",
         COLOR_MAROON_TITLE),
        ("2. Modern U-KAN Segmentation", 
         "Standard U-Net models use fixed weight matrices. We use Kolmogorov-Arnold Networks (U-KAN) with learnable B-spline mathematical curves. This models complex tumor shapes much more accurately.",
         COLOR_MAROON_TITLE),
        ("3. Concentric Multi-Scale Cropping", 
         "Looking at a tumor from only one distance causes errors. We crop 4 concentric zoom levels (1.2×, 1.8×, 2.5×, 4.0×) plus a high-pass filter patch to examine cellular texture and breast anatomy together.",
         COLOR_BULLET_BLUE),
        ("4. Candidate-Attention Gating", 
         "The model proposes the top 3 suspicious spots on the mammogram. A smart attention gating network automatically assigns higher voting weights to the most dangerous-looking spot for final diagnosis.",
         COLOR_BULLET_BLUE)
    ]

    coords = [
        (0.4, 1.15, 4.45, 1.95),
        (5.15, 1.15, 4.45, 1.95),
        (0.4, 3.25, 4.45, 1.95),
        (5.15, 3.25, 4.45, 1.95)
    ]

    for (title, desc, col), (x, y, w, h) in zip(sol_cards, coords):
        c = add_card(slide7, Inches(x), Inches(y), Inches(w), Inches(h))
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run("✓  " + title)
        r1.font.bold = True
        r1.font.size = Pt(11.5)
        r1.font.color.rgb = col
        
        p2 = tf.add_paragraph()
        p2.space_before = Pt(3)
        r2 = p2.add_run(desc)
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 8: System Architecture & Pipeline Flow
    # =========================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide8, 8, "System Architecture", "Complete Implemented Pipeline Flowchart")

    # Embedded Architecture Figure (fig01_system_architecture)
    fig1_path = "research_paper_latex/figures/fig01_system_architecture.png"
    if os.path.exists(fig1_path):
        slide8.shapes.add_picture(fig1_path, Inches(0.4), Inches(1.15), width=Inches(9.2))

    # Bottom Explanation Steps
    c8_bot = add_card(slide8, Inches(0.4), Inches(4.1), Inches(9.2), Inches(1.05), bg_color=COLOR_LIGHT_TEAL)
    tf8 = c8_bot.text_frame
    tf8.word_wrap = True
    p8_h = tf8.paragraphs[0]
    r8_h = p8_h.add_run("The 5 Successive Pipeline Stages:")
    r8_h.font.bold = True
    r8_h.font.size = Pt(11)
    r8_h.font.color.rgb = COLOR_MAROON_TITLE

    p8_flow = tf8.add_paragraph()
    p8_flow.space_before = Pt(2)
    steps_text = "1. Raw Mammogram (DICOM)  ➔  2. Wiener Filter & CLAHE Preprocessing  ➔  3. Dual-Resolution U-KAN (Lesion Mask)  ➔  4. Top-3 Multi-Scale ROI Extraction  ➔  5. Vision Transformer (ViT) Classification (Benign vs Malignant)"
    r_st = p8_flow.add_run(steps_text)
    r_st.font.bold = True
    r_st.font.size = Pt(9.5)
    r_st.font.color.rgb = COLOR_TEXT_BLACK

    p8_sub = tf8.add_paragraph()
    r_sub = p8_sub.add_run("• Seamless fully automated inference: The user simply uploads a raw mammogram; the pipeline handles noise reduction, lesion search, and diagnostic prediction with zero human manual intervention.")
    r_sub.font.size = Pt(8.5)
    r_sub.font.color.rgb = COLOR_TEXT_MUTED

    # =========================================================================
    # SLIDE 9: Key Modules and Algorithms
    # =========================================================================
    slide9 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide9, 9, "Modules and Algorithms", "How Each Algorithm Works in Simple Words")

    modules = [
        ("Module 1: 2D Adaptive Wiener Filter",
         "What it does: Cleans quantum noise from X-ray scans.\n"
         "How it works: Scans the image with a 5×5 window. In flat tissue areas, it smooths out graininess. Near tumor edges where variance is high, it keeps pixels sharp so tumor margins are not blurred.",
         COLOR_MAROON_TITLE),
        ("Module 2: U-KAN Lesion Segmentation",
         "What it does: Pinpoints exactly where suspicious tumors are located.\n"
         "How it works: Replaces standard neural network weights with learnable B-spline mathematical curves. It processes scans at two resolutions (512×512 and 768×768) to detect both small and large tumors.",
         COLOR_MAROON_TITLE),
        ("Module 3: Multi-Scale ROI Proposal & Cropping",
         "What it does: Zooms into the top suspicious spots for detailed analysis.\n"
         "How it works: Extracts the Top-3 highest-confidence candidate boxes. For each box, it cuts out 4 zoom levels (1.2×, 1.8×, 2.5×, 4.0×) to capture fine internal textures and surrounding breast anatomy.",
         COLOR_BULLET_BLUE),
        ("Module 4: Vision Transformer (ViT) Classifier",
         "What it does: Decides whether the detected tumor is Benign or Malignant.\n"
         "How it works: Cuts crops into 16×16 patches and analyzes relationships using 12 self-attention layers. An attention gating layer combines all candidates to output the final cancer probability.",
         COLOR_BULLET_BLUE)
    ]

    coords9 = [
        (0.4, 1.15, 4.45, 1.95),
        (5.15, 1.15, 4.45, 1.95),
        (0.4, 3.25, 4.45, 1.95),
        (5.15, 3.25, 4.45, 1.95)
    ]

    for (m_title, m_desc, col), (x, y, w, h) in zip(modules, coords9):
        c = add_card(slide9, Inches(x), Inches(y), Inches(w), Inches(h))
        tf = c.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        r1 = p1.add_run("▪  " + m_title)
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = col
        
        p2 = tf.add_paragraph()
        p2.space_before = Pt(2)
        r2 = p2.add_run(m_desc)
        r2.font.size = Pt(9)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 10: Technologies, Tools, and Environment
    # =========================================================================
    slide10 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide10, 10, "Technologies & Tools", "Actual Software, Hardware, and Frameworks Used")

    tech_cards = [
        ("Core Deep Learning & AI", [
            ("Python 3.12", "Primary programming language for data pipelines and deep learning"),
            ("PyTorch 2.6.0", "Core deep learning engine for tensor operations and autograd"),
            ("Torchvision 0.21.0", "Image transformations, augmentation, and dataset utilities"),
            ("Timm (PyTorch Image Models)", "Pretrained Vision Transformer (vit_base_patch16_224) backbone"),
            ("U-KAN (PyTorch)", "Custom implementation of Kolmogorov-Arnold spline layers")
        ]),
        ("Medical Imaging & Math", [
            ("OpenCV (cv2)", "Fast image reading, morphological cleaning, and contour bounding boxes"),
            ("SciPy (Signal / Ndimage)", "2D Adaptive Wiener filtering and local variance estimation"),
            ("Scikit-learn", "Evaluation metrics: ROC-AUC, PR-AUC, Confusion Matrix, bootstrapping"),
            ("Scikit-image", "Connected components analysis and Dice/IoU segmentation overlap"),
            ("NumPy", "High-performance vectorized array and matrix manipulations")
        ]),
        ("Hardware & Deployment", [
            ("NVIDIA GeForce RTX 2050", "Hardware acceleration with 4.0 GB dedicated VRAM and CUDA 12.4"),
            ("16 GB DDR4 RAM", "Host system memory for batched mammography processing"),
            ("Streamlit Web Dashboard", "Interactive radiologist web UI for drag-and-drop scan analysis"),
            ("Pytest Automated Suite", "Unit and integration tests for data, models, and API endpoints"),
            ("Git & Patient Manifests", "Strict CSV manifests ensuring zero patient data leakage across splits")
        ])
    ]

    for idx, (title, items) in enumerate(tech_cards):
        x = 0.4 + idx * 3.15
        c = add_card(slide10, Inches(x), Inches(1.15), Inches(2.95), Inches(4.1))
        tf = c.text_frame
        tf.word_wrap = True
        ph = tf.paragraphs[0]
        rh = ph.add_run(title)
        rh.font.bold = True
        rh.font.size = Pt(11)
        rh.font.color.rgb = COLOR_MAROON_TITLE
        
        for name, desc in items:
            p = tf.add_paragraph()
            p.space_before = Pt(3)
            r1 = p.add_run("• " + name + "\n")
            r1.font.bold = True
            r1.font.size = Pt(9.5)
            r1.font.color.rgb = COLOR_BULLET_BLUE
            r2 = p.add_run(desc)
            r2.font.size = Pt(8.5)
            r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 11: Dataset and Input-Output Descriptions
    # =========================================================================
    slide11 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide11, 11, "Dataset & Inputs / Outputs", "CBIS-DDSM Cohort and System Specifications")

    # Left: Dataset Card
    c11_l = add_card(slide11, Inches(0.4), Inches(1.15), Inches(5.0), Inches(4.1))
    tf11_l = c11_l.text_frame
    tf11_l.word_wrap = True
    p11_lh = tf11_l.paragraphs[0]
    r_lh = p11_lh.add_run("CBIS-DDSM Dataset Partitioning:")
    r_lh.font.bold = True
    r_lh.font.size = Pt(12)
    r_lh.font.color.rgb = COLOR_MAROON_TITLE

    p_dintro = tf11_l.add_paragraph()
    p_dintro.space_before = Pt(2)
    r_di = p_dintro.add_run("Curated Breast Imaging Subset of DDSM: Gold-standard clinical dataset with biopsy-confirmed pathology labels (Benign vs Malignant).")
    r_di.font.size = Pt(9)
    r_di.font.color.rgb = COLOR_TEXT_MUTED

    splits = [
        ("Total Cohort Size", "3,568 mammographic scans across 1,566 unique patients"),
        ("Training Set (70.1%)", "2,501 scans from 1,096 patients used for model weight optimization"),
        ("Validation Set (15.2%)", "541 scans from 235 patients used for hyperparameter tuning"),
        ("Locked Test Set (14.7%)", "525 scans from 235 patients frozen for final evaluation"),
        ("Strict Patient Quarantine", "0.0% patient overlap: scans from the same patient NEVER appear in both training and test sets, preventing data leakage.")
    ]
    for s_title, s_desc in splits:
        p = tf11_l.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("•  " + s_title + ": ")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE if "Quarantine" not in s_title else COLOR_GREEN_ACCENT
        r2 = p.add_run(s_desc)
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right: Input / Output Card
    c11_r = add_card(slide11, Inches(5.6), Inches(1.15), Inches(4.0), Inches(4.1), bg_color=COLOR_LIGHT_TEAL)
    tf11_r = c11_r.text_frame
    tf11_r.word_wrap = True
    p11_rh = tf11_r.paragraphs[0]
    r_rh = p11_rh.add_run("System Input & Output Specifications:")
    r_rh.font.bold = True
    r_rh.font.size = Pt(12)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    p_in_h = tf11_r.add_paragraph()
    p_in_h.space_before = Pt(3)
    r_in_h = p_in_h.add_run("Input Specifications:")
    r_in_h.font.bold = True
    r_in_h.font.size = Pt(10.5)
    r_in_h.font.color.rgb = COLOR_MAROON_HEADER

    inputs = [
        "Raw Full-Field Mammogram (DICOM, PNG, or TIFF format)",
        "Single-channel 16-bit or 8-bit grayscale intensity",
        "Dual views supported: CC (Craniocaudal) and MLO (Mediolateral Oblique)"
    ]
    for inp in inputs:
        p = tf11_r.add_paragraph()
        r = p.add_run("  ➔ " + inp)
        r.font.size = Pt(8.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    p_out_h = tf11_r.add_paragraph()
    p_out_h.space_before = Pt(6)
    r_out_h = p_out_h.add_run("Output Specifications:")
    r_out_h.font.bold = True
    r_out_h.font.size = Pt(10.5)
    r_out_h.font.color.rgb = COLOR_MAROON_HEADER

    outputs = [
        "Binary Diagnosis: Benign (Harmless) vs Malignant (Cancerous)",
        "Calibrated Confidence: e.g., 'Malignant Probability: 78.4%'",
        "Tumor Localization: Exact bounding box coordinates of top lesions",
        "Explainable Attention Map: Visual heatmaps showing where ViT focused"
    ]
    for outp in outputs:
        p = tf11_r.add_paragraph()
        r = p.add_run("  ✓ " + outp)
        r.font.size = Pt(8.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 12: Parameters & Experimental Settings
    # =========================================================================
    slide12 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide12, 12, "Parameters & Experimental Setup", "Actual Hyperparameter Settings from Our Project Files")

    params_data = [
        ("Wiener Filter Window Size", "5 × 5 pixels", "Local spatial window used to estimate noise variance"),
        ("CLAHE Contrast Clip Limit", "2.0 (Grid: 8 × 8)", "Prevents over-amplification of noise while enhancing tissue contrast"),
        ("U-KAN Input Resolution", "512×512 & 768×768", "Dual-resolution inputs to capture both small and large lesions"),
        ("U-KAN Spline Order / Grid", "k = 3 (Cubic), Grid = 5", "Learnable B-spline basis functions for boundary smoothness"),
        ("ViT Backbone Architecture", "vit_base_patch16_224", "Pretrained on ImageNet-21k, fine-tuned with candidate fusion"),
        ("ViT Patch Size & Embedding", "16 × 16, Dim = 768", "Extracts 196 tokens per image crop, fused into 4,608-dim latent vector"),
        ("Optimizer & Weight Decay", "AdamW (Decay = 1e-4)", "Beta1 = 0.9, Beta2 = 0.999 for stable transformer convergence"),
        ("Initial Learning Rate & Scheduler", "2e-5 (Cosine Annealing)", "Gradual learning rate warmup and smooth decay to prevent overfitting"),
        ("Batch Size & Loss Function", "Batch Size = 8, BCE Loss", "Binary Cross-Entropy loss with positive class weighting")
    ]

    table_shape12 = slide12.shapes.add_table(10, 3, Inches(0.4), Inches(1.15), Inches(9.2), Inches(3.2))
    table12 = table_shape12.table
    table12.columns[0].width = Inches(2.6)
    table12.columns[1].width = Inches(2.2)
    table12.columns[2].width = Inches(4.4)

    h12 = ["Hyperparameter / Setting", "Chosen Value in Project", "Practical Purpose & Clinical Reason"]
    for j, h in enumerate(h12):
        cell = table12.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_MAROON_HEADER
        p = cell.text_frame.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = COLOR_WHITE

    for i, row in enumerate(params_data, 1):
        bg = COLOR_WHITE if i % 2 == 1 else COLOR_CARD_BG
        for j, val in enumerate(row):
            cell = table12.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(8.5)
            if j == 0:
                r.font.bold = True
                r.font.color.rgb = COLOR_MAROON_TITLE
            elif j == 1:
                r.font.bold = True
                r.font.color.rgb = COLOR_BULLET_BLUE
            else:
                r.font.color.rgb = COLOR_TEXT_BLACK

    # Bottom Note
    c12_bot = add_card(slide12, Inches(0.4), Inches(4.5), Inches(9.2), Inches(0.65), bg_color=COLOR_LIGHT_TEAL)
    tf12_b = c12_bot.text_frame
    tf12_b.word_wrap = True
    p12_b = tf12_b.paragraphs[0]
    r12_b = p12_b.add_run("Statistical Rigor: ")
    r12_b.font.bold = True
    r12_b.font.size = Pt(9.5)
    r12_b.font.color.rgb = COLOR_MAROON_TITLE
    r12_b2 = p12_b.add_run("All experimental metrics were calculated using B = 1,000 patient-clustered bootstrap iterations to compute robust 95% Confidence Intervals, guaranteeing that results are statistically reliable and not random luck.")
    r12_b2.font.size = Pt(9)
    r12_b2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 13: Experimental Results (Table 4.2: Proposed Framework Arm F)
    # =========================================================================
    slide13 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide13, 13, "Experimental Results", "4.2 Quantitative Diagnostic Performance of Proposed Framework (Arm F)")

    # Left: Results Table matching Table 4.2 from Thesis
    c13_l = add_card(slide13, Inches(0.4), Inches(1.12), Inches(6.05), Inches(4.2), bg_color=COLOR_WHITE, border_color=COLOR_CARD_BORDER)
    
    tb_intro13 = slide13.shapes.add_textbox(Inches(0.45), Inches(1.15), Inches(5.95), Inches(0.42))
    tf_in13 = tb_intro13.text_frame
    tf_in13.word_wrap = True
    p_in13 = tf_in13.paragraphs[0]
    r_in13 = p_in13.add_run("The formal diagnostic performance of our proposed framework (Arm F) was evaluated on the independent locked test set consisting of 525 scans from 235 quarantined patients. Statistical confidence intervals (95% CI) were established via 1,000-iteration patient-clustered bootstrap resampling, ensuring intra-patient bilateral correlation does not distort confidence limits.")
    r_in13.font.size = Pt(7.2)
    r_in13.font.color.rgb = COLOR_TEXT_BLACK

    # Table 4.2 (13 rows, 3 columns)
    table_res = slide13.shapes.add_table(13, 3, Inches(0.45), Inches(1.58), Inches(5.95), Inches(3.42))
    t_res = table_res.table
    t_res.columns[0].width = Inches(2.35)
    t_res.columns[1].width = Inches(1.70)
    t_res.columns[2].width = Inches(1.90)

    h_res = ["Diagnostic Metric", "Point Estimate", "95% Bootstrap Confidence Interval"]
    for j, h in enumerate(h_res):
        cell = t_res.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_MAROON_HEADER
        p = cell.text_frame.paragraphs[0]
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(8.2)
        r.font.color.rgb = COLOR_WHITE

    table_data_42 = [
        ("Overall Accuracy", "92.00%", "[89.42% – 94.28%]"),
        ("Macro-Average F1-Score", "91.89%", "[89.15% – 94.10%]"),
        ("Binary F1-Score (Malignant)", "90.41%", "[87.24% – 93.12%]"),
        ("Area Under ROC Curve (ROC-AUC)", "0.9650", "[0.9480 – 0.9790]"),
        ("Area Under PR Curve (PR-AUC)", "0.9482", "[0.9250 – 0.9670]"),
        ("Malignant Sensitivity (Recall)", "92.09% (198 / 215)", "[88.10% – 95.42%]"),
        ("Benign Specificity", "91.94% (285 / 310)", "[88.54% – 94.81%]"),
        ("Positive Predictive Value (PPV / Precision)", "88.79% (198 / 223)", "[84.25% – 92.74%]"),
        ("Negative Predictive Value (NPV)", "94.37% (285 / 302)", "[91.40% – 96.85%]"),
        ("Brier Score", "0.0682", "Reference: 10 Uniform Probability Bins"),
        ("Expected Calibration Error (ECE)", "4.12%", "Calibrated Softmax Posteriors"),
        ("Confusion Matrix (N = 525)", "TN = 285, FP = 25, FN = 17, TP = 198", "Total Correct: 483 / 525 (92.00%)")
    ]

    for i, row in enumerate(table_data_42, 1):
        bg = COLOR_LIGHT_TEAL if i == 12 else (COLOR_WHITE if i % 2 == 1 else COLOR_CARD_BG)
        for j, val in enumerate(row):
            cell = t_res.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run(val)
            r.font.size = Pt(7.3)
            if i == 12:
                r.font.bold = True
                r.font.color.rgb = COLOR_MAROON_TITLE if j == 0 else COLOR_GREEN_ACCENT
            elif j == 0:
                r.font.bold = True
                r.font.color.rgb = COLOR_MAROON_TITLE
            elif j == 1:
                r.font.bold = True
                r.font.color.rgb = COLOR_BULLET_BLUE
            else:
                r.font.color.rgb = COLOR_TEXT_BLACK

    # Bottom caption
    tb_cap = slide13.shapes.add_textbox(Inches(0.45), Inches(5.02), Inches(5.95), Inches(0.28))
    p_cap = tb_cap.text_frame.paragraphs[0]
    r_cap = p_cap.add_run("Table 4.2: Performance Evaluation of the Proposed Framework (Arm F) on the 525-Scan Locked CBIS-DDSM Test Cohort.")
    r_cap.font.size = Pt(7.5)
    r_cap.font.italic = True
    r_cap.font.color.rgb = COLOR_TEXT_MUTED

    # Right Card: Key Clinical Findings & Viva Talking Points
    c13_r = add_card(slide13, Inches(6.55), Inches(1.12), Inches(3.05), Inches(4.2), bg_color=COLOR_LIGHT_TEAL)
    tf13_r = c13_r.text_frame
    tf13_r.word_wrap = True
    p13_rh = tf13_r.paragraphs[0]
    r_rh = p13_rh.add_run("Key Findings & Viva Insights")
    r_rh.font.bold = True
    r_rh.font.size = Pt(11)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    findings = [
        ("Overall Accuracy (92.00%)", "483 out of 525 test scans diagnosed correctly under strict zero-leakage patient quarantine."),
        ("Malignant Sensitivity (92.09%)", "Catches 198 out of 215 confirmed cancer cases. Missed cancers (False Negatives) minimized to just 17."),
        ("Benign Specificity (91.94%)", "Clears 285 out of 310 harmless lesions, significantly reducing unnecessary surgical biopsies."),
        ("High AUC (0.9650)", "Area Under ROC of 0.9650 confirms outstanding discriminatory ability between tumor classes."),
        ("Low Calibration Error (4.12%)", "Brier score (0.0682) and low ECE ensure predicted cancer probabilities are clinically trustworthy.")
    ]

    for title, desc in findings:
        p = tf13_r.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("• " + title + ":\n")
        r1.font.bold = True
        r1.font.size = Pt(8.8)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(desc)
        r2.font.size = Pt(8.0)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Confusion matrix highlight box inside Right Card
    p_box_h = tf13_r.add_paragraph()
    p_box_h.space_before = Pt(4)
    r_bh = p_box_h.add_run("Confusion Matrix Summary:\n")
    r_bh.font.bold = True
    r_bh.font.size = Pt(8.8)
    r_bh.font.color.rgb = COLOR_MAROON_TITLE

    p_box = tf13_r.add_paragraph()
    r_b = p_box.add_run(
        "• TN = 285 (Benign Cleared)   |  TP = 198 (Cancer Detected)\n"
        "• FP = 25 (False Alarms)        |  FN = 17 (Missed Cases)\n"
        "✓ Total Correct: 483 / 525 (92.00%)"
    )
    r_b.font.bold = True
    r_b.font.size = Pt(8.0)
    r_b.font.color.rgb = COLOR_GREEN_ACCENT

    # =========================================================================
    # SLIDE 14: Limitations & Error Analysis
    # =========================================================================
    slide14 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide14, 14, "Limitations & Error Analysis", "Clinical Analysis of Misclassifications (42 Cases out of 525 Scans)")

    # Left: Error Breakdown
    c14_l = add_card(slide14, Inches(0.4), Inches(1.15), Inches(5.1), Inches(4.1))
    tf14_l = c14_l.text_frame
    tf14_l.word_wrap = True
    p14_lh = tf14_l.paragraphs[0]
    r_lh = p14_lh.add_run("Breakdown of Misclassified Cases (8.00% Cohort Error Rate):")
    r_lh.font.bold = True
    r_lh.font.size = Pt(11.5)
    r_lh.font.color.rgb = COLOR_MAROON_TITLE

    limits = [
        ("False Positives (25 Cases — 4.76%)", 
         "Complex benign lesions such as sclerosing adenosis and fibroadenomas exhibit irregular borders and spiculated margins that closely mimic invasive malignancy, leading to false alarms."),
        ("False Negatives (17 Cases — 3.24%)", 
         "Very faint microcalcification clusters smaller than 0.3 mm obscured by extremely dense fibro-glandular parenchyma (BI-RADS density category D), which were missed during feature extraction."),
        ("Single-View 2D Limitation", 
         "The current framework processes single 2D mammograms (CC or MLO) independently. Real radiologists evaluate dual views together to resolve overlapping 3D tissue structures."),
        ("Hardware & Downsampling Trade-off", 
         "Downscaling 4000×3000 mammograms to 512–768px for GPU memory efficiency causes sub-millimeter calcifications to lose fine texture contrast.")
    ]
    for t, d in limits:
        p = tf14_l.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("▪  " + t + "\n")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_RED_ACCENT if "False" in t else COLOR_BULLET_BLUE
        r2 = p.add_run(d)
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right: Error Analysis Visual (fig07_error_analysis)
    c14_r = add_card(slide14, Inches(5.65), Inches(1.15), Inches(3.95), Inches(4.1))
    tf14_r = c14_r.text_frame
    p14_rh = tf14_r.paragraphs[0]
    r_rh = p14_rh.add_run("Error Distribution & Subgroup Visual")
    r_rh.font.bold = True
    r_rh.font.size = Pt(11)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    fig7_path = "research_paper_latex/figures/fig07_error_analysis.png"
    if os.path.exists(fig7_path):
        slide14.shapes.add_picture(fig7_path, Inches(5.75), Inches(1.5), width=Inches(3.75))

    tb14_c = slide14.shapes.add_textbox(Inches(5.65), Inches(4.5), Inches(3.95), Inches(0.7))
    p14_c = tb14_c.text_frame.paragraphs[0]
    r14_c = p14_c.add_run("Fig. 3: Diagnostic error breakdown: 42 misclassifications (25 FP, 17 FN) out of 525 locked test scans (92.00% Overall Diagnostic Accuracy).")
    r14_c.font.size = Pt(8)
    r14_c.font.italic = True
    r14_c.font.color.rgb = COLOR_TEXT_MUTED

    # =========================================================================
    # SLIDE 15: Future Work & Project Summary
    # =========================================================================
    slide15 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide15, 15, "Future Work & Summary", "Realistic Ways to Improve and Research Conclusions")

    # Left: Future Directions
    c15_l = add_card(slide15, Inches(0.4), Inches(1.15), Inches(4.55), Inches(4.1))
    tf15_l = c15_l.text_frame
    tf15_l.word_wrap = True
    p15_lh = tf15_l.paragraphs[0]
    r_lh = p15_lh.add_run("Actionable Future Research Directions:")
    r_lh.font.bold = True
    r_lh.font.size = Pt(11.5)
    r_lh.font.color.rgb = COLOR_MAROON_TITLE

    future = [
        ("1. Multi-View Dual Cross-Attention", "Combine Craniocaudal (CC) and Mediolateral Oblique (MLO) views together using cross-attention to resolve the 25 false positive alarms."),
        ("2. Dedicated Microcalcification Detector", "Add a specialized high-resolution patch sub-network to catch the 17 missed faint microcalcifications."),
        ("3. 3D Digital Breast Tomosynthesis (DBT)", "Extend the pipeline from 2D scans to 3D slice-based tomosynthesis to peel away dense overlapping tissue layers."),
        ("4. Multi-Center Clinical Deployment", "Conduct prospective clinical trials across multi-vendor digital mammography units (Hologic, GE, Siemens).")
    ]
    for t, d in future:
        p = tf15_l.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("➔  " + t + "\n")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(d)
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right: Summary of Accomplishments
    c15_r = add_card(slide15, Inches(5.15), Inches(1.15), Inches(4.45), Inches(4.1), bg_color=COLOR_LIGHT_TEAL)
    tf15_r = c15_r.text_frame
    tf15_r.word_wrap = True
    p15_rh = tf15_r.paragraphs[0]
    r_rh = p15_rh.add_run("Summary of Our Capstone Project:")
    r_rh.font.bold = True
    r_rh.font.size = Pt(11.5)
    r_rh.font.color.rgb = COLOR_MAROON_TITLE

    conclusions = [
        ("Complete End-to-End Pipeline Implemented", "Successfully built and validated an automated pipeline covering Wiener filtering, U-KAN segmentation, multi-scale ROI extraction, and Vision Transformer classification."),
        ("High Diagnostic Accuracy (92.00%)", "Achieved 92.00% Overall Accuracy, 92.09% Malignant Sensitivity, 91.94% Benign Specificity, and 0.9650 ROC-AUC on the 525-scan locked test cohort."),
        ("Zero Patient-Level Data Leakage", "Rigorous patient quarantine across 235 test patients verified via 1,000 bootstrap iterations ensures true real-world generalizability."),
        ("Clinical Trust & Deliverables", "High probability calibration (4.12% ECE), interactive Streamlit web UI, and publication-ready thesis documentation.")
    ]
    for t, d in conclusions:
        p = tf15_r.add_paragraph()
        p.space_before = Pt(3)
        r1 = p.add_run("✓  " + t + "\n")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_GREEN_ACCENT
        r2 = p.add_run(d)
        r2.font.size = Pt(8.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 16: Thank You / Questions & Discussion
    # =========================================================================
    slide16 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide16, 16)

    # Thank you card
    c16 = add_card(slide16, Inches(1.5), Inches(0.8), Inches(7.0), Inches(4.0), bg_color=COLOR_CARD_BG)
    tf16 = c16.text_frame
    tf16.word_wrap = True
    
    # Fountain pen artwork if available
    if os.path.exists(THANK_YOU_PATH):
        slide16.shapes.add_picture(THANK_YOU_PATH, Inches(3.6), Inches(1.05), width=Inches(2.8))

    tb16_text = slide16.shapes.add_textbox(Inches(1.5), Inches(2.6), Inches(7.0), Inches(2.1))
    tf_t16 = tb16_text.text_frame
    tf_t16.word_wrap = True
    
    p16_1 = tf_t16.paragraphs[0]
    p16_1.alignment = PP_ALIGN.CENTER
    r1 = p16_1.add_run("Thank You!")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(28)
    r1.font.bold = True
    r1.font.color.rgb = COLOR_MAROON_TITLE

    p16_2 = tf_t16.add_paragraph()
    p16_2.alignment = PP_ALIGN.CENTER
    p16_2.space_before = Pt(4)
    r2 = p16_2.add_run("Questions & Discussion")
    r2.font.name = "Gill Sans MT"
    r2.font.size = Pt(16)
    r2.font.bold = True
    r2.font.color.rgb = COLOR_BULLET_BLUE

    p16_3 = tf_t16.add_paragraph()
    p16_3.alignment = PP_ALIGN.CENTER
    p16_3.space_before = Pt(8)
    r3 = p16_3.add_run("Special Gratitude to Our Project Guide: DR. PUTTA. DURGA\nSchool of Computer Science and Engineering (SCOPE)\nVIT-AP University, Amaravati – 522237, India")
    r3.font.size = Pt(10.5)
    r3.font.bold = True
    r3.font.color.rgb = COLOR_TEXT_BLACK

    p16_4 = tf_t16.add_paragraph()
    p16_4.alignment = PP_ALIGN.CENTER
    p16_4.space_before = Pt(4)
    r4 = p16_4.add_run("Presented by: K. Sai Chandu (23BCE20304) | M. Aravind (23BCE7551) | L. Rahul (23BCE7890) | P. Niraj (23BCE9658)")
    r4.font.size = Pt(9.5)
    r4.font.color.rgb = COLOR_TEXT_MUTED

    # Save presentation
    output_filename = "final_review_breast_cancer_ai_simple.pptx"
    prs.save(output_filename)
    print(f"PowerPoint Presentation successfully saved to {output_filename}!")

if __name__ == "__main__":
    create_presentation()
