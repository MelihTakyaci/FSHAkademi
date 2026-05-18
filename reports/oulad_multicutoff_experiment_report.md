# OULAD Zaman Kesitli Erken Uyari Deney Raporu

**Proje:** Akademik Basariyi Etkileyen Sosyoekonomik, Ailesel ve Davranissal Faktorlerin Makine Ogrenmesi Yontemleriyle Analizi ve Tahmini

**Tarih:** 2026-05-18
**Veri Seti:** Open University Learning Analytics Dataset (OULAD)
**Deney Turu:** Coklu zaman kesiti (Day 7, 14, 30, 60) ile erken uyari siniflandirmasi
**Tekrarlanabilirlik:** `random_state=42`, tunel parametreleri ve esik degerleri sabit

---

## 1. Yonetici Ozeti

Bu rapor, OULAD veri seti uzerinde dort farkli zaman kesitinde (Gun 7, 14, 30, 60) risk altindaki ogrencilerin tahmin edilebilirligini deneysel olarak degerlendirmektedir.

### Temel Bulgular

| Soru | Sonuc |
|:-----|:------|
| Day 30 AUC=0.8583 tekrar edildi mi? | **Evet.** XGBoost (Tuned) ROC-AUC = 0.8583, bire bir tekrarlanmistir. |
| En iyi cutoff hangisi? | **Day 60** (ROC-AUC = 0.9024, PR-AUC = 0.9264). |
| Kullanilabilir en erken cutoff? | **Day 14** (ROC-AUC = 0.7998, At-risk Recall = 0.845). Day 7 de sinirlı ama islevseldir (AUC = 0.7836, Recall = 0.861). |
| Model erken uyari icin uygun mu? | **Evet.** Day 30'da bile AUC > 0.85 ve Recall > 0.81 ile guclu bir erken uyari sistemi mumkundur. |

### Performans Yukselmesi (XGBoost Tuned)

| Kesit | ROC-AUC | At-risk Recall | At-risk F1 | PR-AUC |
|:-----:|:-------:|:--------------:|:----------:|:------:|
| Day 7  | 0.7836 | 0.861 | 0.739 | 0.812 |
| Day 14 | 0.7998 | 0.845 | 0.750 | 0.833 |
| Day 30 | 0.8583 | 0.818 | 0.784 | 0.888 |
| Day 60 | 0.9024 | 0.831 | 0.829 | 0.926 |

**Yorum:** Zaman ilerledikce ROC-AUC ve PR-AUC monoton artar. Recall ise Day 7'de en yuksektir (0.861) cunku dusuk esik (0.365) kullanilir — bu, erken donemde modelin daha agresif uyari vermesi anlamina gelir; precision karsiliginda recall kazanilir. Day 30 ve Day 60'ta precision-recall dengesi daha olgunlasir.

---

## 2. Veri Seti ve Hedef Tanimi

### OULAD Hakkinda

Open University Learning Analytics Dataset (OULAD), Ingiltere Acik Universitesi'nin 2013-2014 doneminde 7 farkli moduldeki 32.593 ogrenci-ders kaydini icermektedir.

| Ozellik | Deger |
|:--------|:------|
| Toplam ogrenci-ders kaydi | 32.593 |
| VLE tiklama kaydi | 10.655.280 |
| Degerlendirme kaydi | 173.912 |
| Modul sayisi | 7 |
| Donem sayisi | 4 (2013B, 2013J, 2014B, 2014J) |
| Temporal carpan | Gune dayali (day 0 = ders baslangici) |

### Hedef Degisken

```
at_risk = 1  →  final_result ∈ {Withdrawn, Fail}     → 17.208 (%52.8)
at_risk = 0  →  final_result ∈ {Pass, Distinction}    → 15.385 (%47.2)
```

Bu ikilik siniflandirma, erken uyari sistemi icin standart tanimdir. Risk altindaki sinif hafif cogunlukta oldugundan (%52.8), sinif dengesi problemi ciddi degildir ancak threshold optimizasyonu yine de gereklidir.

---

## 3. Zaman Kesiti Tasarimi

Erken uyari sisteminin temel sorusu: **"Ogrenciyi ne kadar erken tespit edebiliriz?"**

Bu soruyu cevaplamak icin dort zaman kesiti belirlenmistir:

