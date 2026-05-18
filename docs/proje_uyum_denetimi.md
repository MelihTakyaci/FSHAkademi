# Proje Hedefi, Veri Seti, Özellikler ve Bulgular Uyum Denetimi

**Proje:** Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin Makine Öğrenmesi Yöntemleriyle Analizi ve Tahmini  
**Denetim Tarihi:** 18 Mayıs 2026  
**Denetim Yöntemi:** Kod yeniden çalıştırma, notebook çıktı doğrulama, per-class metrik hesaplama

---

## 1. Denetim Özeti

### Proje hedefle uyumlu muydu?

Kısmen. Proje, akademik başarı tahmininin fizibilitesini araştırmış ve veri sızıntısı riskini açıkça ortaya koymuştur. Ancak projede gerçekte yapılan şey bir **veri seti uygunluk değerlendirmesi** (dataset suitability evaluation) olup, tam anlamıyla bir "erken uyarı sistemi geliştirme" çalışması değildir.

### Gerçek bir erken uyarı sistemi başarıldı mı?

**Hayır.** En iyi model (Random Forest, G1/G2 hariç) Kaldı/at-risk sınıfı için yalnızca **%26.3 recall** değerine ulaşmıştır. Bu, riskli öğrencilerin yaklaşık dörtte üçünün kaçırıldığı anlamına gelir. Bir erken uyarı sistemi olarak bu performans **yetersizdir**.

### En güçlü bulgu neydi?

**Veri sızıntısının etkisi.** G1/G2 dahil edildiğinde R² = 0.931 ve AUC = 0.967; çıkarıldığında R² = 0.209 ve AUC = 0.716. Bu karşılaştırma, metodolojik titizliğin önemini somut ve ölçülebilir biçimde göstermektedir.

### En önemli sınırlılık neydi?

Projenin **pozitif sınıf tanımı** ve **metrik yorumlama yaklaşımı** sorunludur. sklearn'de pozitif sınıf = 1 = Geçti olarak kodlandığından, raporlanan yüksek recall (0.943) **Geçti sınıfına** aittir. Erken uyarı hedefi açısından kritik olan **Kaldı sınıfı recall'u (0.263)** son derece düşüktür ve bu durum önceki raporlarda yeterince vurgulanmamıştır.

### Makale ne iddia etmelidir?

Makale, başarılı bir erken uyarı sistemi geliştirildiğini **iddia etmemelidir**. Bunun yerine:
- Veri sızıntısı farkındalığının kritik önemini,
- Sosyoekonomik/davranışsal değişkenlerin sınırlı ama sıfır olmayan tahmin gücünü,
- Genel doğruluk ile sınıf-bazlı metriklerin farklı hikayeler anlattığını,
- Ve mevcut modelin bir "olasılık çalışması" (feasibility study) niteliğinde olduğunu

ifade etmelidir.

---

## 2. Başlangıçtaki Araştırma Hedefi Ne İdi?

### 2.1 Projenin Beyan Edilen Amacı

Proje başlığı açıkça şunu iddia etmektedir:

> "Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin Makine Öğrenmesi Yöntemleriyle **Analizi ve Tahmini**"

Bu başlık iki ayrı hedefi birleştirir:
1. **Analiz:** Hangi faktörlerin akademik başarı ile ilişkili olduğunun belirlenmesi.
2. **Tahmin:** Bu faktörleri kullanarak başarı/başarısızlık tahmini yapılması.

### 2.2 Zımni Araştırma Sorusu

> "Öğrencilerin dönem sonu akademik başarıları, dönem başında veya dönem içi erken aşamada erişilebilir sosyoekonomik, ailesel, demografik ve davranışsal değişkenler kullanılarak tahmin edilebilir mi?"

### 2.3 Erken Uyarı Sistemi Motivasyonu

Proje raporlarında (akademik_basari_raporu.md) "erken uyarı sistemi" terminolojisi sıklıkla kullanılmıştır. Ancak notebook'un kendisi bir erken uyarı sistemi geliştirmeyi değil, **veri setinin bir AI dersi için uygunluğunu değerlendirmeyi** hedeflemektedir (Cell 0: "Dataset Suitability Evaluation for Applied Artificial Intelligence Course").

### 2.4 Hedef Uyumu Değerlendirmesi

| Boyut | Değerlendirme |
|-------|---------------|
| Akademik başarı tahmini | Gerçekleştirildi (regresyon + sınıflandırma) |
| Faktör analizi | Kısmen gerçekleştirildi (öznitelik önemi + korelasyon) |
| Erken uyarı sistemi | Gerçekleştirilmedi (operasyonel bir sistem yok) |
| Veri sızıntısı farkındalığı | Başarıyla gösterildi |
| Riskli öğrenci tespiti | Yetersiz (Kaldı recall = 0.26) |

---

## 3. Projede Gerçekte Ne Yapıldı?

| Bileşen | Gerçekte Yapılan | Durum | Açıklama |
|---------|-----------------|-------|----------|
| Veri yükleme | Math (395) ve Portuguese (649) CSV dosyaları yüklendi | Doğrulandı | `pd.read_csv(..., sep=';')` |
| G3 = 0 filtresi | `df[df['G3'] > 0]` ile 38 öğrenci çıkarıldı → 357 | Doğrulandı | Cell 47 |
| Regresyon hedefi | Sürekli G3 (0–20) | Doğrulandı | Cell 49 |
| Sınıflandırma hedefi | G3 ≥ 10 → 1 (Geçti), G3 < 10 → 0 (Kaldı) | Doğrulandı | Cell 52 |
| G1/G2 dahil senaryo | 32 öznitelik ile modelleme | Doğrulandı | `drop_grades=False` |
| G1/G2 hariç senaryo | 30 öznitelik ile modelleme | Doğrulandı | `drop_grades=True` |
| Kategorik kodlama | LabelEncoder (her sütuna ayrı) | Doğrulandı | Cell 47 |
| Ölçeklendirme | StandardScaler (tüm özniteliklere) | Doğrulandı | Cell 49, 52 |
| Train/test split | %80/%20, random_state=42 | Doğrulandı | |
| Stratification (sınıflandırma) | `stratify=y` | Doğrulandı | Cell 52 |
| Stratification (regresyon) | Yok | Doğrulandı | Cell 49 |
| Regresyon modelleri | Linear, Ridge, DT(d=5), RF(100) | Doğrulandı | 4 model × 2 senaryo |
| Sınıflandırma modelleri | LogReg, DT(d=5), RF(100) | Doğrulandı | 3 model × 2 senaryo |
| Çapraz doğrulama | 5-Fold R² (yalnızca regresyon, G1/G2 hariç) | Doğrulandı | Cell 55 |
| Sınıflandırma CV | Notebook'ta YOK | Dosyalarda doğrulanamadı | Önceki rapordaki "10-fold" iddiası hatalı |
| Öznitelik önemi | RF Gini impurity (sınıflandırma, G1/G2 hariç) | Doğrulandı | Cell 53 |
| Confusion matrix | RF için (G1/G2 hariç) | Doğrulandı | Cell 53 |
| Classification report | RF için (G1/G2 hariç) | Doğrulandı | Cell 53 |
| XGBoost | Uygulanmadı | Dosyalarda doğrulanamadı | Yalnızca metin olarak geçiyor |
| K-Means kümeleme | Uygulanmadı | Dosyalarda doğrulanamadı | |
| SHAP değerleri | Uygulanmadı | Dosyalarda doğrulanamadı | |
| Hiperparametre optimizasyonu | Uygulanmadı | Dosyalarda doğrulanamadı | |
| Nicel fairness analizi | Uygulanmadı | Dosyalarda doğrulanamadı | Yalnızca betimsel istatistik |
| Portekizce modelleme | Yapılmadı | Doğrulandı | Yalnızca EDA düzeyinde kullanıldı |

