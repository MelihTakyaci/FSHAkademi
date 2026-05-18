# Açık Veri Seti Araştırması: Akademik Başarı Tahmini ve Erken Uyarı Sistemleri İçin Alternatif Veri Setleri

**Rapor Tarihi:** 2026-05-18
**Proje:** Akademik Başarıyı Etkileyen Faktörlerin Makine Öğrenmesi Yöntemleriyle Analizi ve Tahmini

---

## 1. Araştırma Amacı

Bu rapor, mevcut projede kullanılan UCI Student Performance veri setinin akademik makale ve erken uyarı sistemi hedefleri için yeterliliğini değerlendirmekte ve daha güçlü alternatif veri setlerini araştırmaktadır.

**Temel motivasyon:** Mevcut veri setiyle (Matematik: 395, etkin modelleme N≈357) elde edilen sonuçlar, gerçek bir erken uyarı sistemi iddiasını desteklemek için yetersizdir. Daha büyük, daha zengin ve zamansal veri içeren bir veri setine ihtiyaç duyulmaktadır.

---

## 2. Mevcut UCI Veri Setinin Sorunu

### Temel Sorunlar

| Sorun | Açıklama | Şiddet |
|---|---|---|
| **Küçük örneklem** | Matematik: 395, G3=0 hariç: 357 öğrenci | Kritik |
| **Eski veri** | 2005-2006 dönemi, ~20 yıl öncesi | Yüksek |
| **Coğrafi kısıtlılık** | Yalnızca 2 Portekiz okulu | Yüksek |
| **Zamansal veri yok** | Haftalık VLE/LMS etkinliği, tıklama verisi yok | Kritik |
| **G1/G2 sızıntısı** | Ara notlar G3 ile r>0.80 korelasyon | Yüksek |
| **Zayıf T0 özellikleri** | Ara notlar olmadan en güçlü |r|≈0.36 (failures) | Yüksek |
| **Öz-bildirimli değişkenler** | Doğrulanabilir davranış verisi yok | Orta |
| **Gerçek EWS için uygunsuz** | Zaman kesiti, müdahale etiketi, davranış izleme yok | Kritik |

### Sonuç
UCI Student Performance, **pedagojik/gösterim** amaçlı değerli bir veri setidir ancak **operasyonel erken uyarı sistemi iddiası** için yetersizdir.

---

## 3. Arama Kriterleri

| Kriter | Öncelik | Açıklama |
|---|---|---|
| Örneklem büyüklüğü | Yüksek | >1.000 öğrenci, tercihen >10.000 |
| Zamansal yapı | Kritik | Gün/hafta bazlı etkinlik verileri |
| Hedef değişken | Yüksek | Geçti/kaldı, tamamlama, terk |
| Erken uyarı uygunluğu | Kritik | Farklı zaman kesitlerinde (gün 7, 14, 30, 60) modelleme |
| Özellik zenginliği | Yüksek | Demografik + davranışsal + akademik |
| Açık erişim | Zorunlu | İndirilebilir, lisanslı |
| Dokümantasyon | Yüksek | Akademik referans, veri sözlüğü |

---

## 4. Bulunan Aday Veri Setleri

### 4.1. OULAD — Open University Learning Analytics Dataset

**Kaynak:** Open University, İngiltere
**Referans:** Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, 170171.
**Lisans:** CC BY 4.0
**İndirme:** https://analyse.kmi.open.ac.uk/open-dataset | UCI Repository | Kaggle

**Yapı (yerel doğrulama ile):**

| Tablo | Satır Sayısı | Sütun | Açıklama |
|---|---:|---:|---|
| studentInfo | 32.593 | 12 | Öğrenci demografik bilgileri ve final sonucu |
| studentVle | 10.655.280 | 6 | Gün bazlı VLE tıklama verileri |
| studentAssessment | 173.912 | 5 | Ödev/sınav puanları ve teslim tarihleri |
| studentRegistration | 32.593 | 5 | Kayıt ve kayıt silme tarihleri |
| courses | 22 | 3 | Modül-sunum bilgileri |
| assessments | 206 | 6 | Değerlendirme türleri ve tarihleri |
| vle | 6.364 | 6 | VLE sayfa/etkinlik türleri |