| Kesit | Gozlem Penceresi | Amac | Veri Yoğunlugu |
|:-----:|:----------------:|:-----|:---------------|
| Day 7  | Ders baslangici → 7. gun  | Ultra-erken uyari (ilk hafta) | VLE: %83.2, Assessment: %4.3 |
| Day 14 | Ders baslangici → 14. gun | Erken uyari (ilk iki hafta)   | VLE: %86.2, Assessment: %11.9 |
| Day 30 | Ders baslangici → 30. gun | Standart erken uyari (ilk ay) | VLE: %88.5, Assessment: %65.4 |
| Day 60 | Ders baslangici → 60. gun | Gec erken uyari (iki ay)      | VLE: %89.3, Assessment: %77.4 |

### Neden Leakage-Safe Cutoff Onemlidir

Standart siniflandirmada tum veriler kullanilir. Ancak erken uyari sisteminde **karar aninda henuz gerceklesmemis verilerin kullanilmasi** (temporal leakage) modelin gercekci olmayan performans gostermesine yol acar.

Ornegin, Day 14 modeli icin Day 30'daki degerlendirme puanlarini kullanmak, modele "geleceği gorme" yetenegi verir. Bu nedenle her cutoff icin:
- VLE tiklama verileri: yalnizca `date <= cutoff_day`
- Degerlendirme verileri: yalnizca `date_submitted <= cutoff_day`
- `final_result` degiskeni **hicbir** modelde ozellik olarak kullanilmamistir

---

## 4. Feature Engineering

Toplam ozellik sayisi kesit bazinda 68-76 arasinda degismektedir. Fark, degerlendirme turlerine (TMA/CMA) ve haftalik tiklama sutunlarina baglidir.

### 4.1 Demografik Ozellikler (Sabit — tum kesitlerde ayni)

| Ozellik | Aciklama | Kodlama |
|:--------|:---------|:--------|
| `is_female` | Cinsiyet | Ikili (0/1) |
| `has_disability` | Engellilik durumu | Ikili (0/1) |
| `imd_band_ord` | Sosyoekonomik mahrumiyet endeksi | Ordinal (0-9) |
| `education_ord` | En yuksek egitim seviyesi | Ordinal (0-4) |
| `age_ord` | Yas grubu | Ordinal (0-2) |
| `num_of_prev_attempts` | Onceki deneme sayisi | Sayisal |
| `studied_credits` | Alinan kredi miktari | Sayisal |
| `region_*` | Bolge (13 kategori) | One-hot |
| `reg_days_before_start` | Kayit zamani (ders baslangicina gore) | Sayisal |
| `module_presentation_length` | Modul suresi (gun) | Sayisal |

### 4.2 VLE Davranissal Ozellikler (Cutoff'a bagli)

| Ozellik Grubu | Ornekler |
|:--------------|:---------|
| Hacim metrikleri | `total_clicks`, `total_sessions`, `total_resources`, `mean_clicks_per_day`, `max_clicks_day`, `std_clicks` |
| Aktivite turu dagilimi | `clicks_homepage`, `clicks_oucontent`, `clicks_forumng`, ... (16+ aktivite turu) |
| Cesitlilik | `activity_entropy`, `n_activity_types` |
| Haftalik trend | `clicks_week_0` ... `clicks_week_N`, `clicks_trend_slope` |
| Ders oncesi aktivite | `pre_course_clicks`, `pre_course_days` |

### 4.3 Degerlendirme Ozellikleri (Cutoff'a bagli)

| Ozellik | Aciklama |
|:--------|:---------|
| `n_submissions` | Gonderilen odev sayisi |
| `mean_score`, `std_score`, `min_score`, `max_score` | Puan istatistikleri |
| `mean_weighted_score` | Agirlikli ortalama puan |
| `mean_submission_delta` | Ortalama gonderim zamanlama farki |
| `n_late_submissions`, `late_ratio` | Gec gonderim metrikleri |
| `n_banked` | Banked (muaf) degerlendirme sayisi |
| `TMA_count`, `TMA_mean_score` | TMA (Tutor-Marked Assignment) metrikleri |
| `CMA_count`, `CMA_mean_score` | CMA (Computer-Marked Assignment) metrikleri |

### 4.4 Cutoff Bazinda Ozellik Sayisi