---

## 4. Kullanılan Veri Setleri: Tam ve Doğrulanmış İnceleme

### 4.1 Veri Seti Bilgileri

| Veri Seti | Dosya Adı | Satır | Filtre Sonrası | Sütun | Kullanım | Durum |
|-----------|-----------|------:|---------------:|------:|----------|-------|
| Matematik | `student-mat.csv` | 395 | 357 (G3>0) | 33 | Modelleme + EDA | Doğrulandı |
| Portekizce | `student-por.csv` | 649 | Filtrelenmedi | 33 | Yalnızca EDA | Doğrulandı |

### 4.2 Veri Seti Hakkında Temel Bilgiler

- **Kaynak:** UCI Machine Learning Repository
- **Referans:** Cortez, P. & Silva, A. (2008). "Using Data Mining to Predict Secondary School Student Performance." FUBUTEC 2008.
- **Bağlam:** Portekiz, iki ortaöğretim okulu (Gabriel Pereira, Mousinho da Silveira), ~2005–2006
- **Eksik veri:** 0 (her iki veri seti)
- **Mükerrer satır:** 0 (her iki veri seti)
- **Ortak öğrenci:** Resmi dokümantasyon 382 diyor; proje kodu (drop_duplicates ile) 366 buluyor

### 4.3 Generalizasyon Sınırları

Bu veri seti:
- Yaklaşık **20 yıl** öncesine aittir
- Yalnızca **2 okulu** kapsamaktadır
- Yalnızca **Portekiz** eğitim sistemini yansıtmaktadır
- **395 öğrenci** ile küçük bir örneklem sunmaktadır
- Gerçek bir erken uyarı sistemi için **yetersiz büyüklüktedir**

Veri seti bir **pedagojik demonstrasyon** ve **fizibilite çalışması** için uygundur; operasyonel bir erken uyarı sistemi geliştirmek için değil.

### 4.4 Portekizce Veri Setinin Durumu

Portekizce veri seti (649 öğrenci) notebook'ta yüklenmiş, betimsel istatistikleri incelenmiş ve G3 dağılımı görselleştirilmiştir. Ancak **hiçbir model eğitimi bu veri seti üzerinde yapılmamıştır**. Tüm modelleme sadece Matematik veri seti üzerinde gerçekleştirilmiştir. Makale bu durumu açıkça belirtmelidir.

---

## 5. Veri Setindeki Değişkenlerin / Feature'ların Detaylı Analizi

### 5.1 Tam Değişken Tablosu

| Değişken | Grup | Tür | Açıklama | Modelleme Rolü | Erken Uyarı Uygunluğu | Etik Risk |
|----------|------|-----|----------|----------------|----------------------|-----------|
| school | Demografik | Binary (nominal) | Okul (GP/MS) | Prediktör | Uygun | Düşük |
| sex | Demografik | Binary (nominal) | Cinsiyet (F/M) | Prediktör | Dikkatli | **Yüksek** |
| age | Demografik | Sayısal | Yaş (15–22) | Prediktör | Uygun | Düşük |
| address | Demografik | Binary (nominal) | Adres türü (U/R) | Prediktör | Dikkatli | **Orta** |
| famsize | Ailesel | Binary (nominal) | Aile büyüklüğü (LE3/GT3) | Prediktör | Uygun | Düşük |
| Pstatus | Ailesel | Binary (nominal) | Ebeveyn birlikteliği (T/A) | Prediktör | Uygun | Düşük |
| Medu | Sosyoekonomik | Ordinal (0–4) | Anne eğitim düzeyi | Prediktör | Dikkatli | **Orta** |
| Fedu | Sosyoekonomik | Ordinal (0–4) | Baba eğitim düzeyi | Prediktör | Dikkatli | **Orta** |
| Mjob | Ailesel | Nominal (5 kat.) | Anne mesleği | Prediktör | Dikkatli | Orta |
| Fjob | Ailesel | Nominal (5 kat.) | Baba mesleği | Prediktör | Dikkatli | Orta |
| reason | Demografik | Nominal (4 kat.) | Okul tercih nedeni | Prediktör | Uygun | Düşük |
| guardian | Ailesel | Nominal (3 kat.) | Veli (anne/baba/diğer) | Prediktör | Uygun | Düşük |
| traveltime | Sosyoekonomik | Ordinal (1–4) | Okula ulaşım süresi | Prediktör | Uygun | Düşük |
| studytime | Davranışsal | Ordinal (1–4) | Haftalık çalışma süresi | Prediktör | Uygun | Düşük |
| failures | Akademik geçmiş | Sayısal (0–4) | Önceki ders başarısızlıkları | Prediktör | Uygun | Düşük |
| schoolsup | Eğitimsel | Binary | Okul tarafından ek destek | Prediktör | Uygun | Düşük |
| famsup | Ailesel | Binary | Aile eğitim desteği | Prediktör | Uygun | Düşük |
| paid | Sosyoekonomik | Binary | Ücretli ders | Prediktör | Uygun | Düşük |
| activities | Davranışsal | Binary | Ders dışı aktiviteler | Prediktör | Uygun | Düşük |
| nursery | Sosyoekonomik | Binary | Kreş geçmişi | Prediktör | Uygun | Düşük |
| higher | Davranışsal | Binary | Yükseköğretim isteği | Prediktör | Uygun | Düşük |
| internet | Sosyoekonomik | Binary | Evde internet erişimi | Prediktör | Dikkatli | Orta |
| romantic | Davranışsal | Binary | Romantik ilişki durumu | Prediktör | Dikkatli | Düşük |
| famrel | Ailesel | Ordinal (1–5) | Aile ilişki kalitesi | Prediktör | Uygun | Düşük |
| freetime | Davranışsal | Ordinal (1–5) | Boş zaman miktarı | Prediktör | Uygun | Düşük |
| goout | Davranışsal | Ordinal (1–5) | Arkadaşlarla dışarı çıkma | Prediktör | Uygun | Düşük |
| Dalc | Davranışsal | Ordinal (1–5) | Hafta içi alkol tüketimi | Prediktör | Dikkatli | Orta |
| Walc | Davranışsal | Ordinal (1–5) | Hafta sonu alkol tüketimi | Prediktör | Dikkatli | Orta |
| health | Davranışsal | Ordinal (1–5) | Sağlık durumu | Prediktör | Uygun | Düşük |
| absences | Davranışsal | Sayısal (0–93) | Devamsızlık sayısı | Prediktör | Uygun | Düşük |
| G1 | Akademik | Sayısal (0–20) | 1. dönem notu | **Sızıntı riski** | Uygun değil | Düşük |
| G2 | Akademik | Sayısal (0–20) | 2. dönem notu | **Sızıntı riski** | Uygun değil | Düşük |
| G3 | Hedef | Sayısal (0–20) | Dönem sonu notu | **Hedef** | — | — |