**Hedef değişken dağılımı (yerel doğrulama):**

| Final Sonucu | Sayı | Oran |
|---|---:|---:|
| Pass | 12.361 | 37.9% |
| Withdrawn | 10.156 | 31.2% |
| Fail | 7.052 | 21.6% |
| Distinction | 3.024 | 9.3% |
| **At-risk (Fail+Withdrawn)** | **17.208** | **52.8%** |

**Zamansal yapı (yerel doğrulama):**

| Gün Kesiti | VLE Etkinliği Olan Öğrenci | Toplam Tıklama |
|---|---:|---:|
| ≤ 7. gün | 24.299 | 4.366.273 |
| ≤ 14. gün | 25.111 | 6.195.302 |
| ≤ 30. gün | 25.750 | 10.579.762 |
| ≤ 60. gün | 25.985 | 15.982.121 |
| ≤ 90. gün | 26.025 | 19.350.493 |
| ≤ 120. gün | 26.052 | 23.175.492 |

**Güçlü yönler:**
- 32.593 öğrenci-ders kaydı, 28.785 benzersiz öğrenci
- Gün bazlı VLE etkinlik verisi (10.6M kayıt)
- 7 farklı modül, 22 sunum
- Değerlendirme puanları ve teslim tarihleri
- Kayıt/terk tarihleri
- Demografik bilgiler (cinsiyet, yaş bandı, bölge, eğitim düzeyi, engel durumu, IMD)
- Açık ve net hedef değişken (Pass/Fail/Withdrawn/Distinction)
- CC BY 4.0 lisans
- Nature Scientific Data'da yayınlanmış
- Gün 7, 14, 30, 60 kesitlerinde modelleme yapılabilir
- Proje deposunda zaten mevcut

**Zayıf yönler:**
- Çevrimiçi/uzaktan eğitim — yüz yüze eğitime doğrudan genellenemez
- 2013-2014 dönemi (görece eski ama zamansal yapı telafi eder)
- Anonimleştirilmiş modül isimleri
- VLE etkinliği ham tıklama sayısı — içerik türü ayrıntısı sınırlı

**Öneri:** ★★★ **Güçlü şekilde önerilir**

---

### 4.2. UCI Predict Students' Dropout and Academic Success (Realinho et al., 2022)

**Kaynak:** UCI Machine Learning Repository
**Referans:** Realinho, V., Machado, J., Baptista, L., & Martins, M.V. (2022). Predicting Student Dropout and Academic Success. *Data*, 7(11), 146.
**Lisans:** CC BY 4.0
**İndirme:** https://archive.ics.uci.edu/dataset/697

**Yapı:**
- 4.424 öğrenci
- 36 özellik (29 sürekli, 7 kesikli)
- Hedef: 3 sınıf (Dropout / Enrolled / Graduate)
- Portekiz yükseköğretim kurumu
- Çeşitli lisans programları

**Özellikler:**
- Kayıt anındaki bilgiler (akademik yol, demografi, sosyoekonomik)
- 1. ve 2. yarıyıl akademik performans
- Makroekonomik göstergeler (GDP, enflasyon, işsizlik)

**Güçlü yönler:**
- UCI'dan kolay erişim
- Dropout/success açık hedef
- 4.424 öğrenci — UCI SP'den 11× büyük
- Zengin demografik bilgi
- CC BY 4.0

**Zayıf yönler:**
- Zamansal VLE/LMS verisi yok
- 1./2. yarıyıl notları G1/G2 gibi sızıntı riski taşır
- Gün bazlı erken uyarı modellemesi yapılamaz
- Tek kurum

**Öneri:** ★★☆ **Önerilir (sınırlı: zamansal yapı yok)**

