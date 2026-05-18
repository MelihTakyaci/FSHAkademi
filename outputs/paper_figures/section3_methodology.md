# 3. Yöntem

## 3.1 Veri Seti

Bu çalışmada Open University Learning Analytics Dataset (OULAD) kullanılmıştır (Kuzilek vd., 2017). Veri seti, İngiltere Açık Üniversitesi'nin 2013–2014 akademik yıllarında 7 farklı modülde (AAA, BBB, CCC, DDD, EEE, FFF, GGG) sunulan 4 dönem (2013B, 2013J, 2014B, 2014J) kapsamındaki öğrenme analitiği kayıtlarını içermektedir. Veri seti KMi portalından indirilmiş, UCI ve GitHub kopyalarıyla çapraz doğrulanmıştır.

OULAD, ilişkisel yapıda 7 tablodan oluşmaktadır (bkz. Tablo 1):

**Tablo 1. OULAD Veri Seti Tablo Yapıları**

| Tablo | Satır | Sütun | Birincil Anahtar | Açıklama |
|-------|------:|------:|------------------|----------|
| courses | 22 | 3 | code_module, code_presentation | Modül ve sunum bilgileri, ders süresi |
| assessments | 206 | 6 | id_assessment | Değerlendirme tanımları (TMA, CMA, Exam), ağırlık, son tarih |
| vle | 6.364 | 6 | id_site | Sanal öğrenme ortamı (VLE) kaynakları, 20 aktivite türü |
| studentInfo | 32.593 | 12 | code_module, code_presentation, id_student | Demografik bilgiler, **final_result** (hedef) |
| studentRegistration | 32.593 | 5 | code_module, code_presentation, id_student | Kayıt ve çekilme tarihleri |
| studentAssessment | 173.912 | 5 | id_assessment, id_student | Değerlendirme puanları, teslim tarihleri |
| studentVle | 10.655.280 | 6 | (bileşik) | Günlük VLE tıklama günlüğü |

Analiz birimi **öğrenci-ders kaydı** düzeyindedir (N = 32.593). Bir öğrenci birden fazla modüle kayıtlı olabildiğinden, benzersiz öğrenci sayısı 28.785'tir.

## 3.2 Hedef Değişken Tanımı

Orijinal `final_result` değişkeni dört kategoriden oluşmaktadır: Pass (n = 12.361, %37,9), Distinction (n = 3.024, %9,3), Withdrawn (n = 10.156, %31,2), Fail (n = 7.052, %21,6). Bu çalışmada ikili sınıflandırma problemi tanımlanmıştır:

- **at_risk = 1** (Risk altında): Withdrawn + Fail → n = 17.208 (%52,8)
- **at_risk = 0** (Güvenli): Pass + Distinction → n = 15.385 (%47,2)

Risk sınıfı hafif çoğunluktadır (%52,8 vs. %47,2). Bu dağılım ciddi bir sınıf dengesizliği oluşturmadığından yeniden örnekleme (oversampling/undersampling) ya da sınıf ağırlıklandırması uygulanmamıştır. Bunun yerine, karar eşiği optimizasyonu ile dengesizlik ele alınmıştır (bkz. §3.6).

## 3.3 Zaman Kesiti Tasarımı

Erken uyarı sisteminin temel sorusu, "risk altındaki öğrenci ne kadar erken tespit edilebilir?" şeklindedir. Bu soruyu sistematik olarak yanıtlamak için dört zaman kesiti (cutoff) tanımlanmıştır:

**Tablo 2. Zaman Kesitleri ve Veri Erişilebilirliği**

| Kesit | Gözlem Penceresi | N Örnek | N Özellik | VLE Erişimi (%) | Assessment Erişimi (%) | Kullanım Senaryosu |
|-------|-----------------|--------:|----------:|----------------:|-----------------------:|--------------------|
| Gün 7 | İlk 1 hafta | 32.593 | 68 | %83,2 | %4,3 | Ultra-erken ön-tarama |
| Gün 14 | İlk 2 hafta | 32.593 | 69 | %86,2 | %11,9 | Erken sinyal |
| Gün 30 | İlk 4 hafta | 32.593 | 71 | %88,5 | %65,4 | Operasyonel denge noktası |
| Gün 60 | İlk 8 hafta | 32.593 | 76 | %89,3 | %77,4 | En yüksek performans |