### 5.2 Değişken Gruplarının Dağılımı

| Grup | Sayı | Örnekler |
|------|:----:|----------|
| Demografik | 4 | school, sex, age, address |
| Ailesel | 8 | famsize, Pstatus, Medu, Fedu, Mjob, Fjob, guardian, famrel, famsup |
| Sosyoekonomik/Erişim | 5 | traveltime, internet, paid, nursery, Medu/Fedu (üst üste) |
| Davranışsal/Sosyal | 12 | studytime, failures, activities, higher, romantic, freetime, goout, Dalc, Walc, health, absences, schoolsup |
| Akademik (sızıntı riski) | 2 | G1, G2 |
| Hedef | 1 | G3 |

### 5.3 Kategorik vs Sayısal Yapı

- **Object (kategorik) sütunlar (17):** school, sex, address, famsize, Pstatus, Mjob, Fjob, reason, guardian, schoolsup, famsup, paid, activities, nursery, higher, internet, romantic
- **Sayısal sütunlar (13):** age, Medu, Fedu, traveltime, studytime, failures, famrel, freetime, goout, Dalc, Walc, health, absences
- **Hedef + sızıntı (3):** G1, G2, G3

### 5.4 Etik Risk Değerlendirmesi

**Yüksek risk taşıyan değişkenler:**
- `sex`: Cinsiyet bazlı tahmin, ayrımcılık riski
- `address`: Kırsal/kentsel ayrımı sosyoekonomik dezavantajı kodlayabilir
- `Medu/Fedu`: Ebeveyn eğitim düzeyi, toplumsal eşitsizliğin doğrudan göstergesi

Bir erken uyarı sistemi bu değişkenleri kullanıyorsa, modelin korunan gruplara karşı sistematik önyargı gösterip göstermediği kontrol edilmelidir. **Bu kontrol projede yapılmamıştır.**

---

## 6. Feature Engineering ve Hedef Değişken Analizi

### 6.1 Hedef Değişken Tanımları

| Görev | Hedef | Dönüşüm | Doğrulama |
|-------|-------|---------|-----------|
| Regresyon | G3 (sürekli, 0–20) | Dönüşüm yok | Doğrulandı |
| Sınıflandırma | Pass/Fail | G3 ≥ 10 → 1 (Geçti), G3 < 10 → 0 (Kaldı) | Doğrulandı |

### 6.2 Pozitif Sınıf Tanımı — Kritik Sorun

sklearn'de binary sınıflandırmada **pozitif sınıf = 1** olarak kabul edilir. Projede:

- **1 = Geçti (Pass)**
- **0 = Kaldı (Fail)**

Bu, `precision_score()`, `recall_score()`, `f1_score()` fonksiyonlarının **varsayılan olarak Geçti sınıfı için** hesaplandığı anlamına gelir. Erken uyarı hedefi açısından kritik olan **Kaldı sınıfı metrikleri** ayrıca ve açıkça hesaplanmalıdır.

### 6.3 Sınıf Dağılımı (Filtreleme Sonrası)

| Sınıf | Etiket | Toplam (357) | Oran | Train (285) | Test (72) |
|-------|:------:|:------------:|:----:|:-----------:|:---------:|
| Geçti | 1 | 265 | %74.2 | 212 | 53 |
| Kaldı | 0 | 92 | %25.8 | 73 | 19 |

**Dengesizlik:** Geçti sınıfı ~3:1 oranla baskın. Bu dengesizlik, modelin çoğunluk sınıfına (Geçti) yönelmesine ve azınlık sınıfını (Kaldı) ihmal etmesine neden olmaktadır.

### 6.4 Per-Class Metrikler (Random Forest, G1/G2 Hariç) [Doğrulandı]

| Sınıf | Etiket | Destek (Test) | Precision | Recall | F1 |
|-------|:------:|:-------------:|:---------:|:------:|:--:|
| **Kaldı** | 0 | 19 | 0.625 | **0.263** | 0.370 |
| **Geçti** | 1 | 53 | 0.781 | **0.943** | 0.855 |
| Ağırlıklı ort. | — | 72 | 0.740 | 0.764 | 0.727 |

### 6.5 Confusion Matrix (Random Forest, G1/G2 Hariç) [Doğrulandı]

```
                 Tahmin: Kaldı    Tahmin: Geçti
Gerçek: Kaldı        5               14
Gerçek: Geçti        3               50
```

**Kritik yorum:**
- 19 gerçek Kaldı öğrenciden yalnızca **5'i** doğru tespit edilmiştir.
- 14 Kaldı öğrenci **yanlışlıkla Geçti** olarak etiketlenmiştir.
- Model, riskli öğrencilerin **%73.7'sini kaçırmaktadır.**
- Bu, bir erken uyarı sistemi için **kabul edilemez** bir performanstır.

### 6.6 Neden Bu Kadar Düşük?

1. **Sınıf dengesizliği:** %74 Geçti / %26 Kaldı — model çoğunluk sınıfını öğrenmeye yöneliyor.
2. **class_weight kullanılmamış:** RandomForestClassifier varsayılan class_weight=None ile çalıştırılmış.
3. **Eşik optimizasyonu yapılmamış:** Varsayılan 0.5 karar eşiği kullanılmış.
4. **Küçük test seti:** Test setinde yalnızca 19 Kaldı öğrenci — istatistiksel güvenilirlik düşük.
5. **Düşük sinyal gücü:** G1/G2 olmadan sosyoekonomik değişkenler zayıf prediktörler.

---

## 7. G1/G2 Veri Sızıntısı Analizi

### 7.1 Korelasyon Kanıtı [Doğrulandı]

| Çift | Pearson r (G3 > 0) |
|------|:---:|
| G1 – G3 | 0.892 |
| G2 – G3 | 0.966 |
| G1 – G2 | 0.902 |

### 7.2 Neden Sızıntı?

Bir erken uyarı sistemi, dönem **başında** — G1 ve G2 henüz oluşmamışken — çalışmalıdır. G1 (birinci ara not) ve G2 (ikinci ara not), kronolojik olarak G3'ten önceki zamana ait olsa da, bir "erken uyarı" bağlamında:
- G1 zaten dönemin ortasında mevcut olur
- G2 dönem sonuna yakın mevcut olur
- Her ikisi de "erken" bilgi değildir