---

### 4.3. EdNet

**Kaynak:** Riiid Labs (Santa AI Tutoring)
**Referans:** Choi, Y., et al. (2020). EdNet: A Large-Scale Hierarchical Dataset in Education. *AIED 2020*.
**İndirme:** https://github.com/riiid/ednet

**Yapı:**
- 784.309 öğrenci
- 131.441.538 etkileşim
- 4 seviyeli hiyerarşik yapı (KT1-KT4)
- TOEIC sınavına hazırlık (İngilizce yeterlilik)

**Güçlü yönler:**
- Devasa ölçek (131M+ etkileşim)
- Zengin zamansal veri
- Knowledge tracing için ideal

**Zayıf yönler:**
- Akademik performans/dropout tahmini değil, bilgi izleme odaklı
- TOEIC spesifik — genel akademik başarıya genellenemez
- Net pass/fail hedef değişkeni yok
- Erken uyarı sistemi bağlamında doğrudan uygulanamaz
- Çok büyük — işleme zorluğu

**Öneri:** ★☆☆ **Uygun değil (farklı problem alanı)**

---

### 4.4. ASSISTments 2009-2010

**Kaynak:** ASSISTments Platform / Worcester Polytechnic Institute
**İndirme:** IEEE DataPort, çeşitli akademik kaynaklar

**Yapı:**
- Ortaokul matematik tutoring sistemi
- Öğrenci-soru etkileşimleri
- Beceri bazlı izleme

**Güçlü yönler:**
- Eğitim veri madenciliğinde referans veri seti
- Knowledge tracing için yaygın kullanım
- Öğrenci-beceri düzeyinde ayrıntılı veri

**Zayıf yönler:**
- Ders bazlı pass/fail hedefi yok
- Erken uyarı sistemi için tasarlanmamış
- Beceri/soru düzeyinde — ders/dönem düzeyinde değil
- Zamansal yapı kısıtlı

**Öneri:** ★☆☆ **Uygun değil (farklı problem alanı)**

---

### 4.5. HarvardX/MITx MOOC Verileri

**Kaynak:** Harvard Dataverse
**İndirme:** https://dataverse.harvard.edu/dataverse/mxhx

**Yapı:**
- ~417.000 satır (kişi-ders)
- 21 sütun
- edX platformu (2012-2013)
- MOOC bağlamı

**Güçlü yönler:**
- Büyük ölçek
- Tamamlama/dropout verisi
- Saygın kaynak (Harvard)

**Zayıf yönler:**
- MOOC bağlamı — formal eğitimden çok farklı
- Tamamlama oranları tipik olarak %5-15 — çok farklı dinamik
- Gün bazlı VLE etkinliği sınırlı
- Anonimleştirme düzeyi yüksek
- Formal akademik performans değil

**Öneri:** ★☆☆ **Sınırlı uygunluk (MOOC ≠ formal eğitim)**

---

### 4.6. KDD Cup 2010 Educational Data Mining

**Kaynak:** Carnegie Learning / PSLC DataShop
**İndirme:** https://pslcdatashop.web.cmu.edu/KDDCup/downloads.jsp

**Yapı:**
- 9GB+ öğrenci verisi
- Akıllı tutoring sistemi etkileşimleri
- Cebir dersi

**Güçlü yönler:**
- Büyük veri seti
- Prestijli yarışma verisi
- Adım düzeyinde etkileşim

**Zayıf yönler:**
- Ders pass/fail değil, soru-adım doğruluğu tahmin ediyor
- Erken uyarı sistemi bağlamında uygulanamaz
- Karmaşık yapı, yüksek ön işleme yükü
- 2008-2009 verisi

**Öneri:** ★☆☆ **Uygun değil (farklı tahmin problemi)**

---

### 4.7. Zenodo: Student Performance and Learning Behavior Dataset

**Kaynak:** Zenodo (2025)
**Yapı:** 14.003 öğrenci, 16 özellik