Her kesitte yalnızca o güne kadar gözlemlenen veriler kullanılmıştır. Özellik sayısının kesitler arasında farklılık göstermesi, haftalık VLE tıklama özelliklerinin (clicks_week_0, …, clicks_week_N) kesit bağımlı olarak türetilmesinden kaynaklanmaktadır: Gün 7 kesitinde 2 haftalık özellik (week 0–1), Gün 60 kesitinde 10 haftalık özellik (week 0–9) mevcuttur.

### 3.3.1 Her Kesitte Kullanılan Veri Kaynakları

Her dört kesitte üç ana veri kaynağı ortak olarak kullanılmaktadır, ancak içerikleri zaman filtresine bağlı olarak farklılaşmaktadır:

1. **studentInfo + studentRegistration + courses** (Demografik): Zaman bağımsız statik özellikler. Tüm kesitlerde aynı 22 özellik (7 demografik + 13 bölge one-hot + 2 kayıt).
2. **studentVle + vle** (VLE Etkileşim): `student_vle.date ≤ cutoff_day` filtresi uygulanır. Gün 7'de toplam 1.321.153, Gün 60'ta 4.499.256 satır dahil edilir. Haftalık özellik sayısı kesitle birlikte artar.
3. **studentAssessment + assessments** (Değerlendirme): `student_assessment.date_submitted ≤ cutoff_day` filtresi uygulanır. Gün 7'de yalnızca 2.909, Gün 60'ta 54.744 teslim dahildir. Gün 7'de öğrencilerin yalnızca %4,3'ünün en az bir teslimi mevcuttur; geri kalan öğrenciler için assessment özellikleri 0 olarak doldurulur.

## 3.4 Özellik Mühendisliği

Her zaman kesiti için 68–76 özellik 6 kategoride türetilmiştir:

**Tablo 3. Özellik Kategorileri ve Açıklamaları**

| Kategori | N | Kaynak Tablo | Örnek Özellikler | Açıklama |
|----------|--:|-------------|-----------------|----------|
| Demografik | 7 | studentInfo | num_of_prev_attempts, studied_credits, imd_band_ord, education_ord, age_ord, is_female, has_disability | Ordinal kodlanan sıralı değişkenler ve ikili cinsiyet/engellilik |
| Bölge | 13 | studentInfo | region_London Region, region_Scotland, … | One-hot kodlama ile 13 coğrafi bölge |
| Kayıt | 2 | studentRegistration, courses | reg_days_before_start, module_presentation_length | Kayıt zamanlaması ve modül süresi |
| VLE Toplam | 6 | studentVle | total_clicks, total_sessions, total_resources, mean_clicks_per_day, max_clicks_day, std_clicks | Kümülatif etkileşim hacmi |
| VLE Kaynak Türü | 19–20 | studentVle + vle | clicks_oucontent, clicks_forumng, clicks_quiz, activity_entropy, n_activity_types | Kaynak türüne göre tıklama + Shannon entropisi |
| VLE Haftalık | 3–11 | studentVle | clicks_week_0, …, clicks_week_N, clicks_trend_slope, pre_course_clicks, pre_course_days | Haftalık tıklama profili ve OLS trend eğimi |
| Assessment | 14 | studentAssessment + assessments | n_submissions, mean_score, std_score, mean_weighted_score, late_ratio, TMA_count, CMA_mean_score | Değerlendirme performansı ve teslim davranışı |

### 3.4.1 Eksik Değer İşleme

Eksik değerler iki kaynaktan oluşmaktadır:

1. **Yapısal eksiklik**: Gözlem kesitinden önce VLE etkileşimi veya değerlendirme teslimi olmayan öğrenciler için ilgili özellikler tanımsızdır. Bu durum özellikle Gün 7 kesitinde yaygındır: VLE erişimi olmayan öğrenciler için tüm VLE özellikleri, teslimi olmayan öğrenciler için tüm assessment özellikleri 0 ile doldurulmuştur. Bu yaklaşım, "etkileşim yokluğunun kendisinin bir risk sinyali olduğu" varsayımına dayanmaktadır.