Bu değişkenlerin modele dahil edilmesi, **gelecekteki bilginin** kullanılması anlamına gelir.

### 7.3 Senaryo Karşılaştırması

| Senaryo | G1/G2 | Amaç | Erken Uyarı Geçerliliği | Durum |
|---------|-------|------|------------------------|-------|
| A (Sızıntılı) | Dahil | Sızıntı etkisini göstermek | **Geçersiz** — erken uyarı olarak kullanılamaz | Doğrulandı |
| B (Gerçekçi) | Hariç | Erken uyarı potansiyelini test etmek | **Geçerli** — ancak performans düşük | Doğrulandı |

### 7.4 Performans Farkı

| Metrik | Senaryo A (sızıntılı) | Senaryo B (gerçekçi) | Fark |
|--------|:---------------------:|:--------------------:|:----:|
| R² (RF Regresyon) | 0.931 | 0.209 | −0.722 |
| AUC (RF Sınıflandırma) | 0.967 | 0.716 | −0.251 |
| Accuracy (RF) | 0.861 | 0.764 | −0.097 |
| Kaldı Recall (RF) | 0.842 | 0.263 | −0.579 |

**En çarpıcı fark:** Kaldı sınıfı recall'u 0.842'den 0.263'e düşmektedir. G1/G2 bilgisi olmadan model riskli öğrencileri neredeyse tamamen kaçırmaktadır.

### 7.5 Makale İçin Değerlendirme

- Senaryo A sonuçları yalnızca "sızıntı etkisini göstermek" amacıyla sunulmalıdır.
- Makalenin ana bulguları **Senaryo B** üzerine kurulmalıdır.
- Senaryo A'nın yüksek performansı "başarı" olarak sunulmamalıdır.

---

## 8. Modelleme Sonuçları: Proje Gerçekten Ne Buldu?

### 8.1 Regresyon Sonuçları [Doğrulandı]

#### Senaryo A: G1/G2 Dahil (32 öznitelik)

| Model | MAE | RMSE | R² |
|-------|:---:|:----:|:--:|
| Linear Regression | 0.665 | 0.888 | 0.918 |
| Ridge (α=1.0) | 0.667 | 0.890 | 0.918 |
| Decision Tree (d=5) | 0.637 | 0.890 | 0.918 |
| **Random Forest (n=100)** | **0.596** | **0.816** | **0.931** |

#### Senaryo B: G1/G2 Hariç (30 öznitelik)

| Model | MAE | RMSE | R² |
|-------|:---:|:----:|:--:|
| Linear Regression | 2.291 | 2.775 | 0.201 |
| Ridge (α=1.0) | 2.290 | 2.773 | 0.202 |
| Decision Tree (d=5) | 2.503 | 3.006 | 0.062 |
| **Random Forest (n=100)** | **2.251** | **2.760** | **0.209** |

### 8.2 Sınıflandırma Sonuçları — Per-Class Detay [Doğrulandı]

#### Senaryo A: G1/G2 Dahil

| Model | Accuracy | AUC | Kaldı Recall | Geçti Recall |
|-------|:--------:|:---:|:------------:|:------------:|
| Logistic Regression | 0.875 | 0.947 | 0.895 | 0.868 |
| Decision Tree | 0.875 | 0.897 | **0.947** | 0.849 |
| Random Forest | 0.861 | **0.967** | 0.842 | 0.868 |

#### Senaryo B: G1/G2 Hariç — ERKİN UYARI SENARYOSU

| Model | Accuracy | AUC | Kaldı Recall | Geçti Recall | Kaldı F1 |
|-------|:--------:|:---:|:------------:|:------------:|:--------:|
| Logistic Regression | 0.681 | 0.627 | 0.211 | 0.849 | 0.258 |
| Decision Tree | 0.722 | 0.654 | 0.316 | 0.868 | 0.375 |
| **Random Forest** | **0.764** | **0.716** | **0.263** | **0.943** | **0.370** |

**Kritik gözlem:** Senaryo B'de **hiçbir model** Kaldı sınıfı için 0.32'nin üzerinde recall elde edememiştir. En yüksek Kaldı recall Decision Tree'ye aittir (0.316), Random Forest'a değil (0.263).

**Erken uyarı açısından:** Senaryo B'de en iyi Kaldı recall Decision Tree'den gelmekle birlikte, bu değer de (%31.6) erken uyarı için **yeterli değildir.**

### 8.3 Çapraz Doğrulama [Kısmen doğrulandı]

Notebook'ta yalnızca **5-Fold Regresyon CV** (R², G1/G2 hariç) mevcuttur:

| Model | R² Ortalaması | Std |
|-------|:-------------:|:---:|
| Linear Regression | 0.096 | 0.129 |
| Decision Tree (d=5) | −0.215 | 0.151 |
| Random Forest (n=100) | 0.099 | 0.102 |

**Yorum:** CV sonuçları, tek split'ten elde edilen R² = 0.209 değerinin bile **istikrarsız** olduğunu göstermektedir. 5-fold ortalaması yalnızca 0.099'dur. Model performansı split'e bağlı olarak büyük değişkenlik göstermektedir.

### 8.4 Öznitelik Önemi [Doğrulandı]

Random Forest sınıflandırıcı (Gini impurity, G1/G2 hariç, tek split):

| Sıra | Değişken | Önem |
|:----:|----------|:----:|
| 1 | absences | 0.1099 |
| 2 | failures | 0.0707 |
| 3 | goout | 0.0610 |
| 4 | age | 0.0534 |
| 5 | Mjob | 0.0487 |
| 6 | health | 0.0472 |
| 7 | Medu | 0.0443 |
| 8 | famrel | 0.0440 |
| 9 | freetime | 0.0390 |
| 10 | Walc | 0.0387 |

---

## 9. Feature Importance ve Değişkenlerin Bulgusal Anlamı

### 9.1 Önem Kaynağı ve Güvenilirlik

| Boyut | Değer |
|-------|-------|
| Model | Random Forest Classifier (n=100, random_state=42) |
| Senaryo | G1/G2 hariç |
| Yöntem | Gini impurity (varsayılan) |
| Hesaplama | Tek train/test split üzerinden |
| CV ile stabilite kontrolü | **Yapılmamış** |
| Permutation importance | **Yapılmamış** |

> **Uyarı:** Öznitelik önemi yalnızca tek bir split üzerinden hesaplanmıştır. Farklı split'lerde sıralama değişebilir. Bu değerler "kesin" olarak değil "gösterge niteliğinde" olarak kullanılmalıdır.

### 9.2 Önemli Değişkenlerin Detaylı Analizi