**Güçlü yönler:**
- Orta büyüklükte
- Davranış ve performans verileri

**Zayıf yönler:**
- Birleştirilmiş Kaggle verileri — orijinal kaynak belirsiz
- Zamansal yapı sınırlı
- Akademik güvenilirlik düşük

**Öneri:** ★☆☆ **Önerilmez (kaynak güvenilirliği düşük)**

---

### 4.8. Zenodo: Student Grade Dataset (2018-2023)

**Kaynak:** Zenodo (2025)
**Yapı:** 5 yıllık not kayıtları

**Güçlü yönler:**
- Uzun dönemli
- Görece yeni

**Zayıf yönler:**
- Zamansal VLE verisi yok
- Ayrıntılı inceleme gerekli
- Dokümantasyon sınırlı olabilir

**Öneri:** ★☆☆ **İncelenmesi gerekir ama muhtemelen yetersiz**

---

## 5. Aday Veri Setlerinin Karşılaştırmalı Tablosu

| Veri Seti | Kaynak | Örneklem | Özellik Türleri | Hedef | Zamansal? | EWS Uygunluğu | Erişim | Öneri |
|---|---|---:|---|---|---|---|---|---|
| **OULAD** | Open University / UCI | 32.593 | Demografik + VLE + Değerlendirme | Pass/Fail/Withdrawn/Distinction | ✅ Gün bazlı | ★★★★★ | CC BY 4.0 | **Güçlü şekilde önerilir** |
| UCI Dropout (Realinho) | UCI | 4.424 | Demografik + Akademik + Ekonomik | Dropout/Enrolled/Graduate | ❌ | ★★☆☆☆ | CC BY 4.0 | Önerilir (sınırlı) |
| EdNet | Riiid / GitHub | 784.309 | Soru etkileşimi | Doğru/yanlış cevap | ✅ | ★☆☆☆☆ | Apache 2.0 | Uygun değil |
| ASSISTments | WPI / IEEE | ~100.000+ | Beceri etkileşimi | Doğru cevap | Kısmen | ★☆☆☆☆ | Akademik | Uygun değil |
| HarvardX/MITx | Harvard Dataverse | ~417.000 | MOOC etkinlik | Tamamlama | Kısmen | ★★☆☆☆ | Açık | Sınırlı uygunluk |
| KDD Cup 2010 | PSLC DataShop | Milyon+ | Tutoring etkileşim | Adım doğruluğu | ✅ | ★☆☆☆☆ | Açık | Uygun değil |
| UCI Student Perf. | UCI | 395 | Demografik + Akademik | G3 (final notu) | ❌ | ★★☆☆☆ | Açık | Yetersiz |

---

## 6. İlk 5 Veri Seti Sıralaması

| Sıra | Veri Seti | Neden Projemize Uyuyor | Ana Risk | Nihai Öneri |
|---:|---|---|---|---|
| **1** | **OULAD** | 32K öğrenci, gün bazlı VLE, net hedef, zaman kesitli modelleme, CC BY 4.0, zaten depoda mevcut | Çevrimiçi eğitim — yüz yüze değil | **Ana veri seti olarak kullanılmalı** |
| 2 | UCI Dropout (Realinho) | 4.424 öğrenci, dropout hedefi, zengin demografik | Zamansal yapı yok, 1./2. yarıyıl sızıntısı | Ek karşılaştırma olarak |
| 3 | HarvardX/MITx | Büyük ölçek, tamamlama/dropout | MOOC ≠ formal eğitim | Yalnızca MOOC bağlamında |
| 4 | UCI Student Performance | Küçük ama iyi belgelenmiş, sızıntı gösterimi | 395 öğrenci, zamansal yapı yok | Baseline/gösterim olarak |
| 5 | EdNet | Devasa ölçek | Farklı problem alanı | Yalnızca knowledge tracing için |

---

## 7. OULAD Özel Değerlendirmesi

### 7.1. Genel Profil

