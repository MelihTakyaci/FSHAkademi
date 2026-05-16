"""
Generate EWS Presentation as .pptx (12 slides, 16:9, no overflow).
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────
NAVY = RGBColor(0x0D, 0x1B, 0x2A)
NAVY_MID = RGBColor(0x1B, 0x28, 0x38)
SLATE = RGBColor(0x41, 0x5A, 0x77)
SLATE_LIGHT = RGBColor(0x77, 0x8D, 0xA9)
TEAL = RGBColor(0x00, 0xB4, 0xD8)
EMERALD = RGBColor(0x2E, 0xC4, 0xB6)
CORAL = RGBColor(0xE6, 0x39, 0x46)
GOLD = RGBColor(0xF4, 0xA2, 0x61)
WHITE = RGBColor(0xE0, 0xE1, 0xDD)
WHITE_BRIGHT = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x8D, 0x99, 0xAE)

SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

prs = Presentation()
prs.slide_width = SLIDE_WIDTH
prs.slide_height = SLIDE_HEIGHT

blank_layout = prs.slide_layouts[6]  # Blank


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text_box(slide, left, top, width, height, text, font_size=24,
                 bold=False, color=WHITE_BRIGHT, align=PP_ALIGN.LEFT,
                 font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox


def add_multiline(slide, left, top, width, height, lines, font_size=20,
                  color=WHITE, bullet=False, spacing=1.3, bold_lines=None):
    """Add multi-line text box. lines is list of strings."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    if bold_lines is None:
        bold_lines = []
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = Pt(font_size * spacing * 0.4)
        if i in bold_lines:
            p.font.bold = True
        if bullet:
            p.level = 0
            p.bullet = True
    return txBox


def add_accent_line(slide, left, top, width=Inches(0.7)):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, left, top, width, Pt(4)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = TEAL
    shape.line.fill.background()
    return shape


def add_table(slide, left, top, width, height, rows, cols, data, col_widths=None):
    """data is list of lists (header + rows). Returns table shape."""
    tbl_shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    tbl = tbl_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = w

    for row_idx in range(rows):
        for col_idx in range(cols):
            cell = tbl.cell(row_idx, col_idx)
            cell.text = str(data[row_idx][col_idx])
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Segoe UI"

            if row_idx == 0:
                p.font.size = Pt(12)
                p.font.bold = True
                p.font.color.rgb = TEAL
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0x12, 0x22, 0x35)
            else:
                p.font.size = Pt(13)
                p.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY_MID if row_idx % 2 == 0 else NAVY

            p.alignment = PP_ALIGN.CENTER if col_idx > 0 else PP_ALIGN.LEFT

    return tbl_shape


def add_metric_box(slide, left, top, value, label, color=TEAL):
    width = Inches(2.4)
    height = Inches(1.5)
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x14, 0x20, 0x30)
    shape.line.color.rgb = RGBColor(0x25, 0x35, 0x50)
    shape.line.width = Pt(1)

    # Value
    txBox = slide.shapes.add_textbox(left, top + Inches(0.2), width, Inches(0.8))
    tf = txBox.text_frame
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.text = value
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = color
    p.font.name = "Segoe UI"
    p.alignment = PP_ALIGN.CENTER

    # Label
    txBox2 = slide.shapes.add_textbox(left, top + Inches(0.9), width, Inches(0.5))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = label
    p2.font.size = Pt(11)
    p2.font.color.rgb = MUTED
    p2.font.name = "Segoe UI"
    p2.alignment = PP_ALIGN.CENTER


# ═══════════════════════════════════════════════════════════════════
# SLIDE 1: Title
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(1.5), Inches(1.2), Inches(10), Inches(0.5),
             "FSH AKADEMi  |  MACHINE LEARNING  |  LEARNING ANALYTICS",
             font_size=13, color=MUTED)

add_text_box(slide, Inches(1.5), Inches(2.0), Inches(10.5), Inches(1.8),
             "Early Warning System\nfor Student Success",
             font_size=44, bold=True, color=WHITE_BRIGHT)

add_text_box(slide, Inches(1.5), Inches(3.8), Inches(10), Inches(0.6),
             "A 30-Day Predictive Approach to Proactive Intervention",
             font_size=22, color=SLATE_LIGHT)