2. **Veri kalitesi eksikliği**: `imd_band` değişkeninde 1.111 (%3,4) null kayıt mevcuttur. Bu değerler ordinal kodlama sonrasında 0 ile doldurulmuştur.

Her iki durumda da `fillna(0)` uygulanmıştır. Sayısal sütunlar `pd.to_numeric(errors='coerce')` ile zorlanmış, ardından 0 ile doldurulmuştur. İmputasyon (KNN, ortalama vb.) uygulanmamıştır.

### 3.4.2 Kategorik Değişken Kodlama

Üç farklı kodlama stratejisi kullanılmıştır:

| Değişken | Kodlama | Detay |
|----------|---------|-------|
| imd_band | Ordinal | 0–10% → 0, 10–20% → 1, …, 90–100% → 9 (yoksunluk düzeyine göre sıralı) |
| highest_education | Ordinal | No Formal quals → 0, Lower Than A Level → 1, A Level → 2, HE → 3, Post Graduate → 4 |
| age_band | Ordinal | 0–35 → 0, 35–55 → 1, 55+ → 2 |
| gender | İkili | F → 1, M → 0 (is_female) |
| disability | İkili | Y → 1, N → 0 (has_disability) |
| region | One-hot | 13 bölge → 13 ikili sütun (region_London Region, region_Scotland, …) |

Sıralı kategorik değişkenler (eğitim düzeyi, IMD bandı, yaş) doğal sıralamaları korunarak ordinal kodlanmış, nominal değişken olan bölge ise one-hot kodlama ile temsil edilmiştir.

## 3.5 Veri Sızıntısı (Leakage) Kontrolü

Zaman kesitli erken uyarı modellerinde en kritik tehdit, gelecek bilgisinin özellik matrisine sızmasıdır (temporal leakage). Bu çalışmada dört kontrol katmanı uygulanmıştır:

**Tablo 4. Veri Sızıntısı Denetim Sonuçları**

| Kontrol | Yöntem | Sonuç |
|---------|--------|-------|
| VLE temporal filtresi | `student_vle.date ≤ cutoff_day` | ✓ Dört kesitte doğrulandı |
| Assessment temporal filtresi | `student_assessment.date_submitted ≤ cutoff_day` | ✓ Dört kesitte doğrulandı |
| Hedef sızıntısı | `final_result` özellik matrisinde arandı | ✓ Hiçbir kesitte bulunamadı |
| Çekilme tarihi | `date_unregistration` sütunu düşürüldü | ✓ Özellik matrisine dahil edilmedi |

Her kesit için dışlanan satır sayıları:

| Kesit | VLE (cutoff sonrası dışlanan satır) | Assessment (cutoff sonrası dışlanan satır) |
|-------|------------------------------------:|-------------------------------------------:|
| Gün 7 | 9.334.127 | 171.003 |
| Gün 14 | 8.835.503 | 168.325 |
| Gün 30 | 7.674.705 | 147.390 |
| Gün 60 | 6.156.024 | 119.168 |

Dört kesittin hiçbirinde veri sızıntısı tespit edilmemiştir.

## 3.6 Model Eğitimi ve Değerlendirme

### 3.6.1 Eğitim-Test Bölünmesi

Her kesitte veri seti %80 eğitim / %20 test olarak bölünmüştür. Bölünmede hedef değişkene göre tabakalamalı örnekleme (stratified split) uygulanmış, sınıf dağılımı her iki küme arasında korunmuştur (`random_state = 42`).

| Küme | N | At-risk (%) |
|------|--:|------------:|
| Eğitim | 26.074 | %52,8 |
| Test | 6.519 | %52,8 |
| **Toplam** | **32.593** | **%52,8** |

### 3.6.2 Karşılaştırılan Modeller

Beş model karşılaştırılmıştır:

**Tablo 5. Kullanılan Modeller ve Yapılandırmaları**