OULAD, Open University (İngiltere) tarafından 2013-2014 akademik yıllarında toplanan ve Nature Scientific Data'da yayınlanan bir veri setidir. Sanal Öğrenme Ortamı (VLE) etkileşimleri, değerlendirme sonuçları ve öğrenci demografik bilgilerini içerir.

### 7.2. Boyut Karşılaştırması

| Metrik | UCI Student Perf. | OULAD | Kat Farkı |
|---|---:|---:|---:|
| Öğrenci-ders kaydı | 395 | 32.593 | **82×** |
| Benzersiz öğrenci | 395 | 28.785 | **73×** |
| VLE log kaydı | 0 | 10.655.280 | **∞** |
| Değerlendirme kaydı | 0 | 173.912 | **∞** |
| Modül/ders sayısı | 1 | 7 | 7× |
| Sunum sayısı | 1 | 22 | 22× |
| Zamansal çözünürlük | Yok | Gün bazlı | **∞** |

### 7.3. Mevcut Tablolar ve İçerikleri

| Tablo | Doğrulanmış Boyut | Anahtar Sütunlar | EWS Rolü |
|---|---|---|---|
| studentInfo | 32.593 × 12 | id_student, gender, region, highest_education, imd_band, age_band, disability, final_result | Demografik özellikler + hedef değişken |
| studentVle | 10.655.280 × 6 | id_student, id_site, date, sum_click | Gün bazlı davranış — **zamansal özellikler** |
| studentAssessment | 173.912 × 5 | id_student, id_assessment, date_submitted, score | Değerlendirme performansı + zamansal |
| studentRegistration | 32.593 × 5 | id_student, date_registration, date_unregistration | Kayıt/terk tarihleri |
| courses | 22 × 3 | code_module, code_presentation, module_presentation_length | Ders süresi bilgisi |
| assessments | 206 × 6 | id_assessment, assessment_type, date, weight | TMA/CMA/Exam türleri |
| vle | 6.364 × 6 | id_site, activity_type | 20 farklı VLE etkinlik türü |

### 7.4. Hedef Değişken Analizi

**final_result** dağılımı (yerel doğrulama):

| Sonuç | Sayı | Oran |
|---|---:|---:|
| Pass | 12.361 | 37.9% |
| Withdrawn | 10.156 | 31.2% |
| Fail | 7.052 | 21.6% |
| Distinction | 3.024 | 9.3% |

**İkili sınıflandırma seçenekleri:**
- **At-risk (Fail + Withdrawn) vs Not-at-risk (Pass + Distinction):** 52.8% vs 47.2% — **neredeyse dengeli!**
- **Withdrawn vs Remaining:** 31.2% vs 68.8% — dropout odaklı
- **Fail vs Pass:** çeşitli alt küme tanımları

### 7.5. Zaman Kesiti Fizibilitesi

Yerel doğrulama ile kanıtlanmış: 7. günde 24.299 öğrencinin VLE verisi mevcuttur. Bu, UCI'ın 395 öğrencisiyle karşılaştırılamaz.

| Zaman Kesiti | Etkinlik Olan Öğrenci | Oran |
|---|---:|---:|
| Gün 7 | 24.299 | %74.5 |
| Gün 14 | 25.111 | %77.0 |
| Gün 30 | 25.750 | %79.0 |
| Gün 60 | 25.985 | %79.7 |
| Gün 90 | 26.025 | %79.9 |

**Sonuç:** Her zaman kesitinde binlerce öğrenci ile güvenilir modelleme yapılabilir.

### 7.6. VLE Etkinlik Türleri (Doğrulanmış)

20 farklı etkinlik türü: resource (2660), subpage (1055), oucontent (996), url (886), forumng (194), quiz (127), page (102), oucollaborate (82), questionnaire (61), ouwiki (49), dataplus (28), externalquiz (26), homepage (22), ouelluminate (21), glossary (21), dualpane (20), repeatactivity (5), htmlactivity (4), sharedsubpage (3), folder (2).