# Metrics
add_metric_box(slide, Inches(1.5), Inches(5.0), "0.858", "ROC-AUC", TEAL)
add_metric_box(slide, Inches(4.2), Inches(5.0), "81.7%", "RECALL", EMERALD)
add_metric_box(slide, Inches(6.9), Inches(5.0), "Day 30", "DETECTION", GOLD)

add_text_box(slide, Inches(1.5), Inches(6.8), Inches(10), Inches(0.4),
             "OULAD Dataset  •  32,593 Enrollments  •  71 Engineered Features  •  XGBoost Champion",
             font_size=13, color=MUTED)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 2: Problem Statement
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "The Crisis of Late Detection", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

bullets = [
    "Traditional academic alerts trigger at mid-term (Day 150+) —\n"
    "by then, 70% of eventual withdrawals have already occurred.",
    "52.8% of all enrollments end in Withdrawal or Failure —\n"
    "over half the student cohort requires support.",
    "Each non-completing student represents lost tuition revenue,\n"
    "wasted instructional resources, and personal setback.",
    "Digital platforms generate behavioral signals from Day 1 —\n"
    "can we reliably detect risk within 30 days?",
]
add_multiline(slide, Inches(0.8), Inches(1.6), Inches(7.5), Inches(4.8),
              bullets, font_size=21, color=WHITE, bullet=True)

# Right side metrics
add_metric_box(slide, Inches(9.5), Inches(2.0), "Day 150+", "STATUS QUO", CORAL)
add_metric_box(slide, Inches(9.5), Inches(3.8), "Day 30", "OUR TARGET", EMERALD)
add_metric_box(slide, Inches(9.5), Inches(5.6), "5x", "EARLIER", GOLD)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 3: Data Infrastructure
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Data Infrastructure", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Left: OULAD scale
add_text_box(slide, Inches(0.8), Inches(1.6), Inches(4), Inches(0.5),
             "OULAD at Scale", font_size=18, bold=True, color=TEAL)

data = [
    ["Table", "Rows", "Signal Type"],
    ["student_vle", "10,655,280", "Daily clickstream"],
    ["student_assessment", "173,912", "Score trajectories"],
    ["student_info", "32,593", "Demographics"],
    ["student_registration", "32,593", "Enrollment timing"],
    ["vle", "6,364", "Resource metadata"],
    ["assessments", "206", "Assessment structure"],
    ["courses", "22", "Module definitions"],
]
add_table(slide, Inches(0.8), Inches(2.1), Inches(5.8), Inches(3.2),
          8, 3, data,
          col_widths=[Inches(2.2), Inches(1.6), Inches(2.0)])

# Right: ADRs
add_text_box(slide, Inches(7.2), Inches(1.6), Inches(5.5), Inches(0.5),
             "Architectural Decisions", font_size=18, bold=True, color=TEAL)

adr_data = [
    ["ADR", "Decision", "Rationale"],
    ["001", "KMi canonical source", "Creator-maintained, raw CSVs"],
    ["002", "Parquet storage", "93% compression (433→30 MB)"],
    ["003", "Binary target", "At-Risk (52.8%) vs Safe (47.2%)"],
    ["004", "VLE primary signal", "10.6M rows, 100% completeness"],
]
add_table(slide, Inches(7.2), Inches(2.1), Inches(5.5), Inches(2.4),
          5, 3, adr_data,
          col_widths=[Inches(0.7), Inches(2.3), Inches(2.5)])