| Değişken | Önem | Olası Yorum | Nedensellik Uyarısı | Erken Uyarı Kullanımı |
|----------|:----:|-------------|---------------------|----------------------|
| absences | 0.110 | Devamsızlık, motivasyon düşüklüğü veya dışsal engellerin göstergesi olabilir | Nedensel değil — ters nedensellik mümkün (başarısız olacak öğrenci devamsızlık yapıyor olabilir) | Uygun — dönem başında bile gözlenebilir |
| failures | 0.071 | Önceki akademik başarısızlık, gelecek başarısızlık riskinin güçlü bir göstergesi | Nedensel değil — kalıcı dezavantajları yansıtıyor olabilir | Uygun — kayıt anında mevcuttur |
| goout | 0.061 | Sosyal aktivite düzeyi, çalışma disiplininin tersine bir proxy olabilir | Nedensel değil — korelasyonel | Uygun — anket ile toplanabilir |
| age | 0.053 | Yaş, sınıf tekrarı veya geç başlama ile ilişkili olabilir | Nedensel değil — yaşın kendisi değil, yaşla korelasyonlu faktörler etkili | Uygun — kayıt anında mevcuttur |
| Mjob | 0.049 | Anne mesleği, ev ortamı ve destekle ilişkili olabilir | Nedensel değil — sosyoekonomik proxy | Dikkatli — eşitlik kaygısı |
| health | 0.047 | Sağlık durumu, devamsızlık ve konsantrasyonla ilişkili olabilir | Nedensel değil — self-report bias | Uygun — anket ile toplanabilir |
| Medu | 0.044 | Anne eğitim düzeyi, akademik destek kapasitesinin göstergesi olabilir | Nedensel değil — sosyoekonomik gradyan | Dikkatli — eşitsizlik kodlama riski |
| famrel | 0.044 | Aile ilişki kalitesi, duygusal destek ile ilişkili olabilir | Nedensel değil — ölçüm subjektif | Uygun — anket ile toplanabilir |
| freetime | 0.039 | Boş zaman, akademik zamana ayrılan kaynakla ters ilişkili olabilir | Nedensel değil | Uygun |
| Walc | 0.039 | Hafta sonu alkol tüketimi, risk davranışları kümesinin bir parçası olabilir | Nedensel değil — risk davranışı proxy'si | Dikkatli — stigmatizasyon riski |

### 9.3 Korelasyon vs Öznitelik Önemi Tutarsızlığı

| Değişken | G3 ile Pearson r | RF Önem Sırası | Yorum |
|----------|:---:|:---:|--------|
| failures | −0.294 | 2 | Hem korelasyon hem RF'de güçlü |
| absences | −0.213 | **1** | Korelasyonda orta, RF'de birinci — doğrusal olmayan ilişki |
| Medu | +0.190 | 7 | Tutarlı orta düzey |
| goout | −0.177 | 3 | RF'de korelasyondan daha yüksek sırada |

absences değişkeninin korelasyonda 3. sırada olmasına rağmen RF'de 1. sırada olması, bu değişkenin G3 ile **doğrusal olmayan** ve **etkileşimli** bir ilişkiye sahip olduğunu düşündürmektedir.

---

## 10. Hedefle Uyum Analizi: İddia Edilen Şey Yapıldı mı?

| İddia / Hedef | Projede Yapılan | Bulgular | Uyum | Makalede Nasıl Yazılmalı? |
|---------------|-----------------|----------|:----:|--------------------------|
| Akademik başarı ML ile tahmin edilebilir | Regresyon + sınıflandırma modelleri eğitildi | G1/G2 ile R²=0.93; hariç R²=0.21 | **Kısmen uyumlu** | "Sınırlı düzeyde tahmin edilebilir; G1/G2 olmadan açıklama gücü düşüktür" |
| Sosyoekonomik faktörler başarıyı açıklar | Öznitelik önemi hesaplandı | absences, failures, goout en önemli — bunlar sosyoekonomik değil davranışsal | **Zayıf uyumlu** | "Davranışsal faktörler (devamsızlık, önceki başarısızlık) sosyoekonomik faktörlerden daha belirleyicidir" |
| Erken uyarı sistemi geliştirildi | Sınıflandırma modeli eğitildi | Kaldı recall = 0.26 — riskli öğrencilerin %74'ü kaçırılıyor | **Uyumlu değil** | "Erken uyarı **potansiyeli** değerlendirilmiştir; mevcut model operasyonel kullanım için yetersizdir" |
| Riskli öğrenciler tespit edildi | RF sınıflandırıcı çalıştırıldı | 19 Kaldı öğrenciden yalnızca 5'i tespit edildi | **Uyumlu değil** | "Model Kaldı sınıfı tespitinde yetersiz kalmıştır" |
| G1/G2 sızıntı etkisi gösterildi | İki senaryo karşılaştırıldı | R² farkı: 0.93 → 0.21; AUC farkı: 0.97 → 0.72 | **Uyumlu** | "Veri sızıntısı etkisi açıkça kanıtlanmıştır" |
| Random Forest en iyi modeldir | 3 model karşılaştırıldı | RF en yüksek accuracy ve AUC — ama en yüksek Kaldı recall DT'ye ait | **Kısmen uyumlu** | "RF genel doğrulukta lider; Kaldı tespitinde DT kısmen daha iyi (0.316 vs 0.263)" |
| Öznitelik önemi anlamlı prediktörler gösterir | Gini importance hesaplandı | absences, failures, goout en önemli | **Uyumlu** | "Devamsızlık ve önceki başarısızlık, modelin en çok kullandığı değişkenlerdir" |
| Etik/fairness sorunları değerlendirildi | Betimsel istatistikler (sex, address, Medu) | Nicel fairness metrikleri hesaplanmadı | **Zayıf uyumlu** | "Etik riskler tartışılmış ancak nicel fairness analizi yapılmamıştır" |

---

## 11. Asıl Bulduğumuz Şey Nedir?

### 11.1 En Güçlü ve Savunulabilir Bulgu

**Veri sızıntısının dramatik etkisi.** G1/G2 dahil/hariç karşılaştırması, makine öğrenmesi çalışmalarında metodolojik titizliğin ne denli kritik olduğunu somut ve tekrarlanabilir biçimde göstermektedir. Bu bulgu:
- Kolayca anlaşılır
- Nicel olarak kanıtlanmıştır (R² farkı: 0.722)
- Pedagojik değeri yüksektir
- Makale için güçlü bir tez oluşturur

### 11.2 Veri Sızıntısı Hakkında Ne Öğrendik?

- G1/G2 kullanıldığında model performansı "parlak" görünmekle birlikte, bu performans erken uyarı bağlamında anlamsızdır.
- Sızıntı kontrol edilmediğinde, araştırmacı "başarılı" bir model geliştirdiğini sanabilir — aslında gelecekteki bilgiyi kullanmaktadır.
- Bu, eğitim veri madenciliği literatüründe yaygın bir hatadır ve projenin bunu açıkça göstermesi değerlidir.

### 11.3 Erken Uyarı Hakkında Ne Öğrendik?

