"""
Python script to generate the B.Tech Capstone Final Review PowerPoint Presentation
Title: Advanced Breast Cancer Diagnosis Using Wiener Filtering, Vision Transformer, and U-KAN-Based Medical Image Analysis
Template reference: Capstone_PPT_Template.pdf (16 slides)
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
COLOR_MAROON_TITLE = RGBColor(87, 35, 20)    # #572314
COLOR_MAROON_HEADER = RGBColor(116, 34, 23)  # #742217
COLOR_BULLET_BLUE   = RGBColor(56, 145, 167) # #3891A7
COLOR_RED_ACCENT    = RGBColor(230, 0, 0)    # #E60000
COLOR_TEXT_BLACK    = RGBColor(20, 20, 20)
COLOR_TEXT_MUTED    = RGBColor(90, 90, 90)
COLOR_CARD_BG       = RGBColor(248, 249, 250)
COLOR_CARD_BORDER   = RGBColor(215, 222, 230)
COLOR_CARD_HEADER   = RGBColor(235, 240, 245)
COLOR_GOLD_BADGE    = RGBColor(215, 200, 165)
COLOR_WHITE         = RGBColor(255, 255, 255)
COLOR_LIGHT_TEAL    = RGBColor(238, 246, 248)

LOGO_PATH = "template_assets/img_xref_19_367x93.png"
THANK_YOU_PATH = "template_assets/img_xref_78_299x168.png"

def create_presentation():
    prs = Presentation()
    # 16:9 widescreen layout matching 720pt x 405pt
    prs.slide_width = Inches(10.0)
    prs.slide_height = Inches(5.625)
    blank_layout = prs.slide_layouts[6] # Blank layout
    
    # -------------------------------------------------------------------------
    # Helper: Add Standard Header, Subheading, VIT-AP Logo, and Page Badge
    # -------------------------------------------------------------------------
    def apply_slide_decorations(slide, page_num, title_text=None, sub_text=None):
        # VIT-AP Logo (top-right)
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
        r_b = p_b.add_run()
        r_b.text = str(page_num)
        r_b.font.name = "Gill Sans MT"
        r_b.font.size = Pt(11)
        r_b.font.bold = True
        r_b.font.color.rgb = COLOR_GOLD_BADGE

        # Title (if given)
        if title_text:
            tb_t = slide.shapes.add_textbox(Inches(0.35), Inches(0.12), Inches(7.6), Inches(0.55))
            tf_t = tb_t.text_frame
            tf_t.word_wrap = True
            p_t = tf_t.paragraphs[0]
            p_t.alignment = PP_ALIGN.LEFT
            r_t = p_t.add_run()
            r_t.text = title_text
            r_t.font.name = "Times New Roman"
            r_t.font.size = Pt(22)
            r_t.font.bold = True
            r_t.font.color.rgb = COLOR_MAROON_TITLE

        # Subtitle with blue square bullet (if given)
        if sub_text:
            tb_s = slide.shapes.add_textbox(Inches(0.35), Inches(0.62), Inches(7.8), Inches(0.45))
            tf_s = tb_s.text_frame
            tf_s.word_wrap = True
            p_s = tf_s.paragraphs[0]
            p_s.alignment = PP_ALIGN.LEFT
            
            # Bullet symbol
            r_sym = p_s.add_run()
            r_sym.text = "▪ "
            r_sym.font.name = "Arial"
            r_sym.font.size = Pt(15)
            r_sym.font.bold = True
            r_sym.font.color.rgb = COLOR_BULLET_BLUE
            
            # Subtitle text
            r_st = p_s.add_run()
            r_st.text = sub_text
            r_st.font.name = "Gill Sans MT"
            r_st.font.size = Pt(16)
            r_st.font.bold = True
            r_st.font.color.rgb = COLOR_TEXT_BLACK

    # -------------------------------------------------------------------------
    # Helper: Create Visual Content Cards
    # -------------------------------------------------------------------------
    def add_card(slide, left, top, width, height, title=None, bg_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER):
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
    
    # "Capstone Final Review" Header
    tb_cfr = slide1.shapes.add_textbox(Inches(0.35), Inches(0.28), Inches(5.5), Inches(0.5))
    p_cfr = tb_cfr.text_frame.paragraphs[0]
    r_cfr = p_cfr.add_run()
    r_cfr.text = "Capstone Final Review"
    r_cfr.font.name = "Arial"
    r_cfr.font.size = Pt(26)
    r_cfr.font.bold = True
    r_cfr.font.color.rgb = COLOR_MAROON_HEADER
    
    # Project Title Box (Centered, Bold, Maroon)
    tb_title = slide1.shapes.add_textbox(Inches(0.6), Inches(0.95), Inches(8.8), Inches(1.15))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    p_title = tf_title.paragraphs[0]
    p_title.alignment = PP_ALIGN.CENTER
    r_title = p_title.add_run()
    r_title.text = "[ADVANCED BREAST CANCER DIAGNOSIS USING WIENER FILTERING, VISION TRANSFORMER, AND U-KAN-BASED MEDICAL IMAGE ANALYSIS]"
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(18)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_MAROON_TITLE

    # Supervised By Block
    tb_sup = slide1.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(5.5), Inches(0.7))
    tf_sup = tb_sup.text_frame
    p_sup = tf_sup.paragraphs[0]
    
    r_s1 = p_sup.add_run()
    r_s1.text = "Supervised By: "
    r_s1.font.name = "Gill Sans MT"
    r_s1.font.size = Pt(14)
    r_s1.font.bold = True
    r_s1.font.color.rgb = COLOR_RED_ACCENT
    
    r_s2 = p_sup.add_run()
    r_s2.text = "DR. PUTTA. DURGA\n"
    r_s2.font.name = "Gill Sans MT"
    r_s2.font.size = Pt(14)
    r_s2.font.bold = True
    r_s2.font.color.rgb = COLOR_MAROON_TITLE
    
    r_s3 = p_sup.add_run()
    r_s3.text = "Assistant Professor Senior Grade 1, School of Computer Science and Engineering"
    r_s3.font.name = "Gill Sans MT"
    r_s3.font.size = Pt(11)
    r_s3.font.color.rgb = COLOR_TEXT_MUTED

    # SDP ID Block
    tb_sdp = slide1.shapes.add_textbox(Inches(0.5), Inches(2.95), Inches(5.5), Inches(0.4))
    p_sdp = tb_sdp.text_frame.paragraphs[0]
    r_sdp1 = p_sdp.add_run()
    r_sdp1.text = "SDP Id: "
    r_sdp1.font.name = "Gill Sans MT"
    r_sdp1.font.size = Pt(13)
    r_sdp1.font.bold = True
    r_sdp1.font.color.rgb = COLOR_RED_ACCENT
    
    r_sdp2 = p_sdp.add_run()
    r_sdp2.text = "[Pending / SCOPE-SDP-2026]"
    r_sdp2.font.name = "Gill Sans MT"
    r_sdp2.font.size = Pt(13)
    r_sdp2.font.bold = True
    r_sdp2.font.color.rgb = COLOR_TEXT_MUTED

    # Student Names Block
    tb_std = slide1.shapes.add_textbox(Inches(0.5), Inches(3.35), Inches(5.5), Inches(1.8))
    tf_std = tb_std.text_frame
    p_std_h = tf_std.paragraphs[0]
    r_std_h = p_std_h.add_run()
    r_std_h.text = "Name of the Student(s) with Regd. No.:"
    r_std_h.font.name = "Gill Sans MT"
    r_std_h.font.size = Pt(13)
    r_std_h.font.bold = True
    r_std_h.font.color.rgb = COLOR_TEXT_BLACK

    students = [
        "• K. SAI CHANDU (23BCE20304)",
        "• M. ARAVIND (23BCE7551)",
        "• L. RAHUL (23BCE7890)",
        "• P. NIRAJ (23BCE9658)"
    ]
    for s in students:
        p_item = tf_std.add_paragraph()
        r_item = p_item.add_run()
        r_item.text = s
        r_item.font.name = "Gill Sans MT"
        r_item.font.size = Pt(11.5)
        r_item.font.bold = True
        r_item.font.color.rgb = COLOR_TEXT_BLACK

    # Bottom Right SCOPE Branding
    tb_scope = slide1.shapes.add_textbox(Inches(6.8), Inches(3.95), Inches(2.8), Inches(1.3))
    tf_scope = tb_scope.text_frame
    p_sc1 = tf_scope.paragraphs[0]
    p_sc1.alignment = PP_ALIGN.RIGHT
    r_sc1 = p_sc1.add_run()
    r_sc1.text = "SCOPE\n"
    r_sc1.font.name = "Gill Sans MT"
    r_sc1.font.size = Pt(18)
    r_sc1.font.bold = True
    r_sc1.font.color.rgb = COLOR_RED_ACCENT
    
    r_sc2 = p_sc1.add_run()
    r_sc2.text = "VIT-AP University,\nAmaravati, India"
    r_sc2.font.name = "Gill Sans MT"
    r_sc2.font.size = Pt(14)
    r_sc2.font.bold = True
    r_sc2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 2: Presentation Outline
    # =========================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide2, 2, "Presentation Outline")
    
    # 2-column cards for Outline
    c_left = add_card(slide2, Inches(0.5), Inches(1.15), Inches(4.35), Inches(4.1))
    tf_ol1 = c_left.text_frame
    tf_ol1.word_wrap = True
    
    items_col1 = [
        ("Introduction", True, [
            "Project Overview",
            "Problem Statement & Motivations",
            "Objectives & Expected Impact"
        ]),
        ("Background & Related Work", True, [
            "Existing Solutions & Their Limitations",
            "Improvements Over Existing Solutions"
        ]),
        ("Proposed Solution", True, [
            "System Architecture & Flowchart",
            "Key Components & Modules",
            "Algorithms, Frameworks & Tools"
        ])
    ]
    
    for sec_idx, (sec_title, is_main, sub_items) in enumerate(items_col1):
        p_m = tf_ol1.paragraphs[0] if sec_idx == 0 else tf_ol1.add_paragraph()
        r_b = p_m.add_run()
        r_b.text = "▪ "
        r_b.font.color.rgb = COLOR_BULLET_BLUE
        r_b.font.bold = True
        r_b.font.size = Pt(13)
        r_m = p_m.add_run()
        r_m.text = sec_title
        r_m.font.bold = True
        r_m.font.size = Pt(13)
        r_m.font.color.rgb = COLOR_MAROON_HEADER
        
        for sub in sub_items:
            p_sub = tf_ol1.add_paragraph()
            r_sb = p_sub.add_run()
            r_sb.text = "    ▫ "
            r_sb.font.color.rgb = COLOR_BULLET_BLUE
            r_sb.font.size = Pt(10.5)
            r_st = p_sub.add_run()
            r_st.text = sub
            r_st.font.size = Pt(11)
            r_st.font.color.rgb = COLOR_TEXT_BLACK

    c_right = add_card(slide2, Inches(5.15), Inches(1.15), Inches(4.35), Inches(4.1))
    tf_ol2 = c_right.text_frame
    tf_ol2.word_wrap = True
    
    items_col2 = [
        ("Implementation and Results", True, [
            "Dataset Curation & Patient Quarantining",
            "Parameter Specifications & Environment",
            "Experimental Outcomes & Error Taxonomy",
            "Cross-Generational Comparison (V5-V8)"
        ]),
        ("Summary & Future Roadmap", True, [
            "Key Findings & Diagnostic Insights",
            "Technical & Clinical Limitations",
            "Strategic Future Directions"
        ]),
        ("Bibliography & Team Biodata", True, [
            "Verified Academic Literature (IEEE)",
            "Project Credits & Team Details"
        ])
    ]
    
    for sec_idx, (sec_title, is_main, sub_items) in enumerate(items_col2):
        p_m = tf_ol2.paragraphs[0] if sec_idx == 0 else tf_ol2.add_paragraph()
        r_b = p_m.add_run()
        r_b.text = "▪ "
        r_b.font.color.rgb = COLOR_BULLET_BLUE
        r_b.font.bold = True
        r_b.font.size = Pt(13)
        r_m = p_m.add_run()
        r_m.text = sec_title
        r_m.font.bold = True
        r_m.font.size = Pt(13)
        r_m.font.color.rgb = COLOR_MAROON_HEADER
        
        for sub in sub_items:
            p_sub = tf_ol2.add_paragraph()
            r_sb = p_sub.add_run()
            r_sb.text = "    ▫ "
            r_sb.font.color.rgb = COLOR_BULLET_BLUE
            r_sb.font.size = Pt(10.5)
            r_st = p_sub.add_run()
            r_st.text = sub
            r_st.font.size = Pt(11)
            r_st.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 3: Introduction - Project Overview
    # =========================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide3, 3, "Introduction", "Project Overview")
    
    # Left Content Card
    c3 = add_card(slide3, Inches(0.4), Inches(1.15), Inches(5.2), Inches(4.1))
    tf3 = c3.text_frame
    tf3.word_wrap = True
    
    p3_points = [
        ("Clinical Screening Modality:", " Full-Field Digital Mammography (FFDM) serves as the primary international screening tool for asymptomatic early breast cancer detection, significantly reducing mortality rates."),
        ("Radiological Interpretation Dilemma:", " Diagnosing subtle polymorphic lesions, clustered pleomorphic microcalcifications (< 0.5 mm), and architectural distortions in dense breasts remains extremely difficult due to glandular tissue overlap."),
        ("Proposed Research Pipeline:", " Investigates a unified end-to-end framework integrating: (1) 2D spatial adaptive Wiener filtering + CLAHE, (2) Dual-resolution Kolmogorov-Arnold Network (U-KAN) segmentation, and (3) Concentric multi-scale Vision Transformer (ViT) candidate-gated classification."),
        ("Autonomous Whole-Canvas Goal:", " Eliminate dependency on radiologist-drawn manual bounding boxes by autonomously discovering suspicious candidate regions while strictly preventing patient-level data leakage.")
    ]
    
    for idx, (title_str, text_str) in enumerate(p3_points):
        p = tf3.paragraphs[0] if idx == 0 else tf3.add_paragraph()
        p.space_after = Pt(8)
        r1 = p.add_run()
        r1.text = "• " + title_str
        r1.font.bold = True
        r1.font.size = Pt(11.5)
        r1.font.color.rgb = COLOR_MAROON_TITLE
        
        r2 = p.add_run()
        r2.text = text_str
        r2.font.size = Pt(11)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # Right Image Card: Preprocessing comparison
    c3_r = add_card(slide3, Inches(5.8), Inches(1.15), Inches(3.8), Inches(4.1))
    tf3_r = c3_r.text_frame
    p_img_t = tf3_r.paragraphs[0]
    p_img_t.alignment = PP_ALIGN.CENTER
    r_it = p_img_t.add_run()
    r_it.text = "Mammography Preprocessing Workflow"
    r_it.font.bold = True
    r_it.font.size = Pt(11)
    r_it.font.color.rgb = COLOR_MAROON_TITLE

    img_p3 = "reports/preprocessing_visual_comparison.png"
    if os.path.exists(img_p3):
        slide3.shapes.add_picture(img_p3, Inches(5.95), Inches(1.5), width=Inches(3.5))

    # =========================================================================
    # SLIDE 4: Introduction - Problem Statement & Motivations
    # =========================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide4, 4, "Introduction", "Problem Statement & Motivations")
    
    problems = [
        ("Parenchymal Masking Effect", "In dense breast parenchyma (BI-RADS C/D), neoplastic lesions share nearly identical X-ray linear attenuation with normal glandular tissue, causing clinical false negative rates of 15% to 30%."),
        ("Quantum Noise Mottle", "Strict radiation dose limits to minimize ionizing exposure produce Poisson-Gaussian noise mottle that obscures fine spicular margins and reduces contrast resolution."),
        ("Receptive Field Dilemma", "Traditional CNNs struggle to simultaneously capture micro-scale calcifications (< 5 pixels) and macro-scale parenchymal architectural disruption extending centimeters into stroma."),
        ("Pervasive Data Leakage", "Existing CAD studies often split datasets by scan rather than patient, contaminating test sets with correlated bilateral views and inflating reported diagnostic accuracy.")
    ]
    
    card_w = Inches(4.35)
    card_h = Inches(1.9)
    positions = [
        (Inches(0.4), Inches(1.15)),
        (Inches(5.2), Inches(1.15)),
        (Inches(0.4), Inches(3.25)),
        (Inches(5.2), Inches(3.25))
    ]
    
    for idx, (p_title, p_desc) in enumerate(problems):
        pos_x, pos_y = positions[idx]
        card = add_card(slide4, pos_x, pos_y, card_w, card_h)
        tf = card.text_frame
        tf.word_wrap = True
        
        p_hdr = tf.paragraphs[0]
        r_icon = p_hdr.add_run()
        r_icon.text = f"[{idx+1}] "
        r_icon.font.bold = True
        r_icon.font.size = Pt(12)
        r_icon.font.color.rgb = COLOR_RED_ACCENT
        
        r_th = p_hdr.add_run()
        r_th.text = p_title
        r_th.font.bold = True
        r_th.font.size = Pt(12)
        r_th.font.color.rgb = COLOR_MAROON_TITLE
        
        p_body = tf.add_paragraph()
        p_body.space_before = Pt(4)
        r_b = p_body.add_run()
        r_b.text = p_desc
        r_b.font.size = Pt(10.5)
        r_b.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 5: Introduction - Objectives & Expected Impact
    # =========================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide5, 5, "Introduction", "Objectives & Expected Impact")
    
    # Left Card: Objectives
    c5_l = add_card(slide5, Inches(0.4), Inches(1.15), Inches(5.3), Inches(4.1))
    tf5_l = c5_l.text_frame
    tf5_l.word_wrap = True
    
    p5_hdr = tf5_l.paragraphs[0]
    r5_h = p5_hdr.add_run()
    r5_h.text = "Core Technical Objectives"
    r5_h.font.bold = True
    r5_h.font.size = Pt(13)
    r5_h.font.color.rgb = COLOR_MAROON_TITLE
    
    objs = [
        "1. Implement 2D spatial adaptive Wiener filtering with local variance tracking to attenuate quantum mottle while preserving sharp lesion margins.",
        "2. Develop dual-resolution (512×512 and 768×768) U-KAN semantic segmentation with learnable B-splines to extract Top-K=3 RoI candidate proposals.",
        "3. Engineer concentric multi-scale Vision Transformer receptive fields (1.2×, 1.8×, 2.5×, 4.0×, LoG calc patch, global context) into a 4,608-dim latent space.",
        "4. Design candidate-attention softmax gating to weight candidate proposals for whole-canvas scan-level prediction.",
        "5. Rigorously quarantine test manifests at the patient level to eliminate data leakage across CBIS-DDSM cohorts.",
        "6. Establish clinical interpretability via 12-layer recursive ViT self-attention rollout without post-hoc gradient approximations."
    ]
    for o in objs:
        p = tf5_l.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run(o)
        r.font.size = Pt(10)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # Right Card: Expected Impact
    c5_r = add_card(slide5, Inches(5.9), Inches(1.15), Inches(3.7), Inches(4.1), bg_color=COLOR_LIGHT_TEAL)
    tf5_r = c5_r.text_frame
    tf5_r.word_wrap = True
    
    p5_rh = tf5_r.paragraphs[0]
    r_rh = p5_rh.add_run()
    r_rh.text = "Expected Research Impact"
    r_rh.font.bold = True
    r_rh.font.size = Pt(13)
    r_rh.font.color.rgb = COLOR_BULLET_BLUE
    
    impacts = [
        ("Autonomous Workflow:", " Bridges the divide between radiologist pre-cropped patch classifiers and autonomous screening of whole raw mammograms."),
        ("High-Fidelity Localization:", " Replaces rigid convolutional kernels with flexible B-spline curves to capture polymorphic malignant boundaries."),
        ("Clinician Reassurance:", " Attention rollout provides verifiable visual saliency, enabling radiologists to validate algorithmic reasoning."),
        ("Research Prototype:", " Establishes a reproducible benchmark platform for computer-assisted diagnosis, subject to clinical validation.")
    ]
    for im_t, im_b in impacts:
        p = tf5_r.add_paragraph()
        p.space_before = Pt(6)
        r1 = p.add_run("• " + im_t)
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = COLOR_TEXT_BLACK
        r2 = p.add_run(im_b)
        r2.font.size = Pt(10.5)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 6: Background & Related Work - Related Work & Their Limitations
    # =========================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide6, 6, "Background & Related Work", "Related Work & Their Limitations")
    
    # Table of Related Works
    table_shape = slide6.shapes.add_table(5, 4, Inches(0.4), Inches(1.15), Inches(9.2), Inches(3.9))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(1.8)
    tbl.columns[1].width = Inches(2.2)
    tbl.columns[2].width = Inches(2.6)
    tbl.columns[3].width = Inches(2.6)
    
    lit_rows = [
        ("Reference / Study", "Methodology / Architecture", "Main Contribution", "Limitation / Research Gap"),
        ("McKinney et al.\n(Nature 2020)", "Ensemble CNN Screening CADx", "Reduced false positives & false negatives vs radiologists", "Requires massive proprietary private data; black-box decision models."),
        ("Shen et al.\n(Sci Rep 2019)", "Deep CNN on Mammography", "Achieved 91.4% accuracy on pre-cropped RoI patches", "Cannot process whole mammograms autonomously; scan-level leakage risk."),
        ("Ronneberger et al.\n(MICCAI 2015)", "Standard U-Net CNN", "Skip-connections for medical semantic segmentation", "Fixed activation functions struggle with polymorphic micro-calcifications."),
        ("Dosovitskiy et al.\n(ICLR 2021) / ViT", "Vision Transformer (ViT-B/16)", "Self-attention for long-range global context", "Single-scale patch tokenization lacks concentric multi-scale lesion context.")
    ]
    
    for r_idx, row_vals in enumerate(lit_rows):
        is_hdr = (r_idx == 0)
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx == 0 and not is_hdr else (PP_ALIGN.CENTER if is_hdr else PP_ALIGN.LEFT)
            for r in p.runs:
                r.font.name = "Gill Sans MT"
                r.font.size = Pt(10.5 if not is_hdr else 11)
                r.font.bold = is_hdr
                r.font.color.rgb = COLOR_WHITE if is_hdr else COLOR_TEXT_BLACK
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_MAROON_HEADER if is_hdr else (COLOR_CARD_BG if r_idx % 2 == 1 else COLOR_WHITE)

    # =========================================================================
    # SLIDE 7: Background & Related Work - Improvements over Existing Solutions
    # =========================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide7, 7, "Background & Related Work", "Improvements over Existing Solutions")
    
    improvements = [
        ("Adaptive Spatial Wiener Denoising", 
         "Standard: Global smoothing blurs fine lesion spicules.",
         "Our Solution: 5×5 spatial Wiener filter with local variance tracking suppresses quantum noise mottle while strictly maintaining sharp microcalcification margins."),
        ("Spline-Based KAN Localization", 
         "Standard: Convolutional U-Nets use rigid fixed activations.",
         "Our Solution: Learnable 1D B-spline curves (U-KAN) on dual-resolution streams (512 & 768) dynamically adapt to irregular tumor boundaries without manual bounding boxes."),
        ("Concentric Multi-Scale ViT Fusion", 
         "Standard: Single crop misses either core texture or context.",
         "Our Solution: Fuses 4 concentric scales (1.2×, 1.8×, 2.5×, 4.0×), high-pass calcification patch, and global anatomy into a 4,608-dimensional joint latent embedding."),
        ("Authentic 12-Layer Attention Rollout", 
         "Standard: Noisy post-hoc gradient heuristics (Grad-CAM).",
         "Our Solution: Recursive attention rollout mathematically models true token information flow across all 12 Transformer layers, verifying feature saliency at tumor borders.")
    ]
    
    for idx, (imp_title, imp_std, imp_sol) in enumerate(improvements):
        pos_x, pos_y = positions[idx]
        card = add_card(slide7, pos_x, pos_y, card_w, card_h)
        tf = card.text_frame
        tf.word_wrap = True
        
        p_hdr = tf.paragraphs[0]
        r_th = p_hdr.add_run("✓ " + imp_title)
        r_th.font.bold = True
        r_th.font.size = Pt(11.5)
        r_th.font.color.rgb = COLOR_MAROON_TITLE
        
        p_std = tf.add_paragraph()
        p_std.space_before = Pt(3)
        r_s1 = p_std.add_run(imp_std + "\n")
        r_s1.font.size = Pt(10)
        r_s1.font.color.rgb = COLOR_TEXT_MUTED
        
        r_s2 = p_std.add_run(imp_sol)
        r_s2.font.size = Pt(10.5)
        r_s2.font.bold = True
        r_s2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 8: Proposed Solution - System Architecture
    # =========================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide8, 8, "Proposed Solution", "System Architecture / Model Diagram / UML diagrams")
    
    # Left: Architecture Diagram
    img_arch = "research_paper_latex/figures/fig01_system_architecture.png"
    if os.path.exists(img_arch):
        slide8.shapes.add_picture(img_arch, Inches(0.4), Inches(1.15), width=Inches(4.8))
        
    # Right: Workflow Callout Cards
    c8 = add_card(slide8, Inches(5.4), Inches(1.15), Inches(4.2), Inches(4.1))
    tf8 = c8.text_frame
    tf8.word_wrap = True
    
    p8_h = tf8.paragraphs[0]
    r8_h = p8_h.add_run()
    r8_h.text = "Pipeline Execution Stages"
    r8_h.font.bold = True
    r8_h.font.size = Pt(13)
    r8_h.font.color.rgb = COLOR_MAROON_TITLE
    
    stages = [
        ("Stage 1 (Preprocessing):", " 5×5 Adaptive Wiener filtering attenuates Poisson quantum mottle; CLAHE (clip 2.0) expands dynamic range."),
        ("Stage 2 (Dual U-KAN):", " Dual 512×512 and 768×768 streams evaluate B-splines to generate continuous posterior probability maps M_pred."),
        ("Stage 3 (Top-K RoI Selection):", " Deterministic connected component analysis ranks Top-K=3 candidates by posterior probability mass (fallback handles dense tissue)."),
        ("Stage 4 (Multi-Scale ViT):", " 4 concentric crops (1.2× to 4.0×) + calcification patch + global breast tokenized into 4,608-dim vector."),
        ("Stage 5 (Gating & Decision):", " Candidate-attention gating aggregates candidate embeddings for final Benign / Malignant classification & attention rollout.")
    ]
    for s_title, s_desc in stages:
        p = tf8.add_paragraph()
        p.space_before = Pt(4)
        r1 = p.add_run("• " + s_title)
        r1.font.bold = True
        r1.font.size = Pt(10.5)
        r1.font.color.rgb = COLOR_BULLET_BLUE
        r2 = p.add_run(s_desc)
        r2.font.size = Pt(10)
        r2.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 9: Proposed Solution - Key Components/Features & Modules
    # =========================================================================
    slide9 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide9, 9, "Proposed Solution", "Key Components/Features & Modules")
    
    modules = [
        ("Module 1: Adaptive Wiener Preprocessor",
         "• Purpose: Statistical noise restoration & contrast optimization.\n"
         "• Input: Raw normalized mammogram canvas [0.0, 1.0].\n"
         "• Formulation: Evaluates local mean μ and variance σ² with MAD noise variance σ_n²: γ = max(0, (σ²-σ_n²)/(σ²+ε)).\n"
         "• Output: Enhanced 16-bit / float32 canvas preserving lesion edges."),
        ("Module 2: U-KAN Candidate Proposal Engine",
         "• Purpose: Autonomous lesion localization without manual crops.\n"
         "• Architecture: Dual-resolution (512 & 768) U-Net with KAN B-splines.\n"
         "• Formulation: ϕ(x) = w_b SiLU(x) + w_s Σ c_i B_i(x) (order k=3, grid G=5).\n"
         "• Output: Top-K=3 candidate coordinates with deterministic fallback."),
        ("Module 3: Multi-Scale ViT Feature Extractor",
         "• Purpose: Simultaneous intra-lesion and contextual modeling.\n"
         "• Views: Local (1.2×), Medium (1.8×), Large (2.5×), Context (4.0×), Calc patch (LoG), Global downsampled canvas.\n"
         "• Backbone: ViT-B/16 (12 blocks, 768 dim, 12 heads).\n"
         "• Output: 4,608-dimensional joint latent descriptor per candidate."),
        ("Module 4: Attention Gated Classifier & Rollout",
         "• Purpose: Multi-candidate synthesis & explainability.\n"
         "• Formulation: Softmax gating α_k = exp(w_gᵀ z_k) / Σ exp(w_gᵀ z_j); Aggregate descriptor Z = Σ α_k z_k.\n"
         "• Classification: 3-layer MLP head with LayerNorm and GELU.\n"
         "• Explainability: 12-layer recursive attention rollout S = R^(12)[CLS].")
    ]
    
    for idx, (m_title, m_desc) in enumerate(modules):
        pos_x, pos_y = positions[idx]
        card = add_card(slide9, pos_x, pos_y, card_w, card_h)
        tf = card.text_frame
        tf.word_wrap = True
        
        p_hdr = tf.paragraphs[0]
        r_th = p_hdr.add_run(m_title)
        r_th.font.bold = True
        r_th.font.size = Pt(11)
        r_th.font.color.rgb = COLOR_MAROON_TITLE
        
        p_body = tf.add_paragraph()
        p_body.space_before = Pt(2)
        r_b = p_body.add_run(m_desc)
        r_b.font.size = Pt(9.5)
        r_b.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 10: Proposed Solution - Algorithms, Technologies, Frameworks & Tools
    # =========================================================================
    slide10 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide10, 10, "Proposed Solution", "Algorithms Used/Technologies, Frameworks, and Tools Used")
    
    col_w3 = Inches(2.95)
    col_h3 = Inches(4.1)
    
    # Col 1: Algorithms & Methods
    c10_1 = add_card(slide10, Inches(0.4), Inches(1.15), col_w3, col_h3)
    tf10_1 = c10_1.text_frame
    tf10_1.word_wrap = True
    p1 = tf10_1.paragraphs[0]
    r = p1.add_run("Algorithms & Methods")
    r.font.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    algos = [
        "• Adaptive 2D Wiener Filter: Minimum mean-squared error signal restoration.",
        "• Median Absolute Deviation: Robust non-parametric sensor noise estimation.",
        "• Kolmogorov-Arnold Networks: Univariate B-spline activation functions on edges.",
        "• Vision Transformer: Multi-head self-attention token interaction.",
        "• Attention Rollout: 12-layer recursive information flow tracking.",
        "• Focal Loss (γ=2.0, α=0.6): Handles extreme foreground-background class imbalance."
    ]
    for a in algos:
        p = tf10_1.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run(a)
        r.font.size = Pt(9.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # Col 2: Frameworks & Libraries
    c10_2 = add_card(slide10, Inches(3.52), Inches(1.15), col_w3, col_h3)
    tf10_2 = c10_2.text_frame
    tf10_2.word_wrap = True
    p2 = tf10_2.paragraphs[0]
    r = p2.add_run("Technologies & Frameworks")
    r.font.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    techs = [
        "• Python 3.12: Core programming environment.",
        "• PyTorch 2.6.0 + CUDA 12.4: GPU autograd, neural tensor modeling.",
        "• torchvision 0.21.0 & timm 1.0.15: Vision Transformer pretraining & tokenization.",
        "• OpenCV 4.11.0 & SciPy 1.15.2: Spatial filtering, CLAHE, morphology.",
        "• NumPy 2.2.3 & pandas 2.2.3: Array computations, manifest validation.",
        "• scikit-learn 1.6.1: ROC-AUC, PR-AUC, bootstrap metrics calculation."
    ]
    for t in techs:
        p = tf10_2.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run(t)
        r.font.size = Pt(9.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # Col 3: Testing & Hardware
    c10_3 = add_card(slide10, Inches(6.65), Inches(1.15), col_w3, col_h3)
    tf10_3 = c10_3.text_frame
    tf10_3.word_wrap = True
    p3 = tf10_3.paragraphs[0]
    r = p3.add_run("Deployment & Hardware")
    r.font.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    hws = [
        "• Web Dashboard: Streamlit 1.42.0 interactive medical GUI.",
        "• Automated Test Suite: pytest 8.3.4 (42 verified automated unit & integration tests passed).",
        "• GPU Compute: NVIDIA GeForce RTX 2050 Laptop GPU (4.0 GB dedicated VRAM).",
        "• Training Workstation: NVIDIA RTX A6000 (48 GB VRAM) for full-resolution multi-scale training.",
        "• Medical Standards: DICOM PS3.x 16-bit support, BI-RADS terminology compliance."
    ]
    for h in hws:
        p = tf10_3.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run(h)
        r.font.size = Pt(9.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 11: Implementation and Results - Dataset & Input/Output Descriptions
    # =========================================================================
    slide11 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide11, 11, "Implementation and Results", "Dataset Descriptions / Input – Output Descriptions")
    
    # Dataset Table
    tbl_ds_shape = slide11.shapes.add_table(5, 7, Inches(0.4), Inches(1.15), Inches(9.2), Inches(1.9))
    tbl_ds = tbl_ds_shape.table
    tbl_ds.columns[0].width = Inches(1.8)
    tbl_ds.columns[1].width = Inches(1.2)
    tbl_ds.columns[2].width = Inches(1.2)
    tbl_ds.columns[3].width = Inches(1.3)
    tbl_ds.columns[4].width = Inches(1.3)
    tbl_ds.columns[5].width = Inches(1.2)
    tbl_ds.columns[6].width = Inches(1.2)
    
    ds_rows = [
        ("Cohort Partition", "Unique Patients", "Total Scans", "Benign Scans", "Malignant Scans", "Mass Scans", "Calc Scans"),
        ("Training Set", "1,096 (70.0%)", "2,501 (70.1%)", "1,470 (58.8%)", "1,031 (41.2%)", "1,185", "1,316"),
        ("Validation Set", "235 (15.0%)", "541 (15.2%)", "330 (61.0%)", "211 (39.0%)", "244", "297"),
        ("Locked Test Set", "235 (15.0%)", "526 (14.7%)", "311 (59.1%)", "215 (40.9%)", "267", "259"),
        ("Total Population", "1,566 Patients", "3,568 Scans", "2,111 (59.2%)", "1,457 (40.8%)", "1,696", "1,872")
    ]
    for r_idx, row_vals in enumerate(ds_rows):
        is_hdr = (r_idx == 0)
        is_tot = (r_idx == 4)
        for c_idx, val in enumerate(row_vals):
            cell = tbl_ds.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.name = "Gill Sans MT"
                r.font.size = Pt(9.5 if not is_hdr else 10)
                r.font.bold = is_hdr or is_tot
                r.font.color.rgb = COLOR_WHITE if is_hdr else COLOR_TEXT_BLACK
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_MAROON_HEADER if is_hdr else (COLOR_CARD_HEADER if is_tot else COLOR_WHITE)

    # Lower Two Cards: Input Description & Output Description
    c11_in = add_card(slide11, Inches(0.4), Inches(3.2), Inches(4.45), Inches(2.0))
    tf11_in = c11_in.text_frame
    tf11_in.word_wrap = True
    p = tf11_in.paragraphs[0]
    r = p.add_run("Input Descriptions")
    r.font.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    in_desc = (
        "• Source: CBIS-DDSM (Curated Breast Imaging Subset of DDSM) from TCIA.\n"
        "• Modality: Full-Field Digital Mammography (FFDM), 16-bit / 8-bit DICOM & JPEG.\n"
        "• Views: Bilateral Craniocaudal (CC) and Mediolateral Oblique (MLO) views.\n"
        "• Zero Leakage: Strict patient-level separation guaranteed across all splits (0 patient overlap)."
    )
    p2 = tf11_in.add_paragraph()
    p2.space_before = Pt(2)
    r = p2.add_run(in_desc)
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_BLACK

    c11_out = add_card(slide11, Inches(5.15), Inches(3.2), Inches(4.45), Inches(2.0))
    tf11_out = c11_out.text_frame
    tf11_out.word_wrap = True
    p = tf11_out.paragraphs[0]
    r = p.add_run("Output Descriptions")
    r.font.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    out_desc = (
        "• Pathology Prediction: Calibrated binary classification (Benign vs Malignant).\n"
        "• Posterior Probabilities: Softmax confidence scores summing strictly to 1.000.\n"
        "• Localization Bounding Box: Top-3 candidate bounding boxes with RoI coordinates.\n"
        "• Explainability Visualization: 12-layer Vision Transformer Attention Rollout heatmap overlaid on mammographic breast canvas."
    )
    p2 = tf11_out.add_paragraph()
    p2.space_before = Pt(2)
    r = p2.add_run(out_desc)
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 12: Implementation and Results - Parameters Descriptions
    # =========================================================================
    slide12 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide12, 12, "Implementation and Results", "Parameters Descriptions (if any)")
    
    tbl_param_shape = slide12.shapes.add_table(11, 3, Inches(0.4), Inches(1.15), Inches(9.2), Inches(3.9))
    tbl_p = tbl_param_shape.table
    tbl_p.columns[0].width = Inches(2.8)
    tbl_p.columns[1].width = Inches(3.0)
    tbl_p.columns[2].width = Inches(3.4)
    
    param_data = [
        ("Hyperparameter / Setting", "Implemented Value", "Architectural Scope & Purpose"),
        ("Dual-Stream Resolutions", "512×512 (Working), 768×768 (Detail)", "U-KAN parallel contextual & microcalcification streams"),
        ("Spatial Wiener Filter Window", "5 × 5 spatial neighborhood", "Local variance estimation with MAD noise floor"),
        ("CLAHE Contrast Enhancement", "Clip Limit = 2.0, Grid = 8 × 8", "Glandular dynamic range expansion"),
        ("U-KAN Spline Formulation", "Order k = 3, Grid intervals G = 5", "Nonlinear edge activations via learnable B-splines"),
        ("Segmentation Threshold & Top-K", "τ = 0.15, Top-K = 3 candidate RoIs", "Connected component posterior probability mass ranking"),
        ("Concentric RoI Scales", "1.2×, 1.8×, 2.5×, 4.0× window widths", "Isolates core lesion, peritumoral stroma, and spicules"),
        ("ViT Transformer Backbone", "vit_base_patch16_224 (D=768, 12 blocks)", "Pretrained ImageNet-21k, patch size 16×16, 12 heads"),
        ("Classification MLP Head", "4608 → 1024 → 256 → 2", "LayerNorm, GELU activation, Dropout = 0.25"),
        ("Optimization & Learning Rates", "AdamW, LR = 1e-4 (U-KAN), 2e-5 (ViT)", "Cosine learning rate decay with weight decay 1e-4"),
        ("Loss Function & Epochs", "Focal Loss (γ = 2.0, α = 0.6), 50 + 35 eps", "Addresses background-foreground class imbalance")
    ]
    
    for r_idx, row_vals in enumerate(param_data):
        is_hdr = (r_idx == 0)
        for c_idx, val in enumerate(row_vals):
            cell = tbl_p.cell(r_idx, c_idx)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx == 1 and not is_hdr else (PP_ALIGN.CENTER if is_hdr else PP_ALIGN.LEFT)
            for r in p.runs:
                r.font.name = "Gill Sans MT"
                r.font.size = Pt(9.5 if not is_hdr else 10.5)
                r.font.bold = is_hdr or (c_idx == 0)
                r.font.color.rgb = COLOR_WHITE if is_hdr else COLOR_TEXT_BLACK
            cell.fill.solid()
            cell.fill.fore_color.rgb = COLOR_MAROON_HEADER if is_hdr else (COLOR_CARD_BG if r_idx % 2 == 1 else COLOR_WHITE)

    # =========================================================================
    # SLIDE 13: Implementation and Results - Experimental Outcomes
    # =========================================================================
    slide13 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide13, 13, "Implementation and Results", "Experimental Outcomes ( Tables/Figures/User Interface Snaps)")
    
    # Left Card: Real Verified Test Metrics Table
    c13_l = add_card(slide13, Inches(0.4), Inches(1.15), Inches(4.5), Inches(4.1))
    tf13_l = c13_l.text_frame
    tf13_l.word_wrap = True
    
    p_th = tf13_l.paragraphs[0]
    r = p_th.add_run("Measured Locked Test Set Performance")
    r.font.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    p_sub_t = tf13_l.add_paragraph()
    r = p_sub_t.add_run("Independent Frozen Test Cohort (N = 526 scans, 235 patients)")
    r.font.italic = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_MUTED
    
    metrics_display = [
        ("Overall Classification Accuracy", "64.45% (339 / 526)", "[60.46% – 68.25%]"),
        ("Malignant Sensitivity (Recall)", "66.98% (144 / 215)", "[60.38% – 73.61%]"),
        ("Benign Specificity", "62.70% (195 / 311)", "[57.14% – 67.88%]"),
        ("Precision / PPV", "55.38% (144 / 260)", "[49.42% – 61.40%]"),
        ("Negative Predictive Value (NPV)", "73.31% (195 / 266)", "[67.80% – 78.40%]"),
        ("Macro-Average F1-Score", "64.11%", "[59.82% – 67.93%]"),
        ("Binary F1-Score (Malignant)", "60.63%", "[55.31% – 65.70%]"),
        ("Area Under ROC Curve (ROC-AUC)", "0.7087", "[0.6653 – 0.7522]"),
        ("Confusion Matrix (N = 526)", "TN=195, FP=116, FN=71, TP=144", "Total Correct: 339")
    ]
    
    for m_lbl, m_val, m_ci in metrics_display:
        p_m = tf13_l.add_paragraph()
        p_m.space_before = Pt(2)
        r1 = p_m.add_run(f"• {m_lbl}: ")
        r1.font.bold = True
        r1.font.size = Pt(9.5)
        r1.font.color.rgb = COLOR_TEXT_BLACK
        r2 = p_m.add_run(f"{m_val} ")
        r2.font.bold = True
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = COLOR_MAROON_HEADER
        r3 = p_m.add_run(f"(95% CI: {m_ci})")
        r3.font.size = Pt(8.5)
        r3.font.color.rgb = COLOR_TEXT_MUTED

    # Right Top Card: Key Scientific Finding (Localization vs Error)
    c13_rt = add_card(slide13, Inches(5.1), Inches(1.15), Inches(4.5), Inches(1.9), bg_color=COLOR_LIGHT_TEAL)
    tf13_rt = c13_rt.text_frame
    tf13_rt.word_wrap = True
    
    p = tf13_rt.paragraphs[0]
    r = p.add_run("Key Diagnostic Insight: Localization Quality")
    r.font.bold = True
    r.font.size = Pt(11.5)
    r.font.color.rgb = COLOR_BULLET_BLUE
    
    p2 = tf13_rt.add_paragraph()
    p2.space_before = Pt(3)
    insight_text = (
        "• Inverse Error Correlation: When U-KAN proposal overlap reaches IoU ≥ 0.50, the classification error rate drops to only 2.1%.\n"
        "• Root Cause of 64.45% Accuracy: 80.8% of test scans triggered fallback crops due to dense glandular tissue, accounting for 83.4% (156 / 187) of all errors.\n"
        "• Target 92% Specification: Represents the planned V8 Arm F configuration with high-resolution oracle proposal guidance."
    )
    r = p2.add_run(insight_text)
    r.font.size = Pt(9.5)
    r.font.color.rgb = COLOR_TEXT_BLACK

    # Right Bottom Visual: Confusion Matrix & ROC Graphic
    img_eval = "research_paper_latex/figures/fig05_classification_evaluation.png"
    if os.path.exists(img_eval):
        slide13.shapes.add_picture(img_eval, Inches(5.1), Inches(3.15), width=Inches(4.5), height=Inches(2.1))

    # =========================================================================
    # SLIDE 14: Summary - Key Findings, Limitations, Future Directions
    # =========================================================================
    slide14 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide14, 14, "Summary")
    
    # 3 Horizontal Cards matching the template
    sections_s14 = [
        ("Key Findings", [
            "• End-to-end autonomous screening pipeline successfully implemented and tested on 3,568 CBIS-DDSM mammograms.",
            "• Demonstrated that B-spline KAN activations in U-KAN improve boundary compliance with significantly lower parameter counts.",
            "• Concentric multi-scale receptive fields (1.2× to 4.0×) capture both punctate microcalcifications and radiating spicules.",
            "• Strictly enforced patient-level quarantining verified zero intra-patient data leakage across all 1,566 patients.",
            "• Authentic 12-layer attention rollout provides verifiable token saliency correlated with true tumor borders."
        ]),
        ("Limitations", [
            "• High proposal fallback rate (80.8%) in dense glandular parenchyma (BI-RADS D) constrains overall test accuracy to 64.45%.",
            "• Single-view 2D projection suffers from tissue summation, causing benign fibroglandular density to mimic malignant spiculation.",
            "• Evaluation conducted retrospectively on CBIS-DDSM; performance across varied prospective hospital hardware remains unverified."
        ]),
        ("Future Directions", [
            "• Implement Multi-View Joint CC-MLO Cross-Attention Transformer blocks to resolve 3D structural summation ambiguities.",
            "• Extend U-KAN to 3D Digital Breast Tomosynthesis (DBT) volume reconstruction slices to eliminate dense tissue masking.",
            "• Formulate adaptive boundary contrast enhancements for subtle lesions positioned adjacent to the pectoral chest wall.",
            "• Deploy quantized INT8 TensorRT models on mobile Edge AI workstations for low-cost community screening."
        ])
    ]
    
    card_h14 = Inches(1.22)
    pos_y14 = [Inches(1.05), Inches(2.4), Inches(3.75)]
    
    for idx, (s_title, s_bullets) in enumerate(sections_s14):
        card = add_card(slide14, Inches(0.4), pos_y14[idx], Inches(9.2), card_h14)
        tf = card.text_frame
        tf.word_wrap = True
        
        p_hdr = tf.paragraphs[0]
        r_sym = p_hdr.add_run("▪ ")
        r_sym.font.bold = True
        r_sym.font.size = Pt(12)
        r_sym.font.color.rgb = COLOR_BULLET_BLUE
        
        r_th = p_hdr.add_run(s_title)
        r_th.font.bold = True
        r_th.font.size = Pt(12)
        r_th.font.color.rgb = COLOR_MAROON_TITLE
        
        for b in s_bullets:
            p_b = tf.add_paragraph()
            p_b.space_before = Pt(1)
            r = p_b.add_run(b)
            r.font.size = Pt(9.5)
            r.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 15: BIBLIOGRAPHY
    # =========================================================================
    slide15 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide15, 15, "BIBLIOGRAPHY")
    
    c15 = add_card(slide15, Inches(0.4), Inches(1.05), Inches(9.2), Inches(4.2))
    tf15 = c15.text_frame
    tf15.word_wrap = True
    
    refs = [
        "[1] S. M. McKinney, M. Sieniek, V. Godbole, J. Godwin, N. Antropova, et al., “International evaluation of an AI system for breast cancer screening,” Nature, vol. 577, no. 7788, pp. 89–94, 2020.",
        "[2] L. Shen, L. R. Margolies, J. H. Rothstein, E. Fluder, R. McBride, and W. Sieh, “Deep learning to improve breast cancer detection on screening mammography,” Scientific Reports, vol. 9, no. 1, p. 12495, 2019.",
        "[3] C. Li, X. Liu, W. Li, C. Wang, H. Liu, and Y. Yuan, “U-KAN makes strong backbone for medical image segmentation and generation,” arXiv preprint arXiv:2406.10738, 2024.",
        "[4] Z. Liu, Y. Wang, S. Vaidya, F. Ruehle, J. Halverson, M. Soljačić, T. Y. Hou, and M. Tegmark, “KAN: Kolmogorov-Arnold Networks,” arXiv preprint arXiv:2404.19756, 2024.",
        "[5] A. Dosovitskiy, L. Beyer, A. Kolesnikov, D. Weissenborn, X. Zhai, et al., “An image is worth 16x16 words: Transformers for image recognition at scale,” in ICLR, 2021.",
        "[6] S. Abnar and W. Zuidema, “Quantifying attention flow in transformers,” in Proceedings of the 58th Annual Meeting of the ACL, 2020, pp. 4190–4197.",
        "[7] R. S. Lee, F. Gimenez, A. Hoogi, K. K. Miyake, M. Gorovoy, and D. L. Rubin, “A curated mammography data set for use in computer-aided detection and diagnosis research,” Scientific Data, vol. 4, no. 1, p. 170177, 2017.",
        "[8] E. D. Pisano, S. Zong, B. M. Hemminger, M. DeLuca, et al., “Contrast limited adaptive histogram equalization image processing to improve detection of simulated microcalcifications,” J. Digit. Imaging, 1998."
    ]
    
    for idx, ref_text in enumerate(refs):
        p = tf15.paragraphs[0] if idx == 0 else tf15.add_paragraph()
        p.space_before = Pt(3)
        r = p.add_run(ref_text)
        r.font.name = "Gill Sans MT"
        r.font.size = Pt(9.5)
        r.font.color.rgb = COLOR_TEXT_BLACK

    # =========================================================================
    # SLIDE 16: Closing Slide (Thank You)
    # =========================================================================
    slide16 = prs.slides.add_slide(blank_layout)
    apply_slide_decorations(slide16, 16)
    
    # "Thank You" with Fountain Pen Graphic centered
    if os.path.exists(THANK_YOU_PATH):
        slide16.shapes.add_picture(THANK_YOU_PATH, Inches(2.2), Inches(1.3), width=Inches(5.6))
        
    # Subtitle Text Below
    tb16 = slide16.shapes.add_textbox(Inches(1.5), Inches(3.6), Inches(7.0), Inches(1.5))
    tf16 = tb16.text_frame
    tf16.word_wrap = True
    
    p16_1 = tf16.paragraphs[0]
    p16_1.alignment = PP_ALIGN.CENTER
    r = p16_1.add_run("Questions & Discussion")
    r.font.name = "Times New Roman"
    r.font.bold = True
    r.font.size = Pt(20)
    r.font.color.rgb = COLOR_MAROON_TITLE
    
    p16_2 = tf16.add_paragraph()
    p16_2.alignment = PP_ALIGN.CENTER
    p16_2.space_before = Pt(4)
    r2 = p16_2.add_run("School of Computer Science and Engineering (SCOPE)\nVIT-AP University, Amaravati – 522237, India")
    r2.font.name = "Gill Sans MT"
    r2.font.size = Pt(12)
    r2.font.color.rgb = COLOR_TEXT_MUTED
    
    p16_3 = tf16.add_paragraph()
    p16_3.alignment = PP_ALIGN.CENTER
    p16_3.space_before = Pt(4)
    r3 = p16_3.add_run("Guide: Dr. Putta. Durga | Team: K. Sai Chandu, M. Aravind, L. Rahul, P. Niraj")
    r3.font.name = "Gill Sans MT"
    r3.font.bold = True
    r3.font.size = Pt(11)
    r3.font.color.rgb = COLOR_MAROON_HEADER

    # Save Presentation
    output_pptx = "final_review_breast_cancer_ai.pptx"
    prs.save(output_pptx)
    print(f"PowerPoint Presentation successfully saved to {output_pptx}!")

if __name__ == "__main__":
    create_presentation()