add_text_box(slide, Inches(7.2), Inches(5.0), Inches(5.5), Inches(1.5),
             "4 sources evaluated → all byte-identical.\n"
             "Single-source pipeline eliminates provenance ambiguity.\n"
             "Strict type casting: nullable Int16, Float32, category.",
             font_size=16, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 4: 30-Day Constraint
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "The 30-Day Constraint", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

bullets = [
    "Day 30 balances timeliness (early enough to intervene)\n"
    "with signal density (enough behavior observed).",
    "Students still have 240+ days remaining —\n"
    "intervention is maximally effective at this stage.",
    "Strict temporal filter: date ≤ 30 on ALL feature joins.\n"
    "No future data leakage — zero assessment/VLE data beyond Day 30.",
]
add_multiline(slide, Inches(0.8), Inches(1.6), Inches(6.5), Inches(4.0),
              bullets, font_size=21, color=WHITE, bullet=True)

# Literature comparison
add_text_box(slide, Inches(7.8), Inches(1.6), Inches(5), Inches(0.5),
             "Literature Benchmarks (AUC)", font_size=18, bold=True, color=TEAL)

lit_data = [
    ["Study", "Timeframe", "AUC"],
    ["CatBoost (Digitus 2024)", "Week 4", "0.750"],
    ["GBM (2023)", "Week 2", "0.789"],
    ["LSTM (Hassan 2019)", "Week 5", "~0.80"],
    ["This Work (FSH)", "Day 30", "0.858"],
]
add_table(slide, Inches(7.8), Inches(2.1), Inches(4.7), Inches(2.5),
          5, 3, lit_data,
          col_widths=[Inches(2.2), Inches(1.2), Inches(1.3)])

add_text_box(slide, Inches(7.8), Inches(4.9), Inches(4.7), Inches(1.5),
             "+7–11 AUC points above comparable\n"
             "early-window OULAD studies.\n\n"
             "Advantage: richer feature engineering (71 vs\n"
             "10–20 features) + Bayesian optimization.",
             font_size=16, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 5: Feature Engineering
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Feature Engineering", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(10), Inches(0.5),
             "71 features from 3 signal families — strict Day 0–30 boundary, no leakage.",
             font_size=18, color=SLATE_LIGHT)

feat_data = [
    ["Signal Family", "Count", "Key Features"],
    ["Temporal VLE", "38", "Total clicks, sessions, weekly slope, entropy, pre-course"],
    ["Assessment Trajectory", "17", "Mean score, submission delta, late ratio, TMA/CMA"],
    ["Demographic Baseline", "16", "IMD band (ordinal), education, region (one-hot), age"],
]
add_table(slide, Inches(0.8), Inches(2.0), Inches(11.5), Inches(2.0),
          4, 3, feat_data,
          col_widths=[Inches(2.5), Inches(1.2), Inches(7.8)])

bullets = [
    "Engagement Momentum: OLS trend slope across Week 0–5 click counts.",
    "Activity Diversity: Shannon entropy across 20 VLE resource types.",
    "Zero-Inflation: 11.5% had zero VLE activity — treated as meaningful signal, not missing.",
    "Anti-Leakage: final_result column excluded; no outcome-derived variables.",
]
add_multiline(slide, Inches(0.8), Inches(4.3), Inches(11.5), Inches(3.0),
              bullets, font_size=20, color=WHITE, bullet=True)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 6: Grand Model Arena
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Grand Model Arena", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(11), Inches(0.4),
             "8 classifiers × 4 algorithmic families — 80/20 stratified split, StandardScaler for non-tree models.",
             font_size=16, color=SLATE_LIGHT)

arena_data = [
    ["Rank", "Model", "Family", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC"],
    ["1", "Random Forest", "Tree Ensemble", "0.7669", "0.7855", "0.7694", "0.7774", "0.8533"],
    ["2", "XGBoost", "Gradient Boosting", "0.7662", "0.7965", "0.7484", "0.7717", "0.8523"],
    ["3", "LightGBM", "Gradient Boosting", "0.7656", "0.7983", "0.7440", "0.7702", "0.8477"],
    ["4", "SVM (RBF)", "Support Vector", "0.7601", "0.7772", "0.7620", "0.7695", "0.8412"],
    ["5", "Logistic Regression", "Linear", "0.7458", "0.7531", "0.7668", "0.7599", "0.8198"],
    ["6", "MLP Neural Net", "Neural Network", "0.7467", "0.7608", "0.7538", "0.7573", "0.8186"],
    ["7", "KNN", "Distance-Based", "0.7265", "0.7383", "0.7344", "0.7363", "0.7929"],
    ["8", "Gaussian NB", "Probabilistic", "0.6877", "0.7609", "0.5878", "0.6633", "0.7538"],
]
add_table(slide, Inches(0.5), Inches(1.9), Inches(12.3), Inches(4.2),
          9, 8, arena_data,
          col_widths=[Inches(0.6), Inches(2.2), Inches(2.0), Inches(1.2),
                      Inches(1.3), Inches(1.1), Inches(1.1), Inches(1.3)])

add_text_box(slide, Inches(0.8), Inches(6.4), Inches(11), Inches(0.5),
             "Tree ensembles dominate (+10 AUC points vs KNN/NB). XGBoost selected for optimization due to superior regularization control.",
             font_size=16, color=GOLD)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 7: Why Tree Ensembles
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Why Tree Ensembles Won", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Three columns
col_titles = ["Feature Heterogeneity", "Non-Linear Interactions", "Zero-Inflated Distributions"]
col_texts = [
    "71 features mixing ordinal (0–9),\nbinary, counts (0–10K+), and\nratios. Trees split natively on\nraw values — no scaling loss.",
    "At-risk signal is conjunctive:\nzero VLE AND late submissions\nAND low IMD. Trees capture\nhigh-order interactions natively.",
    "11.5% zero-activity students.\nStandardScaler dilutes this\nmass-at-zero. A single tree split\nisolates the disengaged cohort.",
]

for i in range(3):
    x = Inches(0.8 + i * 4.1)
    # Box background
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, Inches(1.6), Inches(3.8), Inches(3.2)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x14, 0x20, 0x30)
    shape.line.color.rgb = RGBColor(0x25, 0x35, 0x50)
    shape.line.width = Pt(1)

    add_text_box(slide, x + Inches(0.2), Inches(1.8), Inches(3.4), Inches(0.5),
                 col_titles[i], font_size=16, bold=True, color=TEAL)
    add_text_box(slide, x + Inches(0.2), Inches(2.4), Inches(3.4), Inches(2.2),
                 col_texts[i], font_size=17, color=WHITE)