- Mevcut değişkenler (sosyoekonomik + davranışsal) ile **erken uyarı mümkün ancak yetersizdir.**
- Kaldı sınıfı recall'u (%26.3) operasyonel bir sistem için çok düşüktür.
- Genel doğruluk (%76.4) **yanıltıcıdır** — model çoğunlukla "Geçti" dediği için bu değer yüksektir.
- Gerçek bir erken uyarı sistemi Kaldı recall'unu **en az %60–70'e** çıkarmalıdır.

### 11.4 Model Metrikleri Hakkında Ne Öğrendik?

- Accuracy, dengesiz sınıf dağılımında **yanıltıcı bir metrik** olabilir.
- Pozitif sınıf tanımı, recall yorumlamasını temelden değiştirir.
- Erken uyarı bağlamında **azınlık sınıfı (Kaldı) recall'u** en kritik metriktir.
- AUC daha dengeli bir gösterge olmakla birlikte, 0.716 değeri "kabul edilebilir" sınırda kalmaktadır.

### 11.5 Ne Kanıtlanamadı?

- Sosyoekonomik değişkenlerin akademik başarıyı "belirlediği" kanıtlanamamıştır.
- Başarılı bir erken uyarı sistemi geliştirildiği kanıtlanamamıştır.
- Hiçbir değişkenin başarıya "neden olduğu" kanıtlanamamıştır.
- Model performansının farklı okullara veya dönemlere genellenebileceği kanıtlanamamıştır.

### 11.6 Rafine Edilmiş Tez Önerisi

> "Makine öğrenmesi, akademik başarı tahmini için belirli düzeyde sinyal üretebilmektedir; ancak G1/G2 gibi zaman-sızıntısı yaratan değişkenler çıkarıldığında tahmin gücü ciddi biçimde düşmekte ve özellikle riskli öğrenci tespitinde (Kaldı sınıfı recall = %26) model yetersiz kalmaktadır. Bu çalışma, erken uyarı sistemi değerlendirmelerinde (a) veri sızıntısı kontrolünün, (b) sınıf-bazlı metriklerin ve (c) azınlık sınıfı performansının genel doğruluktan daha kritik olduğunu somut biçimde göstermektedir."

---

## 12. Yanlış veya Fazla Güçlü İddialar

| Kaçınılması Gereken İfade | Neden Sorunlu? | Doğru Alternatif |
|--------------------------|----------------|-----------------|
| "Başarılı bir erken uyarı sistemi geliştirilmiştir." | Kaldı recall = %26; riskli öğrencilerin %74'ü kaçırılıyor | "Erken uyarı potansiyeli değerlendirilmiş; mevcut haliyle operasyonel kullanım için yetersizdir." |
| "Model riskli öğrencilerin %94'ünü tespit etmiştir." | Bu Geçti sınıfı recall'u; Kaldı recall yalnızca %26 | "Model geçen öğrencileri %94 doğrulukla tanımlamakta; başarısız öğrenci tespitinde (%26) yetersiz kalmaktadır." |
| "%76 doğruluk ile güvenilir tahmin sağlanmıştır." | Sınıf dengesizliği nedeniyle accuracy yanıltıcı | "Genel doğruluk %76 olmakla birlikte, bu değer sınıf dengesizliği nedeniyle model başarısını yansıtmamaktadır." |
| "Devamsızlık başarısızlığa neden olur." | Nedensel çıkarım yapılamaz; ters nedensellik mümkün | "Devamsızlık, akademik başarı ile güçlü bir prediktif ilişki göstermektedir; nedensel yorum yapılamaz." |
| "Sosyoekonomik değişkenler başarıyı belirler." | Korelasyon ≠ nedensellik; üstelik en önemli değişkenler davranışsal | "Davranışsal ve sosyoekonomik değişkenler akademik başarı ile ilişki göstermektedir." |
| "Random Forest kesin olarak en iyi modeldir." | Kaldı recall açısından DT daha iyi; farklı metrikler farklı sonuç verir | "RF genel doğruluk ve AUC açısından en iyi performansı göstermekle birlikte, Kaldı recall'unda DT kısmen daha iyidir." |
| "R² = 0.93 ile yüksek doğrulukta tahmin yapılmıştır." | Bu sızıntılı senaryoya ait | "G1/G2 dahil edildiğinde R² = 0.93; bu değer veri sızıntısı içerdiğinden erken uyarı açısından geçerli değildir." |
| "10-katlı çapraz doğrulama ile stabilite kanıtlanmıştır." | Notebook'ta sınıflandırma CV yok; regresyon CV'si R² ≈ 0.10 gösteriyor | "5-katlı regresyon CV'si istikrarsız sonuçlar göstermiştir (R² ort = 0.10). Sınıflandırma CV'si yapılmamıştır." |

---

## 13. Makalede Güvenle Kullanılabilecek Bulgular

- G1/G2 dahil edildiğinde Random Forest regresyon modeli R² = 0.931 değerine ulaşmıştır. [Doğrulandı]
- G1/G2 çıkarıldığında en iyi regresyon modeli R² = 0.209'a düşmüştür. [Doğrulandı]
- R²'deki 0.722 puanlık fark, modelin açıklama gücünün büyük kısmının ara notlardan geldiğini göstermektedir. [Doğrulandı]
- G1/G2 dahil sınıflandırma AUC = 0.967; hariç tutulduğunda AUC = 0.716'ya düşmektedir. [Doğrulandı]
- G1/G2 hariç senaryoda Kaldı (at-risk) sınıfı recall değeri %26.3'tür. [Doğrulandı]
- Model riskli öğrencilerin yaklaşık dörtte üçünü kaçırmaktadır. [Doğrulandı]
- Genel doğruluk (%76.4) sınıf dengesizliği nedeniyle erken uyarı başarısını temsil etmemektedir. [Doğrulandı]
- Random Forest öznitelik öneminde devamsızlık (0.110) ve önceki başarısızlık (0.071) en yüksek değerleri almıştır. [Doğrulandı]
- Davranışsal değişkenler (absences, failures, goout) sosyoekonomik değişkenlerden daha belirleyicidir. [Doğrulandı]
- Veri setinde eksik değer veya mükerrer satır bulunmamaktadır. [Doğrulandı]
- G3 = 0 olan 38 öğrenci filtreleme sonrası çıkarılmış, 357 öğrenci üzerinde çalışılmıştır. [Doğrulandı]
- G1 ve G2 değişkenleri G3 ile sırasıyla r = 0.892 ve r = 0.966 korelasyon göstermektedir. [Doğrulandı]
- Sınıf dağılımı dengesizdir: %74.2 Geçti, %25.8 Kaldı. [Doğrulandı]
- Hiperparametre optimizasyonu uygulanmamıştır. [Doğrulandı]
- XGBoost, SHAP, K-Means, GridSearchCV proje dosyalarında uygulanmamıştır. [Doğrulandı]
- Nicel fairness analizi yapılmamıştır; yalnızca betimsel karşılaştırmalar mevcuttur. [Doğrulandı]
- 5-katlı regresyon CV, G1/G2 hariç senaryoda ortalama R² = 0.099 vermiştir. [Doğrulandı]