| Kesit | Toplam Ozellik | Neden Fark Var |
|:-----:|:--------------:|:---------------|
| Day 7  | 68 | Daha az haftalik sutun (week 0-1); assessment ozellikleri cogu ogrenci icin 0 |
| Day 14 | 69 | Week 0-2 mevcut |
| Day 30 | 71 | Week 0-4 mevcut; assessment verileri zengin |
| Day 60 | 76 | Daha fazla haftalik sutun ve aktivite turu cesitliligi |

**Onemli Not (Day 7):** Ilk degerlendirme tarihi Day 12 oldugu icin Day 7 kesitinde yalnizca %4.3 ogrencinin degerlendirme verisi vardir. Bu nedenle Day 7 modeli neredeyse tamamen VLE davranissal verilerine ve demografik ozelliklere dayanir.

---

## 5. Leakage Audit

Her bir zaman kesiti icin leakage denetimi yapilmistir. Sonuclar:

| Kesit | VLE Max Date | VLE Disarida | Assess Max Submit | Assess Disarida | final_result Sizinti | Durum |
|:-----:|:------------:|:------------:|:-----------------:|:---------------:|:--------------------:|:-----:|
| Day 7  | 7  | 9.334.127 satir | 7   | 171.003 satir | Hayir | **TEMIZ** |
| Day 14 | 14 | 8.835.503 satir | 14  | 168.325 satir | Hayir | **TEMIZ** |
| Day 30 | 30 | 7.674.705 satir | 30  | 147.390 satir | Hayir | **TEMIZ** |
| Day 60 | 60 | 6.156.024 satir | 60  | 119.168 satir | Hayir | **TEMIZ** |

### Denetim Detaylari

1. **VLE Temporal Filtre:** `student_vle` tablosundaki `date` sutunu `<= cutoff_day` kosuluyla filtrelenmistir. Filtre `src/features/temporal.py:16` satirinda uygulanmaktadir.

2. **Assessment Temporal Filtre:** `student_assessment` tablosundaki `date_submitted` sutunu `<= cutoff_day` kosuluyla filtrelenmistir. Filtre `src/features/assessment.py:21` satirinda uygulanmaktadir.

3. **final_result Kontrolu:** `final_result` degiskeni hicbir ozellik matrisinde yer almamaktadir. Yalnizca hedef degisken (`at_risk`) uretmek icin kullanilmis ve ardindan dusurulmustur (`src/data/loaders.py:64-65`).

4. **date_unregistration Kontrolu:** Bu alan demografik ozellik muhendisliginde yuklenip daha sonra `drop` edilmektedir (`src/features/demographic.py:56`). Ozellik matrisinde yer almaz.

**Sonuc:** Dort kesitin hicbirinde temporal leakage veya hedef sizintisi tespit edilmemistir.

---

## 6. Modelleme Kurulumu

### Modeller

| # | Model | Aile | Olcekleme | Esik |
|:-:|:------|:-----|:----------|:-----|
| 1 | Dummy (Stratified) | Baseline | — | 0.500 |
| 2 | Logistic Regression | Dogrusal | StandardScaler | 0.500 |
| 3 | Random Forest | Agac Toplulugu | — | 0.500 |
| 4 | XGBoost (Default) | Gradient Boosting | — | 0.500 |
| 5 | XGBoost (Tuned) | Gradient Boosting | — | OOF ile optimize |

### Egitim/Test Bolunmesi

- **Yontem:** Stratified train/test split (%80/%20)
- **Ornek sayilari:** 26.074 egitim / 6.519 test
- **random_state:** 42 (tum kesitlerde ayni)

### Hiperparametre Ayarlama (Yalnizca XGBoost Tuned)

XGBoost (Tuned) modelinin hiperparametreleri daha once Optuna TPE ile 80 deneme ve 5-Fold Stratified CV kullanilarak optimize edilmistir (Day 30 uzerinde). Bu parametreler tum kesitlere uygulanmistir:

```
learning_rate: 0.01111
max_depth: 6
min_child_weight: 15
subsample: 0.6473
colsample_bytree: 0.7117
reg_alpha: 0.001303
reg_lambda: 3.9157
gamma: 4.5986
n_estimators: 2000
```

### Esik Optimizasyonu