| # | Model | Tür | Ölçekleme | Amaç |
|---|-------|-----|-----------|------|
| 1 | Dummy (Stratified) | Rastgele taban çizgisi | — | Sınıf dağılımını koruyan rastgele tahmin; karşılaştırma alt sınırı |
| 2 | Logistic Regression | Doğrusal model | StandardScaler | Doğrusal taban çizgisi; L-BFGS çözücü, C=1.0, max_iter=2000 |
| 3 | Random Forest | Ağaç topluluğu | — | Doğrusal olmayan taban çizgisi; 500 ağaç, min_samples_leaf=5 |
| 4 | XGBoost (Default) | Gradient boosting | — | Varsayılan parametrelerle boosting; 500 ağaç, lr=0.1, max_depth=6 |
| 5 | XGBoost (Tuned) | Gradient boosting | — | Optuna TPE ile hiperparametre optimizasyonu yapılmış boosting |

Yalnızca Logistic Regression için `StandardScaler` ile özellik standardizasyonu uygulanmıştır. Ağaç tabanlı modeller (RF, XGBoost) ham verilerle eğitilmiştir.

### 3.6.3 Hiperparametre Optimizasyonu

XGBoost (Tuned) modeli için Optuna kütüphanesinin TPE (Tree-structured Parzen Estimator) örnekleyicisi kullanılmıştır. Optimizasyon, 5-Fold Stratified Cross-Validation üzerinden at-risk F1 skorunu maksimize edecek şekilde 80 deneme ile gerçekleştirilmiştir.

**Tablo 6. XGBoost (Tuned) Nihai Hiperparametreler**

| Parametre | Açıklama | Değer |
|-----------|----------|------:|
| learning_rate | Öğrenme oranı | 0,0111 |
| max_depth | Maks. ağaç derinliği | 6 |
| min_child_weight | Min. yaprak ağırlığı | 15 |
| subsample | Satır alt-örnekleme oranı | 0,6473 |
| colsample_bytree | Özellik alt-örnekleme oranı | 0,7117 |
| reg_alpha (L1) | L1 düzenlileştirme | 0,0013 |
| reg_lambda (L2) | L2 düzenlileştirme | 3,9157 |
| gamma | Min. kayıp azalması | 4,5986 |
| n_estimators | Maks. ağaç sayısı | 2.000 |
| eval_metric | Kayıp fonksiyonu | logloss |

Düşük öğrenme oranı (0,0111) ve yüksek düzenlileştirme parametreleri (lambda = 3,92; gamma = 4,60), modelin aşırı öğrenmeye (overfitting) karşı korunmasını sağlamıştır. Yüksek n_estimators değeri (2.000), erken durdurma (early stopping) mekanizmasıyla birlikte kullanılmıştır.

### 3.6.4 Karar Eşiği (Threshold) Optimizasyonu

Taban çizgisi modelleri (Dummy, LogReg, RF, XGBoost Default) için varsayılan eşik θ = 0,50 kullanılmıştır. XGBoost (Tuned) modeli için ise her kesitte ayrı ayrı eşik optimizasyonu gerçekleştirilmiştir.

Optimizasyon yöntemi:
1. Eğitim verisinde 5-Fold Stratified CV ile Out-of-Fold (OOF) olasılık tahminleri üretilir.
2. θ ∈ [0,30; 0,70] aralığında 0,005 adımlarla taranır.
3. At-risk F1 skorunu maksimize eden θ* seçilir.
4. Model, seçilen eşikle test kümesi üzerinde değerlendirilir.

**Tablo 7. Kesit Bazlı Optimum Eşik Değerleri**

| Kesit | Optimum Eşik (θ*) | Varsayılan Eşik (θ = 0,50) ile Fark |
|-------|-------------------:|-------------------------------------|
| Gün 7 | 0,365 | Eşik düşürülerek recall artırıldı |
| Gün 14 | 0,375 | Eşik düşürülerek recall artırıldı |
| Gün 30 | 0,410 | Hafif düşürme ile denge sağlandı |
| Gün 60 | 0,415 | 0,50'ye yakın; veri yeterliliği yüksek |

Erken kesitlerde (Gün 7, 14) eşik belirgin biçimde düşürülmüştür. Bu, modelin belirsiz durumlarda risk lehine karar vermesini sağlayarak recall değerini artırmıştır. Daha geç kesitlerde (Gün 30, 60) eşik 0,50'ye yaklaşmıştır; bu, artan veri miktarının modelin kendi başına daha ayırt edici olmasını sağladığını göstermektedir.