---

## 14. Makalenin Doğru Konumlandırması

### Değerlendirilen Seçenekler

| Konumlandırma | Uygunluk | Gerekçe |
|---------------|:--------:|---------|
| A. "Başarılı erken uyarı sistemi" | ❌ | Kaldı recall %26 — başarılı denemez |
| B. "Akademik başarı tahmin modeli" | ⚠️ | Kısmen uygun ama "model" vurgulu bir başlık fazla güçlü |
| C. "Sızıntı-farkındalıklı ML değerlendirmesi" | ✅ | Projenin en güçlü katkısıyla uyumlu |
| D. "Öznitelik analizi" | ⚠️ | Kısmen yapıldı ama ana odak değil |
| E. Hibrit | ✅✅ | En uygun |

### Önerilen Konumlandırma

> **"Veri sızıntısı farkındalığıyla akademik başarı tahmini: Erken uyarı sistemi potansiyelinin ve sınırlılıklarının değerlendirilmesi"**

Bu konumlandırma:
- "Başarılı bir sistem geliştirdik" demez — "potansiyeli ve sınırlılıkları değerlendirdik" der
- Veri sızıntısı farkındalığını öne çıkarır (en güçlü bulgu)
- Erken uyarı motivasyonunu korur
- Sınırlılıkları açıkça kabul eder

### Önerilen Makale Başlığı (Türkçe)

> "Akademik Başarı Tahmininde Veri Sızıntısı Farkındalığı: Makine Öğrenmesi ile Erken Uyarı Potansiyelinin ve Sınıf-Bazlı Performans Sınırlılıklarının Değerlendirilmesi"

---

## 15. Giriş Bölümü İçin Problem Tanımı Önerisi

Akademik başarısızlık, eğitim sistemlerinin en temel sorunlarından biridir. Başarısızlık riski taşıyan öğrencilerin erken aşamada tespit edilmesi, zamanında müdahale fırsatı yaratarak hem bireysel hem kurumsal düzeyde kayıpları azaltma potansiyeli taşımaktadır. Ancak geleneksel yöntemlerle bu tespit, genellikle dönem sonu sınav sonuçlarının açıklanmasıyla — yani müdahale için çok geç kalındığında — gerçekleşmektedir.

Makine öğrenmesi, öğrencilerin sosyoekonomik, ailesel ve davranışsal verilerinden yararlanarak dönem başında veya erken aşamada risk sinyalleri üretme potansiyeli sunmaktadır. Ancak bu alandaki çalışmaların değerlendirilmesinde kritik metodolojik tuzaklar bulunmaktadır. Birincisi, ara dönem notları (G1, G2) gibi değişkenlerin modele dahil edilmesi veri sızıntısı (temporal data leakage) yaratarak performansı yapay biçimde şişirebilir. İkincisi, genel doğruluk (accuracy) gibi toplu metrikler, sınıf dengesizliği durumunda yanıltıcı sonuçlar üretebilir — bir model %76 doğruluk gösterebilir ancak riskli öğrencilerin yalnızca %26'sını tespit ediyor olabilir.

Bu çalışma, UCI Student Performance veri seti üzerinde (a) veri sızıntısı kontrollü iki senaryoda akademik başarı tahmininin fizibilitesini incelemeyi, (b) genel performans metriklerinin yanı sıra sınıf-bazlı (özellikle at-risk/Kaldı sınıfı) metrikleri raporlamayı, ve (c) hangi sosyoekonomik ve davranışsal değişkenlerin tahmin gücüne en çok katkı sağladığını belirlemeyi amaçlamaktadır.

---

## 16. Yöntem Bölümü İçin Netleştirilmiş Metodoloji Özeti

### Veri Seti

UCI Student Performance Dataset (Cortez & Silva, 2008) Matematik alt veri seti kullanılmıştır. 395 öğrenci ve 33 değişken içeren veri setinden G3 = 0 olan 38 öğrenci (muhtemel okul terk/devamsızlık) çıkarılarak 357 öğrenci üzerinde çalışılmıştır.

### Hedef Değişken

İkili sınıflandırma: G3 ≥ 10 → Geçti (1), G3 < 10 → Kaldı (0). Regresyon: Sürekli G3 (0–20).

### Deney Tasarımı

İki senaryo karşılaştırılmıştır:
- **Senaryo A (sızıntılı):** 32 öznitelik (G1, G2 dahil) — sızıntı etkisini göstermek amacıyla.
- **Senaryo B (gerçekçi):** 30 öznitelik (G1, G2 hariç) — erken uyarı senaryosu.

### Ön İşleme

Kategorik değişkenler LabelEncoder ile kodlanmış, tüm öznitelikler StandardScaler ile standardize edilmiştir. Eğitim-test bölmesi %80/%20 oranında, sınıflandırma görevinde stratified olarak yapılmıştır (random_state=42).

### Modeller

Regresyon: Linear Regression, Ridge (α=1.0), Decision Tree (max_depth=5), Random Forest (n_estimators=100).
Sınıflandırma: Logistic Regression (max_iter=500), Decision Tree (max_depth=5), Random Forest (n_estimators=100).
Tüm modeller varsayılan hiperparametreler ile çalıştırılmış; sistematik optimizasyon yapılmamıştır.

### Değerlendirme Metrikleri

Regresyon: MAE, RMSE, R². Sınıflandırma: Accuracy, ROC-AUC, ve her iki sınıf için ayrı ayrı Precision, Recall, F1. Öznitelik önemi: Gini impurity bazlı Random Forest importance.

---

## 17. Bulgular Bölümü İçin Netleştirilmiş Bulgusal Özet

### Veri Sızıntısı Etkisi

G1/G2 değişkenleri dahil edildiğinde regresyon R² = 0.931, sınıflandırma AUC = 0.967 değerlerine ulaşılmıştır. Bu değişkenler çıkarıldığında R² = 0.209, AUC = 0.716'ya düşmüştür. Bu %78'lik R² kaybı, model performansının büyük kısmının ara dönem notlarından — yani erken uyarı bağlamında mevcut olmayan bilgiden — kaynaklandığını göstermektedir.

### G1/G2 Hariç Performans (Erken Uyarı Senaryosu)

En yüksek genel doğruluk Random Forest'a aittir (%76.4). Ancak sınıf-bazlı analiz, modelin Geçti sınıfını %94.3 recall ile tespit ederken, Kaldı (at-risk) sınıfını yalnızca %26.3 recall ile tespit edebildiğini göstermektedir. Riskli öğrencilerin yaklaşık dörtte üçü model tarafından kaçırılmaktadır.

### Sınıf-Bazlı Metrik Sorunu