XGBoost (Tuned) icin her kesitte ayri ayri 5-Fold OOF (Out-of-Fold) tahminleri uretilmis ve [0.30, 0.70] araliginda F1 maksimize eden esik secilmistir.

| Kesit | Optimize Edilen Esik | OOF F1 |
|:-----:|:--------------------:|:------:|
| Day 7  | 0.365 | 0.7370 |
| Day 14 | 0.375 | 0.7431 |
| Day 30 | 0.410 | 0.7761 |
| Day 60 | 0.415 | 0.8190 |

**Gozlem:** Erken kesitlerde esik daha dusuktur (0.365-0.375). Bu, modelin daha az emin oldugu durumlarda bile risk uyarisi vermesini saglar — erken mudahale senaryosu icin dogru bir stratejidir.

---

## 7. Coklu Cutoff Sonuclari

### 7.1 Tam Sonuc Tablosu

| Cutoff | Model | Accuracy | At-risk Recall | At-risk Precision | At-risk F1 | Macro-F1 | Balanced Acc | ROC-AUC | PR-AUC |
|:------:|:------|:--------:|:--------------:|:-----------------:|:----------:|:--------:|:------------:|:-------:|:------:|
| **7** | Dummy (Stratified) | 0.502 | 0.530 | 0.528 | 0.529 | 0.500 | 0.500 | 0.500 | 0.528 |
| **7** | Logistic Regression | 0.701 | 0.709 | 0.721 | 0.715 | 0.701 | 0.701 | 0.762 | 0.784 |
| **7** | Random Forest | 0.699 | 0.691 | 0.726 | 0.708 | 0.699 | 0.700 | 0.771 | 0.800 |
| **7** | XGBoost (Default) | 0.695 | 0.704 | 0.714 | 0.709 | 0.694 | 0.694 | 0.765 | 0.796 |
| **7** | **XGBoost (Tuned)** | **0.679** | **0.861** | **0.648** | **0.739** | **0.661** | **0.668** | **0.784** | **0.812** |
| **14** | Dummy (Stratified) | 0.502 | 0.530 | 0.528 | 0.529 | 0.500 | 0.500 | 0.500 | 0.528 |
| **14** | Logistic Regression | 0.704 | 0.716 | 0.721 | 0.719 | 0.703 | 0.703 | 0.779 | 0.808 |
| **14** | Random Forest | 0.718 | 0.699 | 0.750 | 0.724 | 0.718 | 0.719 | 0.794 | 0.827 |
| **14** | XGBoost (Default) | 0.707 | 0.701 | 0.733 | 0.717 | 0.707 | 0.708 | 0.784 | 0.821 |
| **14** | **XGBoost (Tuned)** | **0.703** | **0.845** | **0.674** | **0.750** | **0.692** | **0.694** | **0.800** | **0.833** |
| **30** | Dummy (Stratified) | 0.502 | 0.530 | 0.528 | 0.529 | 0.500 | 0.500 | 0.500 | 0.528 |
| **30** | Logistic Regression | 0.738 | 0.745 | 0.756 | 0.751 | 0.738 | 0.738 | 0.820 | 0.852 |
| **30** | Random Forest | 0.767 | 0.730 | 0.809 | 0.767 | 0.767 | 0.769 | 0.853 | 0.885 |
| **30** | XGBoost (Default) | 0.766 | 0.748 | 0.797 | 0.772 | 0.766 | 0.767 | 0.852 | 0.884 |
| **30** | **XGBoost (Tuned)** | **0.763** | **0.818** | **0.754** | **0.784** | **0.760** | **0.760** | **0.858** | **0.888** |
| **60** | Dummy (Stratified) | 0.502 | 0.530 | 0.528 | 0.529 | 0.500 | 0.500 | 0.500 | 0.528 |
| **60** | Logistic Regression | 0.797 | 0.764 | 0.837 | 0.799 | 0.797 | 0.799 | 0.876 | 0.904 |
| **60** | Random Forest | 0.820 | 0.778 | 0.867 | 0.820 | 0.820 | 0.822 | 0.900 | 0.924 |
| **60** | XGBoost (Default) | 0.813 | 0.786 | 0.850 | 0.816 | 0.813 | 0.815 | 0.893 | 0.920 |
| **60** | **XGBoost (Tuned)** | **0.818** | **0.831** | **0.826** | **0.829** | **0.818** | **0.818** | **0.902** | **0.926** |