### 3.6.5 Sınıf Dengesizliği Yönetimi

Hedef değişken dağılımı (%52,8 risk / %47,2 güvenli) ciddi bir dengesizlik oluşturmadığından, aşağıdaki dengesizlik telafi yöntemleri **bilinçli olarak uygulanmamıştır**:

- SMOTE veya rastgele oversampling
- `scale_pos_weight` parametresi
- Sınıf ağırlıklandırması (`class_weight`)
- Undersampling

Bunun yerine, eşik optimizasyonu (§3.6.4) ile precision-recall dengesi kontrol edilmiştir. Bu yaklaşım, yapay veri üretiminin getireceği riskleri (örüntü bozulması) ortadan kaldırırken, operasyonel gereksinime göre esneklik sağlamaktadır.

## 3.7 Değerlendirme Metrikleri

Erken uyarı sisteminde genel doğruluk (accuracy) ikincil bir metriktir. Birincil değerlendirme metrikleri aşağıdaki öncelik sırasına göre raporlanmıştır:

**Tablo 8. Değerlendirme Metrikleri ve Öncelikleri**

| Öncelik | Metrik | Formül / Açıklama | Seçim Gerekçesi |
|:-------:|--------|-------------------|-----------------|
| 1 | At-risk Recall | TP / (TP + FN) | Kaç riskli öğrenci doğru tespit edildi? Kaçırılan her öğrenci, müdahale fırsatının kaybolması demektir. |
| 2 | ROC-AUC | Eşik bağımsız ayırt edicilik | Modelin genel sıralama kalitesini ölçer; eşik seçiminden bağımsızdır. |
| 3 | PR-AUC | Average Precision | Pozitif sınıf ağırlıklı performans; dengesiz veri setlerinde ROC-AUC'den daha bilgilendiricidir. |
| 4 | At-risk F1 | 2·P·R / (P+R) | Precision-recall harmonik ortalaması; tek sayıda özetler. |
| 5 | Macro-F1 | İki sınıf F1 ortalaması | Her iki sınıfa eşit ağırlık verir. |
| 6 | Balanced Accuracy | (TPR + TNR) / 2 | Dengeli doğruluk oranı. |

## 3.8 Deneysel Sonuçlar Özeti

**Tablo 9. Dört Zaman Kesiti ve Beş Model — Performans Metrikleri (Test Kümesi)**

| Kesit | Model | ROC-AUC | PR-AUC | Risk Recall | Risk Precision | Risk F1 | Eşik (θ) |
|-------|-------|--------:|-------:|------------:|---------------:|--------:|----------:|
| Gün 7 | Dummy (Stratified) | 0,500 | 0,528 | 0,530 | 0,528 | 0,529 | 0,50 |
| Gün 7 | Logistic Regression | 0,762 | 0,784 | 0,709 | 0,721 | 0,715 | 0,50 |
| Gün 7 | Random Forest | 0,771 | 0,800 | 0,691 | 0,726 | 0,708 | 0,50 |
| Gün 7 | XGBoost (Default) | 0,765 | 0,796 | 0,704 | 0,714 | 0,709 | 0,50 |
| Gün 7 | **XGBoost (Tuned)** | **0,784** | **0,812** | **0,861** | 0,648 | **0,739** | **0,365** |
| Gün 14 | Dummy (Stratified) | 0,500 | 0,528 | 0,530 | 0,528 | 0,529 | 0,50 |
| Gün 14 | Logistic Regression | 0,779 | 0,808 | 0,716 | 0,721 | 0,719 | 0,50 |
| Gün 14 | Random Forest | 0,794 | 0,827 | 0,699 | 0,750 | 0,724 | 0,50 |
| Gün 14 | XGBoost (Default) | 0,784 | 0,821 | 0,701 | 0,733 | 0,717 | 0,50 |
| Gün 14 | **XGBoost (Tuned)** | **0,800** | **0,833** | **0,845** | 0,674 | **0,750** | **0,375** |
| Gün 30 | Dummy (Stratified) | 0,500 | 0,528 | 0,530 | 0,528 | 0,529 | 0,50 |
| Gün 30 | Logistic Regression | 0,820 | 0,852 | 0,745 | 0,756 | 0,751 | 0,50 |
| Gün 30 | Random Forest | 0,853 | 0,885 | 0,730 | 0,809 | 0,767 | 0,50 |
| Gün 30 | XGBoost (Default) | 0,852 | 0,884 | 0,748 | 0,797 | 0,772 | 0,50 |
| Gün 30 | **XGBoost (Tuned)** | **0,858** | **0,888** | **0,818** | 0,754 | **0,784** | **0,410** |
| Gün 60 | Dummy (Stratified) | 0,500 | 0,528 | 0,530 | 0,528 | 0,529 | 0,50 |
| Gün 60 | Logistic Regression | 0,876 | 0,904 | 0,764 | 0,837 | 0,799 | 0,50 |
| Gün 60 | Random Forest | 0,900 | 0,924 | 0,778 | 0,867 | 0,820 | 0,50 |
| Gün 60 | XGBoost (Default) | 0,893 | 0,920 | 0,786 | 0,850 | 0,816 | 0,50 |
| Gün 60 | **XGBoost (Tuned)** | **0,902** | **0,926** | **0,831** | 0,826 | **0,829** | **0,415** |

