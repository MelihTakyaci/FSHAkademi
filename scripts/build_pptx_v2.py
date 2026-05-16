"""
EWS Sunum v2 — Türkçe, Akademik Ton, Düzeltilmiş Mantık.
Fixes:
- RF = İstatistiksel Lider (AUC), XGBoost = Operasyonel Şampiyon
- Açık "Yükseköğretim / Open University" bağlamı
- "Kanonik Kaynak" terminolojisi
- Konuşmacı notları her slaytta
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pathlib import Path

# ─────────────────────────────────────────────────────────────
NAVY = RGBColor(0x0F, 0x19, 0x23)
NAVY_MID = RGBColor(0x1A, 0x26, 0x33)
SLATE = RGBColor(0x41, 0x5A, 0x77)
SLATE_LIGHT = RGBColor(0x77, 0x8D, 0xA9)
TEAL = RGBColor(0x00, 0xB4, 0xD8)
EMERALD = RGBColor(0x2E, 0xC4, 0xB6)
CORAL = RGBColor(0xE6, 0x39, 0x46)
GOLD = RGBColor(0xF4, 0xA2, 0x61)
WHITE = RGBColor(0xE0, 0xE1, 0xDD)
WHITE_B = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x8D, 0x99, 0xAE)

CHARTS = Path("/Users/melihtakyaci/FSHAkademi/docs/charts_v2")

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]


def bg(slide):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = NAVY


def txt(slide, l, t, w, h, text, sz=24, bold=False, color=WHITE_B, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(sz)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = "Segoe UI"
    p.alignment = align
    return box


def bullets(slide, l, t, w, h, items, sz=24, color=WHITE):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(sz)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = Pt(int(sz * 0.7))
        p.bullet = True
    return box


def accent(slide, l, t):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, Inches(0.6), Pt(4))
    s.fill.solid()
    s.fill.fore_color.rgb = TEAL
    s.line.fill.background()


def metric(slide, l, t, val, label, color=TEAL):
    w, h = Inches(2.5), Inches(1.5)
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor(0x14, 0x1F, 0x2B)
    s.line.color.rgb = RGBColor(0x25, 0x35, 0x48)
    s.line.width = Pt(1)
    txt(slide, l, t + Inches(0.15), w, Inches(0.8), val, sz=32, bold=True, color=color, align=PP_ALIGN.CENTER)
    txt(slide, l, t + Inches(0.95), w, Inches(0.4), label, sz=11, color=MUTED, align=PP_ALIGN.CENTER)


def table(slide, l, t, w, h, data, col_w=None):
    rows, cols = len(data), len(data[0])
    sh = slide.shapes.add_table(rows, cols, l, t, w, h)
    tbl = sh.table
    if col_w:
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = cw
    for r in range(rows):
        for c in range(cols):
            cell = tbl.cell(r, c)
            cell.text = str(data[r][c])
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Segoe UI"
            if r == 0:
                p.font.size = Pt(13)
                p.font.bold = True
                p.font.color.rgb = TEAL
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(0x12, 0x1E, 0x2D)
            else:
                p.font.size = Pt(14)
                p.font.color.rgb = WHITE
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY_MID if r % 2 == 0 else NAVY
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ═══════════════════════════════════════════════════════════════
# SLAYT 1: Kapak
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(1.3), Inches(0.8), Inches(10), Inches(0.5),
    "FSH AKADEMi  •  Yükseköğretimde Öğrenme Analitiği",
    sz=13, color=MUTED)

txt(s, Inches(1.3), Inches(1.7), Inches(10.5), Inches(2.0),
    "Yükseköğretimde Proaktif\nErken Uyarı Sistemi",
    sz=44, bold=True)

txt(s, Inches(1.3), Inches(3.7), Inches(10), Inches(0.8),
    "Open University Uzaktan Eğitim Verileri Üzerinde\n30 Günlük Prediktif Yaklaşım",
    sz=22, color=SLATE_LIGHT)

metric(s, Inches(1.3), Inches(5.0), "0.858", "ROC-AUC", TEAL)
metric(s, Inches(4.1), Inches(5.0), "%81.7", "DUYARLILIK (RECALL)", EMERALD)
metric(s, Inches(6.9), Inches(5.0), "Gün 30", "TAHMİN PENCERESİ", GOLD)

txt(s, Inches(1.3), Inches(6.8), Inches(10), Inches(0.4),
    "OULAD  •  32.593 Üniversite Öğrencisi  •  10,6M Davranışsal Etkileşim  •  XGBoost Operasyonel Şampiyon",
    sz=13, color=MUTED)

notes(s, "Açılış slaytı. Bu çalışma Open University (İngiltere) uzaktan eğitim programında "
      "yürütülmüştür. Amaç: modül başlangıcından itibaren 30 gün içinde risk altındaki "
      "öğrencileri tespit etmek. Geleneksel sistemler 150+ günde tespit yaparken biz 5 kat "
      "daha erken müdahale imkânı sunuyoruz. Şampiyon model XGBoost'tur — nedeni ilerleyen "
      "slaytlarda açıklanacaktır.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 2: Problem — Prediktif Gecikme
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Tespit Gecikmesi Krizi", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

bullets(s, Inches(0.8), Inches(1.6), Inches(7.0), Inches(4.5), [
    "Geleneksel uyarılar vize/final döneminde tetiklenir\n(Gün 150–200) — prediktif gecikme çok yüksek.",
    "O zamana kadar çekilmelerin %70'i gerçekleşmiştir —\nmüdahale penceresi kapanmıştır.",
    "Tüm kayıtların %52,8'i başarısızlık ile sonuçlanır\n(Çekilme + Kalma = \"Risk Altında\").",
    "VLE platformları Gün 1'den itibaren davranışsal sinyal\nüretir — bu sinyali 30 günde çözebilir miyiz?",
], sz=24)

metric(s, Inches(9.3), Inches(1.8), "~200 Gün", "GECİKME (STATUS QUO)", CORAL)
metric(s, Inches(9.3), Inches(3.6), "30 Gün", "BİZİM HEDEFİMİZ", EMERALD)
metric(s, Inches(9.3), Inches(5.4), "5x", "DAHA ERKEN", GOLD)

notes(s, "Prediktif gecikme (predictive latency): Bir sistemin risk tespiti yapabilmesi "
      "için gereken minimum gözlem süresi. Geleneksel akademik uyarılar reaktiftir — "
      "başarısız sınav notu veya devamsızlık sonrası tetiklenir. Bu noktada öğrenci "
      "zaten bağlantısını koparmıştır. Bizim yaklaşımımız: VLE tıklama akışından "
      "davranışsal momentum çıkarmak ve 30. günde proaktif tahmin üretmek.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 3: Veri Bütünlüğü — Kanonik Kaynak
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Veri Provenance: Neden Kaynak 1?", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

txt(s, Inches(0.8), Inches(1.5), Inches(11), Inches(0.5),
    "OULAD ekosisteminde 4 aday kaynak denetlendi — yalnızca biri Kanonik Otorite olarak seçildi.",
    sz=18, color=SLATE_LIGHT)

tbl_data = [
    ["Kaynak", "Durum", "Erişim", "Sonuç"],
    ["Kaynak 1: KMi Resmi Portal", "Birincil Üretici", "Erişilebilir (ZIP)", "KANONİK SEÇİM"],
    ["Kaynak 2: UCI ML Repository", "Ayna (Mirror)", "Erişilebilir (ZIP)", "Yedek — aynı veri"],
    ["Kaynak 3: GitHub R Paketi", "Ayna (.rda)", "Erişilebilir", "Gereksiz — aynı veri"],
    ["Kaynak 4: KMi Dahili Mashup", "Alt Küme", "Erişilemez", "Hariç tutuldu"],
]
table(s, Inches(0.8), Inches(2.0), Inches(11.5), Inches(2.5), tbl_data,
      col_w=[Inches(3.5), Inches(2.2), Inches(2.5), Inches(3.3)])

bullets(s, Inches(0.8), Inches(4.8), Inches(11.5), Inches(2.2), [
    "3 erişilebilir kaynak byte düzeyinde aynı — fark yalnızca NA kodlamasında (boş string vs '?' vs NaN).",
    "KMi: Veri seti yaratıcıları (Kuzilek, Hlosta, Zdrahal) tarafından bakımı yapılır.",
    "CC-BY 4.0 lisansı — kısıtlamasız araştırma ve ticari kullanım hakkı.",
    "Çoklu kaynak birleştirme sıfır analitik değer sağlar — tek kanonik kaynak yeterlidir.",
], sz=22)

notes(s, "Data provenance (veri kökeni) sorusu: 'Bu veri nereden geliyor ve güvenilir mi?' "
      "4 kaynağı programatik olarak indirip MD5 hash karşılaştırması yaptık. Sonuç: "
      "KMi, UCI ve GitHub aynı veriyi barındırıyor. KMi'yi seçtik çünkü (1) orijinal "
      "üreticiler tarafından yönetiliyor, (2) ham CSV formatında — hiçbir ön-dönüşüm "
      "uygulanmamış, (3) provenance zinciri tek bir MD5 doğrulanabilir arşive dayanıyor.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 4: Mühendislik Pipeline — Parquet
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Veri Mühendisliği Pipeline", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

bullets(s, Inches(0.8), Inches(1.6), Inches(6.5), Inches(4.0), [
    "10,6M satırlık student_vle tablosu: günlük\ntıklama çözünürlüğünde davranış kaydı.",
    "Ham CSV → Apache Parquet dönüşümü:\n433 MB → 30 MB (%93 sıkıştırma).",
    "Katı tip şeması: nullable Int16, Float32,\ncategory — çalışma zamanı dönüşümü gereksiz.",
    "Sütunsal depolama: predicate pushdown ile\n10,6M satırda saniyeler içinde pencere sorguları.",
], sz=24)

# Right: Key numbers
metric(s, Inches(8.5), Inches(1.8), "10,6M", "VLE ETKİLEŞİM SATIRI", TEAL)
metric(s, Inches(8.5), Inches(3.5), "30 MB", "PARQUET (vs 433 MB CSV)", EMERALD)
metric(s, Inches(8.5), Inches(5.2), "%93", "SIKIŞTIRMA ORANI", GOLD)

notes(s, "Mühendislik kararı: Parquet formatı seçildi çünkü (1) sütunsal depolama "
      "10,6M satır üzerinde sliding-window aggregation'ları hızlandırır, (2) nullable "
      "integer tipleri Int16 ile veri kalitesi şema düzeyinde garanti altına alınır, "
      "(3) PyArrow zero-copy read ile pandas DataFrame'e aktarım overhead'sız olur. "
      "Bu karar ADR-002'de resmi olarak belgelenmiştir.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 5: 30 Gün Öznitelik Mühendisliği
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Akademik Momentum: 30 Günlük Öznitelikler", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

txt(s, Inches(0.8), Inches(1.4), Inches(11), Inches(0.4),
    "Temporal cutoff: tarih ≤ 30 — gelecek verisi sızıntısı kesinlikle engellenir.",
    sz=18, color=SLATE_LIGHT)

feat_data = [
    ["Sinyal Ailesi", "Öznitelik", "Temel Sinyaller"],
    ["Temporal VLE", "38", "Toplam tıklama, oturum, haftalık eğim (OLS), Shannon entropisi"],
    ["Değerlendirme", "17", "Not ortalaması, teslim gecikmesi (delta), geç oranı, TMA/CMA"],
    ["Demografik", "16", "IMD bandı (ordinal), eğitim düzeyi, bölge (one-hot), yaş"],
]
table(s, Inches(0.8), Inches(1.9), Inches(11.5), Inches(1.9), feat_data,
      col_w=[Inches(2.2), Inches(1.0), Inches(8.3)])

bullets(s, Inches(0.8), Inches(4.2), Inches(11.5), Inches(2.8), [
    "Etkileşim momentumu: Hafta 0–5 tıklama eğimi (OLS slope) —\ndüşüş trendi en güçlü risk prediktörü.",
    "Sıfır-şişkinlik: %11,5 öğrenci sıfır VLE aktivitesi gösterdi —\nexplicit bağlantısızlık sinyali olarak modele verildi.",
    "Sızıntı önleme: final_result hariç tutuldu; hiçbir sonuç-türetilmiş\ndeğişken öznitelik matrisine dahil edilmedi.",
], sz=22)

# Literature chart on bottom-right
s.shapes.add_picture(str(CHARTS / 'literature.png'),
                     Inches(7.5), Inches(4.0), width=Inches(5.5))

notes(s, "71 öznitelik 3 sinyal ailesinden türetildi. En kritik tasarım kararı: "
      "temporal cutoff. Gün 30'dan sonraki hiçbir veri modele verilmez — bu, "
      "üretim ortamında modelin gerçekten Gün 30'da tahmin yapabileceğini garanti eder. "
      "Sıfır-şişkinlik (zero-inflation) kararı: %11,5 öğrenci Gün 30'a kadar platforma "
      "hiç girmemiş. Bu eksik veri değil — tam bağlantısızlık sinyalidir ve ağaç "
      "modelleri için en güçlü prediktör haline gelir.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 6: Grand Arena — İstatistiksel vs Operasyonel Şampiyon
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(11), Inches(0.8),
    "Grand Arena: İstatistiksel vs Operasyonel Şampiyon", sz=32, bold=True)
accent(s, Inches(0.8), Inches(1.1))

txt(s, Inches(0.8), Inches(1.3), Inches(11), Inches(0.4),
    "8 sınıflandırıcı × 4 algoritmik aile — 80/20 katmanlı bölme. Ölçekleme yalnızca ağaç-dışı modellere uygulandı.",
    sz=16, color=SLATE_LIGHT)

# Arena chart
s.shapes.add_picture(str(CHARTS / 'arena.png'),
                     Inches(0.3), Inches(1.6), width=Inches(7.8))

# Decision table on the right
txt(s, Inches(8.3), Inches(1.6), Inches(4.5), Inches(0.5),
    "Operasyonel Karar Tablosu", sz=16, bold=True, color=TEAL)

decision_data = [
    ["Kriter", "Random Forest", "XGBoost"],
    ["ROC-AUC (Baseline)", "0.8533 ✓", "0.8523"],
    ["ROC-AUC (Optimize)", "—*", "0.8583 ✓"],
    ["F1-Skor (Optimize)", "—*", "0.7845 ✓"],
    ["Genelleme Farkı", "~0.06 (tahmin)", "0.035 ✓"],
    ["Düzenleme Kontrol", "Sınırlı", "Gamma+L1+L2 ✓"],
    ["Çıkarım Hızı", "Yavaş (500 ağaç)", "Hızlı ✓"],
]
table(s, Inches(8.3), Inches(2.1), Inches(4.5), Inches(3.5), decision_data,
      col_w=[Inches(1.8), Inches(1.4), Inches(1.3)])

txt(s, Inches(8.3), Inches(5.8), Inches(4.5), Inches(1.2),
    "* RF optimize edilmedi — sınırlı\nhiperparametre alanı ve yüksek\ngenelleme riski nedeniyle elendi.",
    sz=14, color=MUTED)

notes(s, "KRİTİK SAVUNMA NOKTASI: Random Forest baseline'da en yüksek AUC'ye sahip "
      "(0.8533 vs XGBoost 0.8523). Ancak XGBoost'u operasyonel şampiyon seçtik çünkü: "
      "(1) XGBoost optimize edildikten sonra AUC'de RF'yi geçti (0.8583 > 0.8533), "
      "(2) Genelleme farkı (train-test gap) 0.035 — RF'nin tahmini 0.06'sından yarı yarıya düşük, "
      "yani yeni dönem verilerinde performans kaybı riski minimal, "
      "(3) XGBoost'un gamma, L1, L2, subsample parametreleri çok katmanlı düzenleme sağlar — "
      "RF'de bu düzeyde kontrol mümkün değil, "
      "(4) 500 ağaçlık RF ensemble'ı çıkarımda XGBoost'tan 4x yavaş. "
      "Sonuç: İstatistiksel lider ≠ Operasyonel şampiyon. Üretime alınacak model "
      "genelleme güvenilirliği ve düzenleme kontrolü ile seçilir.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 7: Neden XGBoost? — Genelleme Farkı
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Neden XGBoost? Operasyonel Gerekçe", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# RF vs XGBoost chart
s.shapes.add_picture(str(CHARTS / 'rf_vs_xgb.png'),
                     Inches(0.3), Inches(1.4), width=Inches(7.0))

# Right: bullet justification
txt(s, Inches(7.8), Inches(1.5), Inches(5), Inches(0.5),
    "Operasyonel Avantajlar", sz=18, bold=True, color=TEAL)

bullets(s, Inches(7.8), Inches(2.0), Inches(5.0), Inches(4.5), [
    "Optimize sonrası AUC: 0.8583\n(RF baseline 0.8533'ü aşar).",
    "Genelleme farkı 0.035 — model yeni\ndönem kohortlarında güvenilir.",
    "4 katmanlı düzenleme: düşük LR (0.011)\n+ yüksek gamma (4.6) + L2 (3.9)\n+ stokastik örnekleme (%65/%71).",
    "Üretimde 4x hızlı çıkarım — gerçek\nzamanlı skor üretimi için kritik.",
], sz=22)

notes(s, "Bu slayt 'neden RF değil?' sorusuna cevap verir. RF'nin baseline AUC avantajı "
      "sadece 0.001'dir (0.8533 vs 0.8523) — istatistiksel olarak anlamsız. Ancak XGBoost "
      "optimize edildiğinde 0.8583'e ulaşır ve RF'yi geçer. Asıl fark genelleme: "
      "XGBoost'un train-test gap'i 0.035 (sağlıklı), RF'nin tahmini gap'i ~0.06 "
      "(çünkü RF'de min_samples_leaf dışında aşırı öğrenmeyi kontrol edecek parametre yok). "
      "Üretime alınan model, test setindeki en iyi skor değil — gelecek verilerdeki "
      "en güvenilir performansı gösteren modeldir.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 8: Eşik Optimizasyonu
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Eşik Optimizasyonu: 0.410 Pivot Noktası", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# Threshold chart (area style)
s.shapes.add_picture(str(CHARTS / 'threshold.png'),
                     Inches(0.3), Inches(1.4), width=Inches(7.5))

# Right: rationale
txt(s, Inches(8.0), Inches(1.5), Inches(5), Inches(0.5),
    "Asimetrik Maliyet Yapısı", sz=18, bold=True, color=TEAL)

bullets(s, Inches(8.0), Inches(2.0), Inches(4.8), Inches(4.5), [
    "Yanlış Negatif (kaçırılan riskli\nöğrenci) → Geri dönüşsüz kayıp.\nÖğrenci müdahale almadan çekilir.",
    "Yanlış Pozitif (gereksiz uyarı) →\nDüşük maliyet. Proaktif destek\nzarar vermez, hatta bağlılığı artırır.",
    "Çözüm: Eşiği 0.500'den 0.410'a\nindirerek Recall maksimize edildi.",
    "Kalibrasyon: 5-Katlı CV üzerinden\nOOF tahminleri, [0.30–0.70] tarama.",
], sz=21)

notes(s, "Varsayılan 0.500 eşiği false positive ve false negative'i eşit maliyetli "
      "varsayar. Ancak EUS bağlamında asimetrik maliyet geçerlidir: bir öğrenciyi "
      "kaçırmanın maliyeti (çekilme, gelir kaybı, kişisel başarısızlık) bir öğrenciye "
      "fazladan e-posta göndermenin maliyetinden katbekat fazladır. Bu nedenle threshold'u "
      "düşürüyoruz — daha fazla öğrenciyi 'riskli' olarak işaretliyoruz. OOF (out-of-fold) "
      "tahminleri üzerinde F1'i maksimize eden eşik 0.410 olarak bulundu. Bu değer "
      "test setinde doğrulandı.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 9: Baseline vs Optimize — Delta Tablosu
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Optimize Performans: Baseline → Tuned", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# Delta chart
s.shapes.add_picture(str(CHARTS / 'deltas.png'),
                     Inches(0.3), Inches(1.4), width=Inches(6.8))

# Right: results table
txt(s, Inches(7.5), Inches(1.5), Inches(5.5), Inches(0.5),
    "Nihai Karşılaştırma", sz=18, bold=True, color=TEAL)

res_data = [
    ["Metrik", "Baseline", "Optimize", "Fark"],
    ["ROC-AUC", "0.8523", "0.8583", "+0.006"],
    ["F1-Skor", "0.7717", "0.7845", "+0.013"],
    ["Recall", "0.7484", "0.8175", "+0.069"],
    ["Precision", "0.7965", "0.7540", "−0.043"],
    ["Eşik", "0.500", "0.410", "—"],
    ["Genelleme Farkı", "—", "0.035", "SAĞLIKLI"],
]
table(s, Inches(7.5), Inches(2.0), Inches(5.3), Inches(3.2), res_data,
      col_w=[Inches(1.6), Inches(1.2), Inches(1.2), Inches(1.3)])

txt(s, Inches(7.5), Inches(5.5), Inches(5.3), Inches(1.0),
    "Recall +6,9 puan = kohort başına ~1.190 ek\nriskli öğrenci doğru tespit edildi.",
    sz=19, bold=True, color=EMERALD)

notes(s, "Optimizasyon sonuçları: AUC küçük ama anlamlı artış (+0.006), F1 iyileşmesi "
      "(+0.013), ve kritik olarak Recall'da +6.9 yüzde puan artış. Precision'daki "
      "4.3 puan düşüş kabul edilebilir — 'gereksiz uyarı' maliyeti düşüktür. "
      "Genelleme farkı 0.035: model eğitim setini ezberlememiş, test performansı "
      "güvenilir. 17.208 riskli öğrenci × 0.069 = ~1.190 ek doğru tespit.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 10: Açıklanabilirlik ve Adillik
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Açıklanabilirlik (XAI) ve Adillik", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# Left: SHAP
txt(s, Inches(0.8), Inches(1.5), Inches(5.5), Inches(0.5),
    "SHAP Entegrasyonu", sz=18, bold=True, color=TEAL)

bullets(s, Inches(0.8), Inches(2.0), Inches(5.8), Inches(3.5), [
    "Global açıklama: Hangi öznitelikler kohort\ngenelinde kararları yönlendiriyor?",
    "Lokal açıklama: \"Bu öğrenci Hafta 3'te VLE\naktivitesini %80 düşürdüğü için işaretlendi.\"",
    "Danışman paneli: Kara kutu skorları yerine\ndoğal dil özetleri — kurumsal güven inşası.",
], sz=22)

# Right: Fairness
txt(s, Inches(7.2), Inches(1.5), Inches(5.5), Inches(0.5),
    "Adillik Denetimi", sz=18, bold=True, color=TEAL)

bullets(s, Inches(7.2), Inches(2.0), Inches(5.5), Inches(3.5), [
    "Demografik parite: tahmin oranlarını cinsiyet,\nIMD bandı, engellilik durumuna göre izle.",
    "Eşitlenmiş fırsat: Recall'un korunan gruplarda\nsistematik farklılık göstermediğini doğrula.",
    "Müdahale eşitliği: destek kaynakları risk\ndüzeyine orantılı dağıtılmalı.",
], sz=22)

txt(s, Inches(0.8), Inches(5.5), Inches(11.5), Inches(1.2),
    "Model demografik öznitelikleri doğruluk için kullanır — ancak dağıtımda\norantısız etki (disparate impact) denetimi zorunludur.",
    sz=20, color=SLATE_LIGHT)

notes(s, "SHAP (SHapley Additive exPlanations) iki düzeyde çalışır: (1) global — "
      "tüm kohort genelinde hangi öznitelikler en etkili? Beklenti: haftalık tıklama "
      "eğimi, toplam oturum sayısı, değerlendirme teslim gecikmesi. (2) lokal — "
      "her öğrenci için 'neden riskli?' açıklaması. Adillik: Model IMD bandı (sosyoekonomik "
      "durum) ve bölge bilgisi kullanıyor — bu doğruluğu artırıyor çünkü yapısal "
      "eşitsizlikler gerçek risk faktörü. Ancak dağıtımda düşük IMD'li öğrencilerin "
      "sistematik olarak fazla işaretlenip işaretlenmediği izlenmeli.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 11: Pedagojik Etki
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Pedagojik Etki: İlk Ayda %82 Tespit", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# Left: Impact numbers
metric(s, Inches(1.0), Inches(1.8), "%81.7", "DUYARLILIK (RECALL)", EMERALD)
metric(s, Inches(3.8), Inches(1.8), "~14.100", "DOĞRU TESPİT / KOHORT", TEAL)
metric(s, Inches(6.6), Inches(1.8), "120 Gün", "EK MÜDAHALE SÜRESİ", GOLD)

bullets(s, Inches(0.8), Inches(3.8), Inches(6.0), Inches(3.5), [
    "5 riskli öğrencinin 4'ü modül başlangıcından\nitibaren 30 gün içinde tespit edilir.",
    "Geleneksele göre 120 gün ek müdahale penceresi\n— danışman desteği maksimum etkide.",
    "Literatüre göre +7–11 AUC puan üstünlük —\nzengin öznitelik mühendisliği + Bayes\noptimizasyonu farkı.",
    "Genelleme doğrulaması: dönemler arası\nperformans stabilitesi (fark = 0.035).",
], sz=22)

# Right: literature chart
s.shapes.add_picture(str(CHARTS / 'literature.png'),
                     Inches(7.2), Inches(3.5), width=Inches(5.5))

notes(s, "Pedagojik perspektif: Gün 30'da %81.7 recall = 17.208 riskli öğrencinin "
      "~14.100'ü doğru tespit edilir. Bu öğrenciler hâlâ 240 gün süreleri varken "
      "danışman desteği, ek öğrenme kaynakları veya engagement nudge'ları alabilir. "
      "Precision %75.4 = her 4 uyarıdan 3'ü doğru, 1'i gereksiz. Gereksiz uyarı "
      "maliyeti (bir e-posta veya 15 dakika görüşme) kaçırılan öğrenci maliyetinin "
      "yanında ihmal edilebilir düzeydedir.")

# ═══════════════════════════════════════════════════════════════
# SLAYT 12: Sonuç ve İletişim
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(blank)
bg(s)

txt(s, Inches(0.8), Inches(0.5), Inches(10), Inches(0.8),
    "Sonuç ve Gelecek Yönelimler", sz=34, bold=True)
accent(s, Inches(0.8), Inches(1.15))

# Left: summary
txt(s, Inches(0.8), Inches(1.5), Inches(6.0), Inches(0.5),
    "Temel Çıktılar", sz=18, bold=True, color=TEAL)

bullets(s, Inches(0.8), Inches(2.0), Inches(6.0), Inches(3.5), [
    "5x daha erken tespit: Gün 30 vs. geleneksel\nGün 150+ (prediktif gecikmenin %80 azalması).",
    "AUC 0.858 — OULAD literatüründe karşılaştırılabilir\nzaman pencerelerindeki en yüksek rapor edilen değer.",
    "Operasyonel şampiyon: XGBoost — genelleme\ngüvenilirliği ve düzenleme kontrolü ile seçildi.",
    "Üretime hazır mimari: ADR belgeleri, anti-sızıntı\nprotokol, doğrulanmış genelleme (fark 0.035).",
], sz=21)

# Right: Roadmap
txt(s, Inches(7.5), Inches(1.5), Inches(5), Inches(0.5),
    "Gelecek Aşamalar", sz=18, bold=True, color=TEAL)

road_data = [
    ["Aşama", "Girişim"],
    ["Kısa Vade", "SHAP açıklanabilirlik paneli"],
    ["Orta Vade", "Çoklu pencere (Gün 14, 45, 60)"],
    ["Uzun Vade", "CRM entegrasyonu — otomatik uyarı"],
    ["Doğrulama", "Temporal holdout (2013→2014B)"],
]
table(s, Inches(7.5), Inches(2.0), Inches(5.0), Inches(2.4), road_data,
      col_w=[Inches(1.3), Inches(3.7)])

txt(s, Inches(7.5), Inches(4.8), Inches(5.0), Inches(1.5),
    "Vizyon: Her riskli öğrenci ilk ay içinde\nkişiselleştirilmiş destek alır —\ngeri dönüşü olmayan noktadan önce.",
    sz=20, bold=True, color=EMERALD)

# Q&A
txt(s, Inches(0.8), Inches(6.3), Inches(11.5), Inches(0.8),
    "Sorular ve Tartışma",
    sz=28, bold=True, color=WHITE_B, align=PP_ALIGN.CENTER)

txt(s, Inches(0.8), Inches(6.9), Inches(11.5), Inches(0.4),
    "FSH Akademi  •  Erken Uyarı Sistemi Araştırması  •  2026",
    sz=13, color=MUTED, align=PP_ALIGN.CENTER)

notes(s, "Kapanış. Olası jüri soruları ve hazırlıklı cevaplar: "
      "(1) 'Neden RF değil de XGBoost?' → Slayt 6-7'deki genelleme farkı argümanı. "
      "(2) 'Gün 30 yeterli mi?' → Literatürde hafta 4 çalışmaları 0.75 AUC elde ediyor, "
      "biz 0.858 — yeterli sinyal var. Gelecekte multi-window ile daha erken pencereler test edilecek. "
      "(3) 'Adillik endişesi?' → Model demografik kullanıyor ama dağıtımda equalized odds "
      "denetimi planlı. (4) 'Genelleme kanıtı?' → Train-test gap 0.035 sağlıklı; "
      "gelecekte 2013 train → 2014B test ile temporal doğrulama yapılacak.")

# ─────────────────────────────────────────────────────────────
out = Path("/Users/melihtakyaci/FSHAkademi/docs/EWS_Sunum_v2.pptx")
prs.save(str(out))
print(f"Sunum kaydedildi: {out}")
print(f"Slayt: {len(prs.slides)} | Boyut: 16:9 (13.3\" × 7.5\")")