### 7.7. Demografik Değişkenler

| Değişken | Kategoriler | Fairness İlgisi |
|---|---|---|
| gender | M (17.875), F (14.718) | Yüksek |
| age_band | 0-35 (22.944), 35-55 (9.433), 55≤ (216) | Orta |
| region | Çoklu bölgeler | Orta |
| highest_education | 5 kategori | Yüksek (SES proxy) |
| imd_band | 10 yoksunluk düzeyi + eksik | Yüksek (SES doğrudan) |
| disability | Y (3.164), N (29.429) | Yüksek |

### 7.8. Sızıntı-Güvenli Modelleme

OULAD'da sızıntı riski, UCI'dan **çok daha iyi kontrol edilebilir:**

| Zaman Kesiti | Kullanılabilir Veriler | Sızıntı Riski |
|---|---|---|
| Gün 0 (kayıt) | Demografik + kayıt tarihi | Yok |
| Gün 7 | + 7 gün VLE tıklama | Yok |
| Gün 14 | + 14 gün VLE + erken TMA puanı | Düşük |
| Gün 30 | + 30 gün VLE + ilk değerlendirmeler | Düşük |
| Gün 60 | + 60 gün VLE + birden fazla değerlendirme | Orta (kabul edilebilir) |

**UCI'da ise:** G1 (tam 1. dönem notu) → G3 tahmin = kavramsal sızıntı. Zaman kontrolü yapılamaz çünkü zamansal veri yok.

---

## 8. UCI Student Performance vs OULAD Karşılaştırması

| Kriter | UCI Student Performance | OULAD | Hangisi Üstün? | Neden |
|---|---|---|---|---|
| **Örneklem büyüklüğü** | 395 (Mat) / 649 (Por) | 32.593 kayıt, 28.785 öğrenci | **OULAD** (82× büyük) | İstatistiksel güç, model güvenilirliği |
| **Zamansal yapı** | Yok (sadece G1/G2 dönem notları) | Gün bazlı VLE tıklama (10.6M kayıt) | **OULAD** (kategorik üstünlük) | Gerçek erken uyarı modellemesi |
| **Erken uyarı uygunluğu** | Çok zayıf — T0'da zayıf özellikler | Gün 7/14/30/60 kesitlerinde güçlü | **OULAD** (kategorik üstünlük) | EWS'nin temel gereksinimi |
| **Hedef netliği** | G3 (0-20), ikili dönüşüm gerekli | 4 net kategori (Pass/Fail/Withdrawn/Distinction) | **OULAD** | Açık, belirsizlik yok |
| **Sınıf dengesi** | ~33% kaldı (Mat, G3=0 dahil) | ~53% at-risk (Fail+Withdrawn) | **OULAD** | Neredeyse dengeli |
| **Özellik zenginliği** | 30 özellik (ağırlıklı öz-bildirimli) | Demografik + VLE tıklama + Değerlendirme puanı + Kayıt tarihi | **OULAD** | Doğrulanabilir davranış verileri |
| **Sızıntı kontrolü** | G1/G2 sorunlu, zaman kontrolü imkansız | Gün bazlı kesit — tam kontrol | **OULAD** | Metodolojik güç |
| **Kullanım kolaylığı** | Tek CSV, basit | 7 tablo, birleştirme gerekli | **UCI** | Daha az ön işleme |
| **Akademik güvenilirlik** | Cortez & Silva (2008), yaygın kullanım | Kuzilek et al. (2017), Nature Sci. Data | **OULAD** | Nature yayını, daha prestijli |
| **Dokümantasyon** | İyi | Çok iyi | **OULAD** | Kapsamlı belgeleme |
| **Etik/fairness** | sex, Medu/Fedu, internet | gender, imd_band, disability, highest_education | **Berabere** | Her ikisi de hassas değişken içerir |
| **Makale gücü** | Sınırlı — "fizibilite çalışması" | Güçlü — gerçek EWS deneyi | **OULAD** | Daha güçlü akademik katkı |
| **Yerel erişilebilirlik** | Documents/ klasöründe | **Proje deposunda zaten mevcut** | **OULAD** | Hazır, indirme gerekmez |