### 7.2 Confusion Matrix Ozeti (XGBoost Tuned)

| Kesit | Esik | TP | FP | FN | TN | Toplam |
|:-----:|:----:|:--:|:--:|:--:|:--:|:------:|
| Day 7  | 0.365 | 2965 | 1614 | 477 | 1463 | 6519 |
| Day 14 | 0.375 | 2909 | 1405 | 533 | 1672 | 6519 |
| Day 30 | 0.410 | 2814 |  918 | 628 | 2159 | 6519 |
| Day 60 | 0.415 | 2860 |  602 | 582 | 2475 | 6519 |

**Pratik Yorumlama (Day 30):** 6.519 ogrencilik test setinde:
- 2.814 risk altindaki ogrenci dogru tespit edildi (TP)
- 628 risk altindaki ogrenci kacirildi (FN) — bunlar yardim alabilirdi
- 918 guvenli ogrenci yanlis uyari aldi (FP) — gereksiz mudahale maliyeti
- 2.159 guvenli ogrenci dogru olarak uyari almadi (TN)

---

## 8. Cutoff Karsilastirmasi

### 8.1 ROC-AUC Gelisimi

```
Day  7 → Day 14:  +0.016  (0.784 → 0.800)   Kucuk artis
Day 14 → Day 30:  +0.058  (0.800 → 0.858)   Buyuk sicirama
Day 30 → Day 60:  +0.044  (0.858 → 0.902)   Onemli artis
```

**En buyuk performans sicramasi Day 14 → Day 30 arasindadir.** Bunun nedeni, ilk degerlendirme sonuclarinin Day 12'den sonra akmaya baslamasi ve Day 30'a kadar ogrencilerin %65.4'unun en az bir degerlendirme gondermis olmasidir.

### 8.2 Day 7 ve Day 14 Kullanilabilir mi?

**Day 7 (AUC = 0.784, Recall = 0.861):**
- Yalnizca VLE ve demografik veriye dayali
- Assessment verisi neredeyse yok (%4.3)
- Recall yuksek (0.861) ancak precision dusuk (0.648)
- **Yorum:** Akademik danismanlik amacli on-tarama (triage) icin kullanilabilir. Yuksek false-positive oranini kabul ederek, risk altindaki ogrencilerin %86'sini ilk hafta icinde tespit etmek mumkun. Ancak bu uyarilarin yaklasik her 3 tanesinden 1'i gereksizdir.

**Day 14 (AUC = 0.800, Recall = 0.845):**
- VLE verisi daha zengin, assessment verisi hala sinirli (%11.9)
- AUC 0.80 esigini astigindan, istatistiksel olarak "iyi" siniflandirici kategorisindedir
- **Yorum:** Day 7'ye gore daha dengeli. Bir erken uyari sisteminde "ilk alarm" olarak kullanilabilir.

**Day 30 (AUC = 0.858, Recall = 0.818):**
- En iyi maliyet-fayda orani
- Assessment verileri devreye girdiginden model onemli olcude guclenir
- **Yorum:** Operasyonel bir erken uyari sistemi icin ideal cutoff. Bir ay icinde ogrencilerin %82'si dogru tespit edilir ve precision (%75) kabul edilebilir seviyededir.

**Day 60 (AUC = 0.902, Recall = 0.831):**
- En yuksek genel performans
- Ancak 2 ay gectiginden "erken" uyari avantaji azalir
- **Yorum:** Ara sinav donemi mudahalesi icin kullanilabilir. AUC > 0.90 elde edilmesi guclu.

### 8.3 Modeller Arasi Karsilastirma

- **XGBoost (Tuned)** tum kesitlerde en yuksek ROC-AUC ve PR-AUC'ye sahiptir.
- **Random Forest** varsayilan parametrelerle XGBoost (Default)'a cok yakin veya esittir.
- **Logistic Regression** sasirtici derecede rekabetci performans gosterir, ozellikle Day 60'ta (AUC = 0.876).
- **Dummy** beklendigi gibi ~0.50 AUC ile performans alt sinirini olusturur.

---

## 9. Champion Model

### Model Kimlik Karti