# Bottom summary
add_text_box(slide, Inches(0.8), Inches(5.2), Inches(11.5), Inches(1.8),
             "AUC by Family:  Tree Ensembles 0.853  |  Kernel (SVM) 0.841  |  "
             "Linear/Neural 0.819  |  Distance/Prob. 0.773\n\n"
             "Conclusion: Feature structure inherently favors partition-based learners over "
             "distance-based or linear separators.",
             font_size=18, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 8: Optimization Strategy
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Optimization Strategy", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Left: Optuna details
add_text_box(slide, Inches(0.8), Inches(1.6), Inches(5.5), Inches(0.5),
             "Optuna Bayesian Search (TPE)", font_size=18, bold=True, color=TEAL)

bullets = [
    "80 trials per model — TPE sampler for intelligent exploration",
    "5-Fold Stratified CV — class balance preserved in all folds",
    "ROC-AUC objective — threshold-independent metric",
    "2000 max estimators + early stopping (50 rounds patience)",
]
add_multiline(slide, Inches(0.8), Inches(2.1), Inches(5.8), Inches(2.8),
              bullets, font_size=19, color=WHITE, bullet=True)

# Right: Regularization table
add_text_box(slide, Inches(7.2), Inches(1.6), Inches(5.5), Inches(0.5),
             "Multi-Layer Regularization (XGBoost)", font_size=18, bold=True, color=TEAL)

reg_data = [
    ["Layer", "Mechanism", "Optimized Value"],
    ["1", "Learning Rate", "0.011 (conservative)"],
    ["2", "Gamma (min split loss)", "4.60 (aggressive pruning)"],
    ["3", "L2 Regularization", "3.92 (weight penalty)"],
    ["4", "Stochastic Sampling", "65% rows / 71% cols"],
]
add_table(slide, Inches(7.2), Inches(2.1), Inches(5.3), Inches(2.4),
          5, 3, reg_data,
          col_widths=[Inches(0.8), Inches(2.2), Inches(2.3)])

# Bottom: Generalization
add_metric_box(slide, Inches(1.5), Inches(5.4), "0.035", "XGB AUC GAP", EMERALD)
add_metric_box(slide, Inches(4.2), Inches(5.4), "HEALTHY", "XGB STATUS", EMERALD)
add_metric_box(slide, Inches(7.5), Inches(5.4), "0.055", "LGB AUC GAP", GOLD)
add_metric_box(slide, Inches(10.2), Inches(5.4), "WARNING", "LGB STATUS", CORAL)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 9: Threshold Calibration
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Threshold Calibration", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Left: Rationale
add_text_box(slide, Inches(0.8), Inches(1.6), Inches(6), Inches(0.5),
             "Asymmetric Cost Structure", font_size=18, bold=True, color=TEAL)

bullets = [
    "False Negative (missed at-risk student) → Irreversible.\n"
    "Student withdraws without intervention. Lost tuition + personal setback.",
    "False Positive (unnecessary alert) → Low harm.\n"
    "Student receives proactive outreach. May reinforce engagement.",
    "EWS demands Recall-maximization — catch every at-risk student,\n"
    "accept moderate over-flagging as acceptable institutional cost.",
]
add_multiline(slide, Inches(0.8), Inches(2.1), Inches(6.2), Inches(3.5),
              bullets, font_size=18, color=WHITE, bullet=True)

# Right: Shift visual
add_text_box(slide, Inches(7.8), Inches(1.6), Inches(5), Inches(0.5),
             "The Threshold Shift", font_size=18, bold=True, color=TEAL)

# From
add_text_box(slide, Inches(8.0), Inches(2.3), Inches(1.8), Inches(1.0),
             "0.500", font_size=36, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(8.0), Inches(3.0), Inches(1.8), Inches(0.4),
             "Default", font_size=13, color=MUTED, align=PP_ALIGN.CENTER)

# Arrow
add_text_box(slide, Inches(9.9), Inches(2.3), Inches(1.0), Inches(1.0),
             "→", font_size=40, bold=True, color=TEAL, align=PP_ALIGN.CENTER)

# To
add_text_box(slide, Inches(11.0), Inches(2.3), Inches(1.8), Inches(1.0),
             "0.410", font_size=36, bold=True, color=TEAL, align=PP_ALIGN.CENTER)
add_text_box(slide, Inches(11.0), Inches(3.0), Inches(1.8), Inches(0.4),
             "Optimized", font_size=13, color=TEAL, align=PP_ALIGN.CENTER)

# Impact table
impact_data = [
    ["Metric", "Before", "After", "Delta"],
    ["Recall", "0.7484", "0.8175", "+6.9pp"],
    ["F1-Score", "0.7717", "0.7845", "+1.3pp"],
    ["Precision", "0.7965", "0.7540", "−4.3pp"],
    ["ROC-AUC", "0.8523", "0.8583", "+0.6pp"],
]
add_table(slide, Inches(7.8), Inches(3.7), Inches(4.8), Inches(2.5),
          5, 4, impact_data,
          col_widths=[Inches(1.3), Inches(1.1), Inches(1.1), Inches(1.3)])

add_text_box(slide, Inches(0.8), Inches(6.2), Inches(11.5), Inches(0.8),
             "Result: +1,190 additional at-risk students correctly identified per cohort (6.9pp × 17,208 at-risk).",
             font_size=18, bold=True, color=EMERALD)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 10: Final Results
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Final Results", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

add_text_box(slide, Inches(0.8), Inches(1.35), Inches(11), Inches(0.4),
             "Held-out test set (6,519 samples) — never seen during training or threshold calibration.",
             font_size=16, color=SLATE_LIGHT)

results_data = [
    ["Configuration", "Threshold", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC", "AUC Gap"],
    ["XGBoost (Baseline)", "0.500", "0.7662", "0.7965", "0.7484", "0.7717", "0.8523", "—"],
    ["XGBoost (Tuned) ★", "0.410", "0.7628", "0.7540", "0.8175", "0.7845", "0.8583", "0.035"],
    ["LightGBM (Baseline)", "0.500", "0.7656", "0.7983", "0.7440", "0.7702", "0.8477", "—"],
    ["LightGBM (Tuned)", "0.385", "0.7563", "0.7379", "0.8350", "0.7834", "0.8580", "0.055"],
]
add_table(slide, Inches(0.5), Inches(1.8), Inches(12.3), Inches(2.6),
          5, 8, results_data,
          col_widths=[Inches(2.5), Inches(1.2), Inches(1.2), Inches(1.3),
                      Inches(1.1), Inches(1.3), Inches(1.3), Inches(1.2)])

# Champion metrics
add_metric_box(slide, Inches(0.8), Inches(4.8), "0.858", "ROC-AUC", TEAL)
add_metric_box(slide, Inches(3.5), Inches(4.8), "0.785", "F1-SCORE", GOLD)
add_metric_box(slide, Inches(6.2), Inches(4.8), "81.7%", "RECALL", EMERALD)
add_metric_box(slide, Inches(8.9), Inches(4.8), "0.035", "AUC GAP", EMERALD)

add_text_box(slide, Inches(0.8), Inches(6.6), Inches(11.5), Inches(0.6),
             "★ XGBoost declared champion: comparable AUC to LightGBM with 2x tighter generalization gap (0.035 vs 0.055).",
             font_size=17, color=GOLD)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 11: Explainability & Ethics
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Explainability & Ethics", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Left: SHAP
add_text_box(slide, Inches(0.8), Inches(1.6), Inches(5.5), Inches(0.5),
             "SHAP Integration (Planned)", font_size=18, bold=True, color=TEAL)

bullets_left = [
    "Global: Which features drive predictions across the cohort?",
    "Local: Per-student explanations for academic advisors.",
    "Actionable: \"Flagged because VLE activity dropped 80%\n"
    "in Week 3 and no assessments were submitted.\"",
]
add_multiline(slide, Inches(0.8), Inches(2.1), Inches(5.8), Inches(3.0),
              bullets_left, font_size=20, color=WHITE, bullet=True)

# Right: Ethics
add_text_box(slide, Inches(7.2), Inches(1.6), Inches(5.5), Inches(0.5),
             "Fairness Considerations", font_size=18, bold=True, color=TEAL)

bullets_right = [
    "Demographic parity: monitor prediction rates across\ngender, IMD band, and disability status.",
    "Equalized odds: ensure recall does not systematically\ndiffer across protected groups.",
    "Intervention equity: support resources distributed\nproportionally to predicted risk level.",
]
add_multiline(slide, Inches(7.2), Inches(2.1), Inches(5.5), Inches(3.0),
              bullets_right, font_size=20, color=WHITE, bullet=True)

add_text_box(slide, Inches(0.8), Inches(5.5), Inches(11.5), Inches(1.2),
             "Explainability builds institutional trust — advisors act on predictions they understand.\n"
             "Deployment must audit for disparate impact across protected demographic attributes.",
             font_size=19, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════════
# SLIDE 12: Conclusion & Strategic ROI
# ═══════════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text_box(slide, Inches(0.8), Inches(0.5), Inches(9), Inches(0.8),
             "Conclusion & Strategic Impact", font_size=34, bold=True)
add_accent_line(slide, Inches(0.8), Inches(1.15))

# Left: Achievements
add_text_box(slide, Inches(0.8), Inches(1.6), Inches(5.8), Inches(0.5),
             "What We Delivered", font_size=18, bold=True, color=TEAL)

bullets_l = [
    "5x earlier detection — Day 30 vs. traditional Day 150+\n"
    "mid-term alerts (120 additional days for intervention).",
    "State-of-the-art AUC (0.858) — exceeds published\n"
    "OULAD benchmarks by +7–11 points.",
    "82% Recall — 4 in 5 at-risk students identified before\n"
    "disengagement becomes irreversible.",
    "Production-ready — verified generalization (gap 0.035),\n"
    "anti-leakage, documented ADR architecture.",
]
add_multiline(slide, Inches(0.8), Inches(2.1), Inches(6.0), Inches(4.5),
              bullets_l, font_size=19, color=WHITE, bullet=True)

# Right: Roadmap
add_text_box(slide, Inches(7.5), Inches(1.6), Inches(5), Inches(0.5),
             "Strategic Roadmap", font_size=18, bold=True, color=TEAL)

roadmap_data = [
    ["Phase", "Initiative"],
    ["Next", "SHAP explainability for advisor dashboards"],
    ["Q3 2026", "Multi-window validation (Day 14, 45, 60)"],
    ["Q4 2026", "CRM integration — automated alerts"],
    ["2027", "Temporal holdout (train 2013 → test 2014B)"],
]
add_table(slide, Inches(7.5), Inches(2.1), Inches(5.0), Inches(2.5),
          5, 2, roadmap_data,
          col_widths=[Inches(1.3), Inches(3.7)])

add_text_box(slide, Inches(7.5), Inches(5.0), Inches(5.0), Inches(1.5),
             "Vision: Every at-risk student receives\n"
             "personalized support within their first\n"
             "month — before the point of no return.",
             font_size=19, bold=True, color=EMERALD)

add_text_box(slide, Inches(0.8), Inches(6.9), Inches(11.5), Inches(0.4),
             "FSH Akademi  |  Early Warning System Research  |  2026",
             font_size=13, color=MUTED, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────────────────────
# Save
# ─────────────────────────────────────────────────────────────
out_path = Path("/Users/melihtakyaci/FSHAkademi/docs/EWS_Presentation.pptx")
prs.save(str(out_path))
print(f"Presentation saved: {out_path}")
print(f"Slides: {len(prs.slides)}")
print(f"Dimensions: 13.33\" × 7.5\" (16:9 Widescreen)")