**Sonuç: OULAD, 12 kriterden 10'unda üstündür. Yalnızca kullanım kolaylığında UCI avantajlıdır.**

---

## 9. Proje İçin En Doğru Veri Seti Önerisi

### Kesin Öneri: **OULAD ana veri seti olarak kullanılmalıdır.**

**Gerekçe:**

1. **Projede zaten mevcut:** `/data/source2_uci/` ve `/data/ews_clean/` dizinlerinde hem CSV hem Parquet formatında.
2. **82× büyük örneklem:** 32.593 öğrenci-ders kaydı.
3. **Gün bazlı zamansal veri:** 10.6 milyon VLE log kaydı.
4. **Gerçek erken uyarı modellemesi:** Gün 7, 14, 30, 60 kesitlerinde sızıntı-güvenli modelleme.
5. **Dengeli sınıf dağılımı:** %53 at-risk — accuracy/recall tartışması azalır.
6. **Akademik prestij:** Nature Scientific Data'da yayınlanmış referans veri seti.
7. **CC BY 4.0:** Tam kullanım hakkı.

---

## 10. Yeni Veri Setiyle Proje Nasıl Yeniden Konumlandırılır?

### 10.1. Önerilen Yeni Başlık

**Ana öneri:**

> **"Öğrenme Analitiği Verileriyle Akademik Risk Tahmini: OULAD Üzerinde Zaman Kesitli Erken Uyarı Sistemi Yaklaşımı"**

**Alternatif başlıklar:**

> "Sanal Öğrenme Ortamı Etkileşim Verilerine Dayalı Erken Uyarı: Açık Üniversite Veri Seti Üzerinde Karşılaştırmalı Bir Makine Öğrenmesi Çalışması"

> "Zamansal Öğrenme Verilerine Dayalı Risk Altındaki Öğrenci Tespiti: OULAD İle Çok Kesitli Bir Erken Uyarı Sistemi Deneyi"

### 10.2. Araştırma Soruları

1. Dönem başından itibaren hangi zaman kesitinde (7., 14., 30., 60. gün) risk altındaki öğrenciler güvenilir biçimde tespit edilebilir?
2. VLE etkileşim verileri, demografik bilgiler ve değerlendirme puanları arasında hangisi erken uyarıda en etkili özellik grubudur?
3. Erken uyarı modelinin tahmin gücü zamanla nasıl değişir?
4. Farklı modüller arasında model genellenebilirliği ne düzeydedir?
5. Demografik değişkenlerin (cinsiyet, yoksunluk endeksi, engel durumu) model tahminlerinde fairness açısından etkisi nedir?

### 10.3. Metodoloji Önerisi

| Bileşen | Detay |
|---|---|
| **Hedef** | At-risk (Fail + Withdrawn) vs Not-at-risk (Pass + Distinction) |
| **Pozitif sınıf** | At-risk (1) |
| **Zaman kesitleri** | Gün 7, 14, 30, 60, 90 |
| **Özellik grupları** | (1) Demografik, (2) VLE tıklama, (3) Değerlendirme, (4) Kayıt |
| **Özellik mühendisliği** | Kümülatif tıklama, aktif gün sayısı, etkinlik çeşitliliği, değerlendirme ortalama/std, teslim gecikmeleri |
| **Modeller** | LogReg, RF, GBM, XGBoost, LightGBM |
| **CV** | 5-fold Stratified (modül içi) veya leave-one-presentation-out |
| **Ana metrikler** | At-risk Recall, Precision, F1, PR-AUC, Balanced Accuracy |
| **Fairness** | Demographic parity, equalized odds (gender, imd_band, disability) |
| **Sızıntı kontrolü** | Yalnızca kesit gününe kadar olan veriler |