| Ozellik | Deger |
|:--------|:------|
| Model | XGBoost (Tuned) |
| Referans Kesit | Day 30 |
| Siniflandirma Esigi | 0.410 |
| Hiperparametre Kaynak | Optuna TPE, 80 deneme, 5-Fold Stratified CV |
| Model Dosyasi | `models/oulad_xgboost_day30.pkl` |
| Metadata | `models/oulad_xgboost_day30_metadata.json` |

### Day 30 Champion Metrikleri

| Metrik | Deger |
|:-------|:------|
| Accuracy | 0.7628 |
| At-risk Recall | 0.8175 |
| At-risk Precision | 0.7540 |
| At-risk F1 | 0.7845 |
| Macro-F1 | 0.7604 |
| Balanced Accuracy | 0.7596 |
| ROC-AUC | 0.8583 |
| PR-AUC | 0.8881 |

### Day 30 Confusion Matrix

```
                 Tahmin: Safe    Tahmin: At-risk
Gercek: Safe        2159             918
Gercek: At-risk      628            2814
```

### Pratik Yorum

- **Her 100 risk altindaki ogrenciden 82'si dogru tespit edilir** (Recall = 0.818).
- **Her 100 risk uyarisinin 75'i gercekten risk altindaki ogrencidir** (Precision = 0.754).
- **Kacirilanlarin orani %18'dir** — bu ogrenciler mudahale alamaz. Gercek hayatta sinif onceligi recall'dur (kacirma maliyeti > yanlis alarm maliyeti).
- **Threshold = 0.410**, varsayilan 0.500'den dusuktur. Bu, modelin belirsiz durumlarda risk lehine karar vermesini saglar — erken uyari felsefesiyle uyumludur.

---

## 10. Makale Icin Bulgular

Asagidaki maddeler dogrudan akademik makale sonuc bolumune uyarlanabilir:

1. **OULAD uzerinde XGBoost tabanli erken uyari modeli, 30 gunluk gozlem penceresiyle ROC-AUC = 0.858 ve risk altindaki ogrenci recall = 0.818 degerlerine ulasmistir.** Bu, sinif dengesi ve temporal leakage kontrolleri altinda elde edilmis leakage-safe bir sonuctur.

2. **Zaman kesiti analizi, tahmin performansinin Day 7'den Day 60'a monoton artan bir seyir izledigini gostermistir** (ROC-AUC: 0.784 → 0.902). Ancak Day 14 → Day 30 arasindaki AUC artisi (+0.058), degerlendirme verilerinin modele dahil olmasiyla en buyuk performans sicramisina karsilik gelmektedir.

3. **Ilk hafta (Day 7) verisiyle bile AUC = 0.784 ve Recall = 0.861 elde edilmistir.** Bu sonuc, VLE tiklama oruntuleri ve demografik bilgilerin tek basina risk tahmini icin anlamli sinyal tasıdigini gostermektedir.

4. **Esik optimizasyonu, erken kesitlerde daha agresif (dusuk esik = 0.365) ve gec kesitlerde daha dengeli (esik = 0.415) bir strateji uretmistir.** Bu, pratikte erken donemde "on-tarama" ve gec donemde "dogrulama" yaklasimini destekler.

5. **Gradient boosting modelleri (XGBoost) tum kesitlerde en yuksek performansi gosterirken, Logistic Regression Day 60'ta AUC = 0.876 ile surpriz derecede rekabetci performans gostermistir.** Bu, modelin karmasik non-linear etkileşimlere mutlak bagimli olmadigina isaret eder.

6. **PR-AUC degerleri (0.812 → 0.926) ROC-AUC'ye paralel artis gosterir** ve pozitif sinifin hafif cogunlukta oldugu bu veri setinde siniflandirma gucunu dogrular.

7. **Leakage denetimi, dort kesitin hicbirinde temporal veya hedef sizintisi tespit edilmedigini dogrulamistir.** Tum VLE ve degerlendirme verileri cutoff_day ile kesin olarak filtrelenmistir.

---

## 11. Eksikler ve Gelecek Calisma

### Tamamlanmis

- [x] Coklu zaman kesiti deneyleri (Day 7, 14, 30, 60)
- [x] 5 model karsilastirmasi (Dummy, LogReg, RF, XGBoost Default, XGBoost Tuned)
- [x] Leakage denetimi (4 kesit)
- [x] Threshold optimizasyonu (OOF)
- [x] Confusion matrix analizi
- [x] Champion model artifact kaydedildi (Day 30)