Bu sonuç, genel accuracy ve "yüksek recall" ifadelerinin yanıltıcı olabileceğini göstermektedir. Pozitif sınıf tanımı (1 = Geçti) nedeniyle, sklearn'in varsayılan recall hesaplaması Geçti sınıfına aittir. Erken uyarı bağlamında kritik olan Kaldı recall'u ayrıca ve açıkça raporlanmalıdır.

### Öznitelik Önemi

Random Forest sınıflandırıcının Gini impurity bazlı öznitelik öneminde devamsızlık (absences, 0.110) ve önceki başarısızlık (failures, 0.071) en yüksek değerleri almıştır. Bu değişkenler davranışsal kategoriye aittir; sosyoekonomik değişkenler (Medu, Fedu) görece daha düşük önem değerleri göstermiştir. Bu sonuç, doğrudan gözlenebilir davranışsal göstergelerin, yapısal değişkenlerden daha bilgilendirici olduğuna işaret etmektedir.

### Çapraz Doğrulama ve Stabilite

5-katlı regresyon CV'si (G1/G2 hariç) ortalama R² = 0.099 değeri üretmiş olup, tek split'ten elde edilen R² = 0.209 değerinin istikrarsız olduğunu göstermektedir. Bu, modelin tahmin gücünün belirli train/test bölmelerine hassas olduğu anlamına gelir.

---

## 18. Sonuç Bölümü İçin Ana Mesaj

Bu çalışma, UCI Student Performance veri seti üzerinde sosyoekonomik, ailesel ve davranışsal değişkenlerle akademik başarı tahmininin fizibilitesini değerlendirmiş ve üç temel sonuca ulaşmıştır.

**Birincisi**, veri sızıntısı kontrolü kritiktir. G1/G2 değişkenleri modele dahil edildiğinde performans yapay biçimde şişmekte (R² = 0.93, AUC = 0.97); çıkarıldığında gerçekçi performans düzeyi ortaya çıkmaktadır (R² = 0.21, AUC = 0.72). Bu karşılaştırma, eğitim veri madenciliği çalışmalarında temporal leakage'ın önemini somut biçimde kanıtlamaktadır.

**İkincisi**, genel performans metrikleri yanıltıcı olabilir. Model %76.4 genel doğruluk göstermekle birlikte, erken uyarı hedefi açısından kritik olan Kaldı (at-risk) sınıfı recall'u yalnızca %26.3'tür. Bu, riskli öğrencilerin büyük çoğunluğunun kaçırıldığı anlamına gelir ve modelin mevcut haliyle operasyonel bir erken uyarı sistemi olarak kullanılmasının yeterli olmadığını göstermektedir.

**Üçüncüsü**, sosyoekonomik ve davranışsal değişkenler sınırlı ancak sıfır olmayan bir tahmin gücü sunmaktadır. Devamsızlık ve önceki başarısızlık en güçlü prediktörler olarak öne çıkmakla birlikte, bu değişkenler tek başına güvenilir bir risk tespiti için yeterli değildir.

Sonuç olarak, makine öğrenmesi akademik başarı tahmini için potansiyel taşımakla birlikte, gerçek bir erken uyarı sistemine dönüştürülmesi için (a) sınıf dengesizliği adreslenmelidir (class_weight, eşik optimizasyonu), (b) sınıf-bazlı metrikler merkezde olmalıdır, (c) çapraz doğrulama ile stabilite kanıtlanmalıdır, (d) dış doğrulama yapılmalıdır ve (e) etik kaygılar nicel biçimde değerlendirilmelidir. Bu çalışma, bir "başarılı sistem" iddiası değil, metodolojik farkındalık katkısı olarak konumlandırılmalıdır.

---

## 19. Eksikler ve Bir Sonraki Adım Önerileri

| # | Eksik / Sorun | Etkisi | Önerilen Çözüm | Öncelik |
|:-:|---------------|--------|----------------|:-------:|
| 1 | Pozitif sınıf yanlış tanımlanmış (1=Geçti) | Erken uyarı hedefiyle çelişki; recall yorumlama hatası | Kaldı sınıfını (0) hedef alarak metrikleri yeniden hesaplamak veya pozitif sınıfı Kaldı olarak tanımlamak | **Yüksek** |
| 2 | class_weight kullanılmamış | Model çoğunluk sınıfına yöneliyor; Kaldı recall düşük | `class_weight='balanced'` veya özel ağırlıklar denemek | **Yüksek** |
| 3 | Karar eşiği optimize edilmemiş | Varsayılan 0.5 eşiği Kaldı tespitini zorlaştırıyor | Precision-Recall eğrisinden optimal eşik belirlemek | **Yüksek** |
| 4 | Sınıflandırma CV yapılmamış | Tek split'e dayalı sonuçlar; genelleme güvenilirliği düşük | StratifiedKFold (10-fold) ile sınıflandırma CV çalıştırmak | **Yüksek** |
| 5 | Makro/ağırlıklı metrikler yerine yalnızca accuracy | Sınıf dengesizliği maskeleniyor | Balanced accuracy, macro-F1, PR-AUC (azınlık sınıfı) raporlamak | **Yüksek** |
| 6 | Hiperparametre optimizasyonu yok | Suboptimal performans | GridSearchCV veya RandomizedSearchCV ile sistematik arama | Orta |
| 7 | LabelEncoder nominal değişkenlere uygulanmış | Yapay ordinallik yaratma riski | One-Hot Encoding ile karşılaştırma yapmak | Orta |
| 8 | Öznitelik önemi tek split'ten | Sıralama stabilitesi bilinmiyor | CV fold'ları üzerinden ortalama importance veya permutation importance | Orta |
| 9 | Portekizce veri seti üzerinde doğrulama yok | Genellenebilirlik kanıtlanmamış | Por veri seti üzerinde aynı pipeline'ı çalıştırmak | Orta |
| 10 | Nicel fairness analizi yok | Etik iddia somut kanıttan yoksun | sex/address/Medu grupları bazında Kaldı recall karşılaştırması | Orta |
| 11 | XGBoost/Gradient Boosting denenmemiş | Potansiyel performans artışı keşfedilmemiş | XGBoost + scale_pos_weight ile deneme | Orta |
| 12 | SHAP değerleri hesaplanmamış | Öznitelik önemi yorumu Gini ile sınırlı | SHAP ile açıklanabilirlik analizi | Düşük |
| 13 | K-Means profilleme yapılmamış | Keşifsel zenginlik eksik | Öğrenci kümeleme denemesi | Düşük |
| 14 | Resampling (SMOTE vb.) denenmemiş | Sınıf dengesizliği adreslenebilir | SMOTE veya BorderlineSMOTE ile deney | Düşük |

---

*Bu denetim raporu, proje dosyalarının sistematik incelenmesi ve kodun yeniden çalıştırılmasıyla üretilmiştir. Tüm metrik değerler random_state=42 ile tekrarlanabilir biçimde doğrulanmıştır. Denetim tarihi: 18 Mayıs 2026.*
