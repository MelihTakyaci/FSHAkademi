"""
EWS Sunum — Türkçe, grafiklerle (12 slayt, 16:9, taşma yok).
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# Sabitler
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

CHARTS = Path("/Users/melihtakyaci/FSHAkademi/docs/charts")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

blank_layout = prs.slide_layouts[6]


def set_slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, left, top, width, height, text, size=24,
             bold=False, color=WHITE_BRIGHT, align=PP_ALIGN.LEFT):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = "Segoe UI"
    p.alignment = align
    return txBox


def add_bullets(slide, left, top, width, height, lines, size=21, color=WHITE):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = Pt(size * 0.6)
        p.bullet = True
    return txBox


def accent_line(slide, left, top):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, Inches(0.7), Pt(4))
    shape.fill.solid()
    shape.fill.fore_color.rgb = TEAL
    shape.line.fill.background()


def metric_box(slide, left, top, value, label, color=TEAL):
    w, h = Inches(2.4), Inches(1.5)
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x14, 0x20, 0x30)
    shape.line.color.rgb = RGBColor(0x25, 0x35, 0x50)
    shape.line.width = Pt(1)
    add_text(slide, left, top + Inches(0.2), w, Inches(0.8),
             value, size=30, bold=True, color=color, align=PP_ALIGN.CENTER)
    add_text(slide, left, top + Inches(0.95), w, Inches(0.4),
             label, size=11, color=MUTED, align=PP_ALIGN.CENTER)


def add_table(slide, left, top, width, height, data, col_widths=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    tbl = shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = w
    for r in range(rows):
        for c in range(cols):
            cell = tbl.cell(r, c)
            cell.text = str(data[r][c])
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Segoe UI"
            if r == 0:
                p.font.size = Pt(12)
                p.font.bold = True
                p.font.color.rgb = TEAL
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0x12, 0x22, 0x35)
            else:
                p.font.size = Pt(13)
                p.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY_MID if r % 2 == 0 else NAVY
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
    return shape


# ═══════════════════════════════════════════════════════════════
# SLAYT 1: Kapak
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(1.5), Inches(1.0), Inches(10), Inches(0.5),
         "FSH AKADEMi  |  MAKİNE ÖĞRENMESİ  |  ÖĞRENME ANALİTİĞİ",
         size=13, color=MUTED)
add_text(slide, Inches(1.5), Inches(1.8), Inches(10.5), Inches(1.8),
         "Erken Uyarı Sistemi:\nÖğrenci Başarısı için 30 Günlük\nPrediktif Yaklaşım",
         size=42, bold=True, color=WHITE_BRIGHT)

metric_box(slide, Inches(1.5), Inches(4.6), "0.858", "ROC-AUC", TEAL)
metric_box(slide, Inches(4.2), Inches(4.6), "%81.7", "DUYARLILIK", EMERALD)
metric_box(slide, Inches(6.9), Inches(4.6), "Gün 30", "TESPİT", GOLD)

add_text(slide, Inches(1.5), Inches(6.5), Inches(10), Inches(0.4),
         "OULAD Veri Seti  •  32.593 Kayıt  •  71 Mühendislik Öznitelik  •  XGBoost Şampiyon",
         size=14, color=MUTED)

# ═══════════════════════════════════════════════════════════════
# SLAYT 2: Problem Tanımı
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Geç Tespitin Maliyeti", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_bullets(slide, Inches(0.8), Inches(1.6), Inches(7.5), Inches(4.5), [
    "Geleneksel akademik uyarılar vize döneminde (Gün 150+)\ndevreye girer — o zamana kadar terk oranının %70'i gerçekleşmiştir.",
    "Tüm kayıtların %52,8'i Çekilme veya Başarısızlık ile sonuçlanır\n— öğrenci kitlesinin yarısından fazlası risk altındadır.",
    "Her tamamlanmayan kayıt: kaybedilen harç geliri, boşa giden\nöğretim kaynakları ve bireysel başarısızlık demektir.",
    "Dijital platformlar Gün 1'den itibaren davranışsal sinyal üretir\n— 30 gün içinde riski tespit edebilir miyiz?",
], size=21)

metric_box(slide, Inches(9.5), Inches(2.0), "Gün 150+", "MEVCUT DURUM", CORAL)
metric_box(slide, Inches(9.5), Inches(3.8), "Gün 30", "HEDEFİMİZ", EMERALD)
metric_box(slide, Inches(9.5), Inches(5.6), "5x", "DAHA ERKEN", GOLD)

# ═══════════════════════════════════════════════════════════════
# SLAYT 3: Veri Altyapısı
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Veri Altyapısı", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_text(slide, Inches(0.8), Inches(1.5), Inches(5), Inches(0.5),
         "OULAD Ölçeği", size=18, bold=True, color=TEAL)

data = [
    ["Tablo", "Satır", "Sinyal Türü"],
    ["student_vle", "10.655.280", "Günlük tıklama akışı"],
    ["student_assessment", "173.912", "Not geçmişi"],
    ["student_info", "32.593", "Demografik bilgiler"],
    ["student_registration", "32.593", "Kayıt zamanlaması"],
    ["vle", "6.364", "Kaynak meta verisi"],
    ["assessments", "206", "Değerlendirme yapısı"],
    ["courses", "22", "Modül tanımları"],
]
add_table(slide, Inches(0.8), Inches(2.0), Inches(5.5), Inches(3.2), data,
          col_widths=[Inches(2.1), Inches(1.5), Inches(1.9)])

add_text(slide, Inches(7.0), Inches(1.5), Inches(5.5), Inches(0.5),
         "Mimari Kararlar (ADR)", size=18, bold=True, color=TEAL)

adr = [
    ["ADR", "Karar", "Gerekçe"],
    ["001", "KMi kaynak seçimi", "Üretici tarafından yönetilen"],
    ["002", "Parquet depolama", "%93 sıkıştırma (433→30 MB)"],
    ["003", "İkili hedef değişken", "Risk (%52,8) vs Güvenli (%47,2)"],
    ["004", "VLE birincil sinyal", "10,6M satır, %100 bütünlük"],
]
add_table(slide, Inches(7.0), Inches(2.0), Inches(5.5), Inches(2.5), adr,
          col_widths=[Inches(0.7), Inches(2.2), Inches(2.6)])

add_text(slide, Inches(7.0), Inches(4.8), Inches(5.5), Inches(2.0),
         "• 4 kaynak değerlendirildi → tümü byte-düzeyinde aynı\n"
         "• Tek kaynak pipeline provenance belirsizliğini ortadan kaldırır\n"
         "• Katı tip dönüşümü: nullable Int16, Float32, category",
         size=16, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════
# SLAYT 4: 30 Gün Kısıtı + Literatür Grafiği
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "30 Günlük Kısıt ve Literatür Konumu", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_bullets(slide, Inches(0.8), Inches(1.6), Inches(5.5), Inches(3.0), [
    "Gün 30: müdahale için yeterince erken, sinyal yoğunluğu\niçin yeterince geç — optimal denge noktası.",
    "Öğrencilerin hâlâ 240+ günü var — müdahale\nmaksimum etkiye sahip.",
    "Katı temporal filtre: tüm öznitelik birleştirmelerinde\ntarih ≤ 30 koşulu — gelecek verisi sızıntısı yok.",
], size=20)

# Literature chart
slide.shapes.add_picture(
    str(CHARTS / 'literature_comparison.png'),
    Inches(6.5), Inches(1.4), width=Inches(6.3)
)

# ═══════════════════════════════════════════════════════════════
# SLAYT 5: Öznitelik Mühendisliği
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Öznitelik Mühendisliği", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_text(slide, Inches(0.8), Inches(1.35), Inches(11), Inches(0.4),
         "3 sinyal ailesinden 71 öznitelik — tamamı Gün 0–30 sınırında hesaplanmıştır.",
         size=18, color=SLATE_LIGHT)

feat = [
    ["Sinyal Ailesi", "Sayı", "Temel Öznitelikler"],
    ["Temporal VLE", "38", "Toplam tıklama, oturum, haftalık eğim, entropi, ön-dönem"],
    ["Değerlendirme", "17", "Ortalama not, teslim gecikmesi, geç oranı, TMA/CMA"],
    ["Demografik", "16", "IMD bandı (ordinal), eğitim, bölge (one-hot), yaş"],
]
add_table(slide, Inches(0.8), Inches(1.9), Inches(11.5), Inches(1.8), feat,
          col_widths=[Inches(2.3), Inches(0.8), Inches(8.4)])

add_bullets(slide, Inches(0.8), Inches(4.0), Inches(11.5), Inches(3.0), [
    "Etkileşim Momentumu: Hafta 0–5 tıklama sayıları üzerinden\nOLS regresyon eğimi — düşüş trendi en güçlü risk sinyali.",
    "Aktivite Çeşitliliği: 20 VLE kaynak türü üzerinden Shannon\nentropisi — düşük çeşitlilik pasif tüketimi gösterir.",
    "Sıfır-Şişkinlik: %11,5 sıfır VLE aktivitesi — eksik veri değil,\ntam bağlantısızlık sinyali olarak işlenir.",
    "Sızıntı Önleme: final_result sütunu hariç tutulur;\nhiçbir sonuç-türetilmiş değişken kullanılmaz.",
], size=19)

# ═══════════════════════════════════════════════════════════════
# SLAYT 6: Grand Arena + Grafik
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Model Arenası — 8 Mimari Karşılaştırması", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

# Arena chart (full width)
slide.shapes.add_picture(
    str(CHARTS / 'arena_auc.png'),
    Inches(0.5), Inches(1.5), width=Inches(12.3)
)

add_text(slide, Inches(0.8), Inches(6.6), Inches(11.5), Inches(0.5),
         "Ağaç toplulukları (RF, XGBoost, LightGBM) baskın — KNN/NB'ye göre +10 AUC puan farkı. XGBoost optimizasyon için seçildi.",
         size=16, color=GOLD)

# ═══════════════════════════════════════════════════════════════
# SLAYT 7: Ağaçlar Neden Kazandı?
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Ağaç Toplulukları Neden Kazandı?", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_bullets(slide, Inches(0.8), Inches(1.6), Inches(6.0), Inches(4.5), [
    "Öznitelik Heterojenliği: 71 öznitelik ordinal (0–9), ikili,\nsayım (0–10K+) ve oran karışımı. Ağaçlar ham değerler\nüzerinde doğrudan böler — ölçekleme kayıpsız.",
    "Doğrusal Olmayan Etkileşimler: Risk sinyali birleşiktir:\nsıfır VLE VE geç teslim VE düşük IMD. Ağaçlar yüksek\ndereceli etkileşimleri otomatik yakalar.",
    "Sıfır-Şişkin Dağılımlar: %11,5 sıfır-aktivite öğrenci.\nStandardScaler bu sıfır-kütlesini sulandırır. Tek bir\nağaç bölmesi bağlantısız kohortu doğrudan izole eder.",
], size=20)

# Family AUC comparison on right
add_text(slide, Inches(7.5), Inches(1.6), Inches(5), Inches(0.5),
         "Aile Bazında AUC", size=18, bold=True, color=TEAL)

fam = [
    ["Algoritmik Aile", "Ort. AUC"],
    ["Ağaç Toplulukları", "0.851"],
    ["Çekirdek (SVM)", "0.841"],
    ["Doğrusal / Sinir Ağı", "0.819"],
    ["Uzaklık / Olasılıksal", "0.773"],
]
add_table(slide, Inches(7.5), Inches(2.1), Inches(4.5), Inches(2.2), fam,
          col_widths=[Inches(2.8), Inches(1.7)])

add_text(slide, Inches(7.5), Inches(4.6), Inches(5.0), Inches(2.0),
         "Sonuç: Öznitelik yapısı doğası gereği\nbölme-tabanlı öğrenicileri (karar ağaçları)\nuzaklık-tabanlı veya doğrusal ayırıcılardan\nüstün kılar.",
         size=18, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════
# SLAYT 8: Optimizasyon Stratejisi
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Optimizasyon Stratejisi", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

# Left: Optuna
add_text(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(0.5),
         "Optuna Bayes Araması (TPE)", size=18, bold=True, color=TEAL)

add_bullets(slide, Inches(0.8), Inches(2.0), Inches(5.8), Inches(2.5), [
    "Model başına 80 deneme — TPE örnekleyici ile akıllı keşif",
    "5-Katlı Katmanlı ÇD — tüm katlarda sınıf dengesi korunur",
    "ROC-AUC hedef fonksiyonu — eşikten bağımsız metrik",
    "2000 maks. ağaç + erken durma (50 tur sabır)",
], size=19)

# Right: Regularization
add_text(slide, Inches(7.2), Inches(1.5), Inches(5.5), Inches(0.5),
         "Çok Katmanlı Düzenleme (XGBoost)", size=18, bold=True, color=TEAL)

reg = [
    ["Katman", "Mekanizma", "Optimize Değer"],
    ["1", "Öğrenme Oranı", "0.011 (düşük)"],
    ["2", "Gamma (min bölme kaybı)", "4.60 (agresif budama)"],
    ["3", "L2 Düzenleme", "3.92 (ağırlık cezası)"],
    ["4", "Stokastik Örnekleme", "%65 satır / %71 sütun"],
]
add_table(slide, Inches(7.2), Inches(2.0), Inches(5.3), Inches(2.4), reg,
          col_widths=[Inches(0.8), Inches(2.3), Inches(2.2)])

# Bottom metrics
metric_box(slide, Inches(1.5), Inches(5.2), "0.035", "XGB AUC FARKI", EMERALD)
metric_box(slide, Inches(4.2), Inches(5.2), "SAĞLIKLI", "XGB DURUMU", EMERALD)
metric_box(slide, Inches(7.5), Inches(5.2), "0.055", "LGB AUC FARKI", GOLD)
metric_box(slide, Inches(10.2), Inches(5.2), "UYARI", "LGB DURUMU", CORAL)

# ═══════════════════════════════════════════════════════════════
# SLAYT 9: Eşik Kalibrasyonu + Grafik
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Eşik Kalibrasyonu", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_bullets(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(2.8), [
    "Yanlış Negatif (kaçırılan riskli öğrenci) → Geri dönüşsüz.\nÖğrenci müdahale almadan çekilir.",
    "Yanlış Pozitif (gereksiz uyarı) → Düşük maliyet.\nÖğrenci proaktif destek alır — zarar yok.",
    "EUS asimetrik maliyet yapısı nedeniyle Recall\n(duyarlılık) maksimizasyonu gerektirir.",
], size=19)

# Chart
slide.shapes.add_picture(
    str(CHARTS / 'threshold_tradeoff.png'),
    Inches(6.5), Inches(1.3), width=Inches(6.3)
)

add_text(slide, Inches(0.8), Inches(5.8), Inches(11.5), Inches(1.0),
         "Sonuç: Eşik 0.500 → 0.410 | Recall +6,9 puan | ~1.190 ek riskli öğrenci doğru tespit edildi.",
         size=19, bold=True, color=EMERALD)

# ═══════════════════════════════════════════════════════════════
# SLAYT 10: Nihai Sonuçlar + Grafik
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Nihai Sonuçlar", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

add_text(slide, Inches(0.8), Inches(1.3), Inches(11), Inches(0.4),
         "Ayrılmış test seti (6.519 örnek) — eğitim veya kalibrasyon sırasında hiç görülmedi.",
         size=16, color=SLATE_LIGHT)

results = [
    ["Konfigürasyon", "Eşik", "Accuracy", "Precision", "Recall", "F1", "AUC", "Fark"],
    ["XGBoost (Baseline)", "0.500", "0.7662", "0.7965", "0.7484", "0.7717", "0.8523", "—"],
    ["XGBoost (Optimize) ★", "0.410", "0.7628", "0.7540", "0.8175", "0.7845", "0.8583", "0.035"],
    ["LightGBM (Baseline)", "0.500", "0.7656", "0.7983", "0.7440", "0.7702", "0.8477", "—"],
    ["LightGBM (Optimize)", "0.385", "0.7563", "0.7379", "0.8350", "0.7834", "0.8580", "0.055"],
]
add_table(slide, Inches(0.5), Inches(1.7), Inches(12.3), Inches(2.4), results,
          col_widths=[Inches(2.5), Inches(0.9), Inches(1.2), Inches(1.3),
                      Inches(1.1), Inches(1.0), Inches(1.1), Inches(0.9)])

# Baseline vs Tuned chart
slide.shapes.add_picture(
    str(CHARTS / 'baseline_vs_tuned.png'),
    Inches(0.5), Inches(4.3), width=Inches(6.0)
)

# XGB vs LGB chart
slide.shapes.add_picture(
    str(CHARTS / 'xgb_vs_lgb.png'),
    Inches(6.7), Inches(4.3), width=Inches(6.0)
)

# ═══════════════════════════════════════════════════════════════
# SLAYT 11: Açıklanabilirlik ve Etik
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Açıklanabilirlik ve Etik", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

# Left
add_text(slide, Inches(0.8), Inches(1.5), Inches(5.5), Inches(0.5),
         "SHAP Entegrasyonu (Planlanan)", size=18, bold=True, color=TEAL)

add_bullets(slide, Inches(0.8), Inches(2.0), Inches(5.8), Inches(3.0), [
    "Global: Hangi öznitelikler tüm kohort genelinde\nmodel kararlarını yönlendiriyor?",
    "Lokal: Öğrenci bazlı açıklamalar — \"VLE aktivitesi\nHafta 3'te %80 düştüğü için işaretlendi.\"",
    "Danışman odaklı: Kara kutu skorları yerine\ndoğal dil özetleri ile güven inşası.",
], size=20)

# Right
add_text(slide, Inches(7.2), Inches(1.5), Inches(5.5), Inches(0.5),
         "Adillik Değerlendirmesi", size=18, bold=True, color=TEAL)

add_bullets(slide, Inches(7.2), Inches(2.0), Inches(5.5), Inches(3.0), [
    "Demografik parite: tahmin oranlarını cinsiyet,\nIMD bandı ve engellilik durumuna göre izle.",
    "Eşitlenmiş fırsat: Recall'un korunan gruplarda\nsistematik farklılık göstermediğinden emin ol.",
    "Müdahale eşitliği: destek kaynakları tahmin edilen\nrisk düzeyine orantılı dağıtılmalı.",
], size=20)

add_text(slide, Inches(0.8), Inches(5.5), Inches(11.5), Inches(1.2),
         "Açıklanabilirlik kurumsal güven inşa eder — danışmanlar anladıkları tahminlere göre hareket eder.\n"
         "Dağıtım, korunan demografik özellikler genelinde orantısız etki için denetlenmelidir.",
         size=18, color=SLATE_LIGHT)

# ═══════════════════════════════════════════════════════════════
# SLAYT 12: Sonuç ve Stratejik Etki
# ═══════════════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
set_slide_bg(slide, NAVY)

add_text(slide, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
         "Sonuç ve Stratejik Etki", size=34, bold=True)
accent_line(slide, Inches(0.8), Inches(1.15))

# Left
add_text(slide, Inches(0.8), Inches(1.5), Inches(6.0), Inches(0.5),
         "Sunduklarımız", size=18, bold=True, color=TEAL)

add_bullets(slide, Inches(0.8), Inches(2.0), Inches(6.0), Inches(4.0), [
    "5x daha erken tespit — Gün 30 vs. geleneksel Gün 150+\n(müdahale için 120 ek gün kazanımı).",
    "En yüksek AUC (0.858) — yayınlanmış OULAD\nkıyaslamalarını +7–11 puan aşar.",
    "%82 Duyarlılık — 5 riskli öğrencinin 4'ü bağlantı\nkopmadan önce tespit edilir.",
    "Üretime hazır — doğrulanmış genelleme (fark 0.035),\nsızıntı önleme, belgelenmiş ADR mimarisi.",
], size=19)

# Right
add_text(slide, Inches(7.5), Inches(1.5), Inches(5), Inches(0.5),
         "Stratejik Yol Haritası", size=18, bold=True, color=TEAL)

roadmap = [
    ["Aşama", "Girişim"],
    ["Sonraki", "SHAP açıklanabilirlik paneli"],
    ["2026 Q3", "Çoklu pencere doğrulama (Gün 14, 45, 60)"],
    ["2026 Q4", "CRM entegrasyonu — otomatik uyarılar"],
    ["2027", "Temporal holdout (2013 eğit → 2014B test)"],
]
add_table(slide, Inches(7.5), Inches(2.0), Inches(5.0), Inches(2.4), roadmap,
          col_widths=[Inches(1.3), Inches(3.7)])

add_text(slide, Inches(7.5), Inches(4.8), Inches(5.0), Inches(1.8),
         "Vizyon: Her riskli öğrenci ilk ay içinde\nkişiselleştirilmiş destek alır —\ngeri dönüşü olmayan noktadan önce.",
         size=20, bold=True, color=EMERALD)

add_text(slide, Inches(0.8), Inches(6.9), Inches(11.5), Inches(0.4),
         "FSH Akademi  |  Erken Uyarı Sistemi Araştırması  |  2026",
         size=13, color=MUTED, align=PP_ALIGN.CENTER)

# ─────────────────────────────────────────────────────────────
# Kaydet
# ─────────────────────────────────────────────────────────────
out_path = Path("/Users/melihtakyaci/FSHAkademi/docs/EWS_Sunum_TR.pptx")
prs.save(str(out_path))
print(f"Sunum kaydedildi: {out_path}")
print(f"Slayt sayısı: {len(prs.slides)}")
print(f"Boyut: 13.33\" × 7.5\" (16:9 Geniş Ekran)")