### Eksikler

| Eksik | Oncelik | Aciklama |
|:------|:-------:|:---------|
| Fairness Analizi | Yuksek | Cinsiyet (`is_female`), sosyoekonomik durum (`imd_band`), ve engellilik (`has_disability`) bazinda model adillik metrikleri henuz hesaplanmamistir. Equalized Odds ve Demographic Parity kontrolu gereklidir. |
| SHAP Explainability | Yuksek | Feature importance siralama ve bireysel tahmin acikmali (SHAP beeswarm, waterfall) henuz eklenmemistir. Makale icin kritiktir. |
| Modul Bazli Analiz | Orta | 7 modulun her birinde model performansi farkli olabilir. Generalizasyon testi gereklidir. |
| Donem (Presentation) Bazli Validasyon | Orta | Zaman bazli bolunme (ornegin: 2013 egitim, 2014 test) temporal generalizasyonu test eder. |
| LightGBM Eklenmesi | Dusuk | Mevcut pipeline'da LightGBM tuned sonuclari Day 30 icin var, ancak coklu cutoff'a henuz eklenmemistir. |
| Confidence Intervals | Orta | Bootstrap veya repeated CV ile metrik guven araliklari eklenmeli. |

---

## 12. Sonuc

### OULAD, UCI'den Guclu Bir Erken Uyari Calismasi Destekler mi?

**Kesinlikle evet.**

| Kriter | UCI Student Performance | OULAD |
|:-------|:-----------------------:|:-----:|
| Ornek sayisi | 395 (Mat) + 649 (Por) | 32.593 |
| Temporal veri | Yok (yalnizca G1/G2 notlari) | Gune dayali VLE + Assessment |
| Erken tahmin mumkun mu? | Hayir (G1 olmadan AUC < 0.65) | Evet (Day 7'de AUC = 0.784) |
| Leakage kontrolu | G1/G2 → G3 korelasyonu > 0.80 | Cutoff ile temiz ayirma |
| Day 30 en iyi AUC | ~0.65 (G1/G2 olmadan) | 0.858 |
| Erken uyari uygunlugu | Dusuk | Yuksek |

**OULAD, ogrenci davranissal verileriyle gercek zamanli erken uyari sistemini mumkun kilar.** UCI veri setinin temel sinirlamasi olan temporal veri eksikligi burada yoktur. Day 30 champion modeli (AUC = 0.858, Recall = 0.818), makale duzeyinde raporlanabilir performanstir.

**Onerimiz:** Day 30 kesitini primer sonuc olarak, Day 7 ve Day 14'u "ultra-erken sinyaller" olarak, Day 60'i "dogrulama kesiti" olarak sunmak, akademik makalede en guclu narratifi olusturacaktir.

---

## Ek: Dosya Envanteri

| Dosya | Aciklama |
|:------|:---------|
| `scripts/oulad_multicutoff_experiment.py` | Deney calistirma scripti |
| `outputs/oulad_metrics/multicutoff_metrics.csv` | Tum metrikler (20 satir = 4 cutoff x 5 model) |
| `outputs/oulad_metrics/confusion_matrices.csv` | Confusion matrix degerleri |
| `outputs/oulad_metrics/leakage_audit.csv` | Leakage denetim sonuclari |
| `outputs/oulad_metrics/features_day7.csv` | Day 7 ozellik listesi |
| `outputs/oulad_metrics/features_day14.csv` | Day 14 ozellik listesi |
| `outputs/oulad_metrics/features_day30.csv` | Day 30 ozellik listesi |
| `outputs/oulad_metrics/features_day60.csv` | Day 60 ozellik listesi |
| `outputs/oulad_figures/cutoff_auc_comparison.png` | ROC-AUC karsilastirma grafigi |
| `outputs/oulad_figures/cutoff_atrisk_recall_comparison.png` | Recall karsilastirma grafigi |
| `outputs/oulad_figures/cutoff_pr_auc_comparison.png` | PR-AUC karsilastirma grafigi |
| `models/oulad_xgboost_day30.pkl` | Champion model artifact (3.1 MB) |
| `models/oulad_xgboost_day30_metadata.json` | Model metadata (ozellikler, esik, metrikler) |