## 3.9 Şampiyon Model Seçimi

Operasyonel kesit olarak **Gün 30** seçilmiştir. Gerekçeler:

1. Öğrencilerin %65,4'ünün en az bir değerlendirme teslimi mevcuttur; assessment özellikleri anlamlı hale gelmiştir.
2. Ders süresinin yaklaşık ilk üçte birinde (%30'unda) olunması, müdahale için yeterli zaman bırakmaktadır.
3. ROC-AUC (0,858) ve Risk Recall (%81,8) dengeli biçimde yüksektir.

Gün 30 kesitindeki XGBoost (Tuned) modeli şampiyon model olarak belirlenmiş ve `models/oulad_xgboost_day30.pkl` olarak kaydedilmiştir. Modelin 71 özellik üzerinden eğitilmiş olup, karar eşiği θ = 0,41'dir.

## 3.10 Tekrarlanabilirlik

Tüm rastgele süreçlerde `random_state = 42` sabitlenmiştir. Deney boru hattı tek komutla tekrarlanabilir:

```
python3 scripts/oulad_multicutoff_experiment.py
```

Çıktılar: `outputs/oulad_metrics/` (CSV metrikler), `outputs/oulad_figures/` (karşılaştırma grafikleri), `models/` (şampiyon model + metadata JSON).

---

## Önerilen Tablo ve Şekil Referansları

Bu bölümde aşağıdaki görseller ve tablolar referans verilebilir:

| Referans | Dosya | Açıklama |
|----------|-------|----------|
| Tablo 1 | table_ds1_table_structures.tex | Veri seti tablo yapıları |
| Tablo 3 | table1_feature_descriptions.tex | Özellik açıklamaları (34 satır) |
| Tablo 6 | table4_hyperparameters.tex | XGBoost hiperparametreler |
| Tablo 9 | table2_model_performance.tex | Tam performans tablosu |
| Şekil DS-1 | fig_ds1_er_diagram.pdf | ER diyagramı |
| Şekil DS-2 | fig_ds2_target_distribution.pdf | Hedef değişken dağılımı |
| Şekil DS-7 | fig_ds7_cutoff_data_availability.pdf | Kesit bazlı veri erişilebilirliği |
| Şekil 1 | fig1_feature_importance_top20.pdf | En önemli 20 özellik |
| Şekil 3 | fig3_cutoff_metric_heatmap.pdf | Kesit × Metrik ısı haritası |
| Şekil 5 | fig5_metric_evolution_lines.pdf | Metrik evrimi çizgi grafikleri |
| Şekil 6 | fig6_confusion_matrices.pdf | Karmaşıklık matrisleri |
| Şekil 7 | fig7_radar_cutoff_profile.pdf | Radar performans profili |
| Şekil 8 | fig8_precision_recall_tradeoff.pdf | Precision-Recall-F1 dengesi |