### 10.4. Beklenen Avantajlar

- "Gün 14'te öğrencilerin %X'i tespit edildi" gibi operasyonel iddialar yapılabilir
- Zaman-doğruluk eğrisi çizilebilir
- Modül genellenebilirliği test edilebilir
- Fairness analizi gerçek büyüklükteki alt gruplarla yapılabilir
- Sonuçlar, mevcut OULAD literatürüyle doğrudan karşılaştırılabilir

---

## 11. Eğer UCI ile Devam Edilirse Nasıl Konumlandırılmalı?

Eğer proje yalnızca UCI Student Performance ile devam ederse, makale şu şekilde konumlandırılmalıdır:

| Konum | Açıklama |
|---|---|
| **Başlık tonu** | "Fizibilite çalışması" veya "yöntem karşılaştırması" |
| **İddia düzeyi** | "Keşifsel", "gösterim amaçlı" |
| **Operasyonel EWS iddiası** | **Yapılmamalı** |
| **Sızıntı vurgusu** | G1/G2 sızıntısı makale katkısı olarak sunulabilir |
| **Sınırlılık bölümü** | Genişletilmeli: küçük N, zamansal veri yokluğu |
| **Makale değeri** | Düşük-orta (orjinallik sınırlı) |

**UCI yalnızca şu durumlarda ana veri seti olarak kabul edilebilir:**
- Makale, açıkça "pedagojik gösterim" veya "yöntem karşılaştırması" olarak çerçevelenirse
- Operasyonel EWS iddiası yapılmazsa
- OULAD gibi daha uygun veri setleriyle karşılaştırma yapılırsa

---

## 12. Sonuç

### Nihai Kararlar

| Soru | Cevap |
|---|---|
| **UCI ile devam etmeli miyiz?** | Hayır — ana veri seti olarak yetersiz |
| **Daha iyi bir veri setine geçmeli miyiz?** | **Evet, kesinlikle** |
| **En iyi alternatif hangisi?** | **OULAD** — açık ara birinci |
| **UCI ne olacak?** | Yalnızca baseline/gösterim olarak veya ek materyal |
| **Daha güçlü makale hangi veri setiyle yazılır?** | **OULAD** — zamansal EWS deneyi |
| **Gerçek EWS deneyi hangi veri setiyle yapılır?** | **OULAD** — gün bazlı modelleme |

### Önerilen Sonraki Adımlar

1. **OULAD'ı ana veri seti olarak kabul et** — zaten depoda mevcut
2. **Yeni başlığı ve araştırma sorularını belirle**
3. **Özellik mühendisliği pipeline'ı oluştur** (gün kesitli kümülatif özellikler)
4. **Zaman-kesitli modelleme deneyleri yap** (gün 7, 14, 30, 60)
5. **UCI analizini makaleye "ek" veya "pilot çalışma" olarak dahil et**
6. **Akademik makaleyi OULAD sonuçları üzerine kur**

### En Kritik Bulgu

**OULAD, projemizin deposunda zaten mevcuttur** (`data/source2_uci/` ve `data/ews_clean/`). Yeni indirme gerekmez. Veri seti UCI'dan 82× büyük, gün bazlı 10.6 milyon VLE log kaydı içermekte ve sızıntı-güvenli erken uyarı modellemesine tam olarak uygundur.

---

## Kaynaklar

1. Kuzilek, J., Hlosta, M., & Zdrahal, Z. (2017). Open University Learning Analytics dataset. *Scientific Data*, 4, 170171. https://doi.org/10.1038/sdata.2017.171
2. Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance. *DMKD 2008*.
3. Realinho, V., Machado, J., Baptista, L., & Martins, M.V. (2022). Predicting Student Dropout and Academic Success. *Data*, 7(11), 146.
4. Choi, Y., et al. (2020). EdNet: A Large-Scale Hierarchical Dataset in Education. *AIED 2020*.
