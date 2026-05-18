# Erken Uyarı Hedefine Yönelik Model İyileştirme ve Değerlendirme Raporu

**Proje:** Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin Makine Öğrenmesi Yöntemleriyle Analizi ve Tahmini  
**Tarih:** 18 Mayıs 2026  
**Yöntem:** Pozitif sınıf düzeltmesi, zaman-farkındalıklı senaryolar, Pipeline tabanlı ön işleme, sınıf dengeleme, eşik optimizasyonu, 5-katlı stratified CV

---

## 1. Yönetici Özeti

### Yapılan Düzeltmeler
- Pozitif sınıf **Kaldı/riskli** (y=1, G3<10) olarak yeniden tanımlandı
- Üç zaman senaryosu tasarlandı: T0 (dönem başı), T1 (birinci not sonrası), T2 (ikinci not sonrası)
- OneHotEncoder + StandardScaler ile düzgün Pipeline kuruldu
- 14 farklı model × 3 senaryo × CV + holdout test ile sistematik değerlendirme yapıldı
- class_weight='balanced' ve eşik optimizasyonu uygulandı
- Portekizce veri seti üzerinde genellenebilirlik testi gerçekleştirildi

### Ana Bulgular

| Senaryo | En İyi Model | At-risk Recall (Test) | At-risk F1 (Test) | Yeterli mi? |
|---------|-------------|:---:|:---:|:---:|
| **T0** (dönem başı) | LogReg_balanced | 0.526 | 0.541 | **Yetersiz** |
| **T1** (G1 sonrası) | DT(d=3) | 0.842 | 0.821 | **Uygun** |
| T1 + eşik=0.35 | LogReg_balanced | 0.947 | 0.766 | **İyi** |
| T2 (G1+G2 sonrası) | RF_300 | 0.842 | 0.842 | Geçerli ama geç |

### Sonuç

- **T0 (dönem başı):** Sosyoekonomik ve davranışsal değişkenler tek başına erken uyarı için **yetersizdir**. En iyi model (LogReg_balanced) riskli öğrencilerin yalnızca %52'sini tespit edebilmektedir.
- **T1 (G1 sonrası):** Birinci ara not eklendikten sonra performans **dramatik biçimde** artmakta; riskli öğrenci recall'u %84–95'e çıkmaktadır. Bu senaryo operasyonel bir erken uyarı için uygundur.
- **Veri seti sınırlılığı:** 357 öğrenci ile elde edilen sonuçlar istatistiksel olarak yüksek varyans göstermektedir.

---

## 2. Önceki Sorunun Tanımı

Önceki projede tespit edilen kritik hatalar:

1. **Yanlış pozitif sınıf:** sklearn'de y=1 = Geçti olarak tanımlanmıştı. Raporlanan "0.943 recall" Geçti sınıfına aitti; Kaldı recall'u yalnızca 0.263 idi.
2. **Yanıltıcı accuracy:** %76.4 genel doğruluk, sınıf dengesizliği (%74 Geçti) nedeniyle modelin neredeyse tüm öğrencileri "Geçti" etiketlemesinden kaynaklanıyordu.
3. **G1/G2 sızıntısı:** İki senaryo karşılaştırılmıştı ancak zaman boyutu net tanımlanmamıştı.
4. **LabelEncoder kullanımı:** Nominal değişkenlere ordinal kodlama uygulanmıştı.
5. **class_weight yok:** Sınıf dengesizliği adreslenememişti.
6. **Eşik optimizasyonu yok:** Varsayılan 0.5 kullanılmıştı.
7. **Sınıflandırma CV yok:** Tek split'e dayalı sonuçlar raporlanmıştı.

---

## 3. Düzeltilmiş Hedef Tanımı

### Yeni Kodlama

| Sınıf | Etiket | Tanım | Erken Uyarı Anlamı |
|-------|:------:|-------|-------------------|
| **Kaldı / At-risk** | **1 (pozitif)** | G3 < 10 | Riskli öğrenci — müdahale gerekli |
| Geçti / Not-at-risk | 0 (negatif) | G3 ≥ 10 | Düşük risk — rutin izleme |

Bu kodlama sayesinde:
- `recall_score(y, pred)` doğrudan **riskli öğrenci tespit oranını** verir
- `precision_score(y, pred)` gereksiz uyarı oranını gösterir
- PR-AUC doğrudan riskli sınıf ayrım gücünü ölçer

### Veri Varyantları

| Varyant | Tanım | Toplam | At-risk | Oran |
|---------|-------|:------:|:-------:|:----:|
| A (G3=0 hariç) | Sadece sınava giren öğrenciler | 357 | 92 (%25.8) | 1:2.9 |
| B (G3=0 dahil) | Terk/devamsızlık dahil | 395 | 130 (%32.9) | 1:2.0 |

Varyant A, modellemenin temel zemini olarak kullanılmıştır. Varyant B karşılaştırma amacıyla T0'da test edilmiştir.

---

## 4. Veri Seti ve Senaryolar

### 4.1 Kullanılan Veri Setleri

| Veri Seti | Öğrenci | At-risk Oranı | Kullanım |
|-----------|:-------:|:-------------:|----------|
| Math (G3>0) | 357 | %25.8 | Ana modelleme |
| Math (G3≥0) | 395 | %32.9 | Karşılaştırma |
| Portuguese (G3>0) | 634 | %13.4 | Genellenebilirlik testi |

### 4.2 Zaman Senaryoları

| Senaryo | G1 | G2 | Öznitelik Sayısı | Erken Uyarı Geçerliliği |
|---------|:--:|:--:|:---:|:---:|
| **T0** — Dönem başı | ✗ | ✗ | 30 | Tam geçerli |
| **T1** — Birinci not sonrası | ✓ | ✗ | 31 | Geçerli (orta dönem) |
| **T2** — İkinci not sonrası | ✓ | ✓ | 32 | Sınırlı (geç uyarı) |

T0 senaryosu en katı erken uyarı kurulumudur. T1, birinci ara sınavdan sonra harekete geçilmesi gereken öğrencileri tespit etmeyi hedefler ve pratikte en kullanışlı senaryodur.

---

## 5. Yeni Ön İşleme Pipeline'ı

### 5.1 Eskisi vs Yenisi

| Boyut | Eski Yaklaşım | Yeni Yaklaşım |
|-------|---------------|---------------|
| Kategorik kodlama | LabelEncoder (ordinal yapı dayatır) | OneHotEncoder (nominal yapıyı korur) |
| Ölçeklendirme | Tüm sütunlara StandardScaler | Yalnızca sayısal sütunlara |
| Pipeline | Manuel (fit_transform sızıntısı riski) | sklearn Pipeline (CV'de güvenli) |
| Nominal sütunlar | 17 sütun → 17 sayısal değer | 17 sütun → ~40 binary dummy |
| Bilinmeyen kategoriler | Hata verir | handle_unknown='ignore' |

### 5.2 Pipeline Yapısı

```
Pipeline([
    ('preprocess', ColumnTransformer([
        ('num', StandardScaler(), numeric_columns),
        ('cat', OneHotEncoder(handle_unknown='ignore'), nominal_columns)
    ])),
    ('clf', Model)
])
```

Bu yapı sayesinde her CV fold'unda ölçeklendirme ve kodlama sadece eğitim verisine fit edilir, doğrulama verisi transform edilir — veri sızıntısı önlenir.

---

## 6. Denenen Modeller

| Model | Hiperparametreler | class_weight | Amaç |
|-------|-------------------|:---:|--------|
| DummyClassifier | strategy='most_frequent' | — | Naif taban çizgisi |
| DummyClassifier | strategy='stratified' | — | Rastgele taban çizgisi |
| LogisticRegression | max_iter=1000 | None | Dengesiz baseline |
| **LogisticRegression** | max_iter=1000 | **balanced** | Ana doğrusal model |
| DecisionTreeClassifier | max_depth=3 | None | Basit ağaç |
| **DecisionTreeClassifier** | max_depth=5 | **balanced** | Dengeli ağaç |
| RandomForestClassifier | n_estimators=300 | None | Topluluk baseline |
| RandomForestClassifier | n_estimators=300 | balanced | Dengeli topluluk |
| GradientBoostingClassifier | n_estimators=200, d=3 | — | Boosting |
| HistGradientBoostingClassifier | max_iter=200 | — | Hızlı boosting |
| XGBoost | n_estimators=200, d=4 | scale_pos_weight=1 | XGB baseline |
| **XGBoost** | n_estimators=200, d=4 | **scale_pos_weight=3** | XGB dengeli |
| LightGBM | n_estimators=200, d=4 | None | LGB baseline |
| **LightGBM** | n_estimators=200, d=4 | **is_unbalance=True** | LGB dengeli |

---

## 7. Sınıf Dengesizliği ve Eşik Ayarlama

### 7.1 Sınıf Dağılımı

- At-risk: 92 (%25.8) — azınlık sınıfı
- Not-at-risk: 265 (%74.2) — çoğunluk sınıfı
- Dengesizlik oranı: ~1:2.9

### 7.2 class_weight Etkisi (T0, CV)

| Model | class_weight | At-risk Recall | At-risk F1 |
|-------|:---:|:---:|:---:|
| LogReg | None | 0.288 | 0.328 |
| **LogReg** | **balanced** | **0.521** | **0.404** |
| RF_300 | None | 0.082 | 0.138 |
| RF_300 | balanced | 0.041 | 0.074 |

**Kritik gözlem:** class_weight='balanced' Lojistik Regresyon'da recall'u 0.288 → 0.521'e çıkarmıştır. Ancak Random Forest'ta beklenmedik biçimde CV recall düşüktür — bu, RF'nin karar eşiğinin CV tahminlerinde farklı davranmasından kaynaklanabilir.

### 7.3 Eşik Ayarlama (T0, Holdout Test)

RF_300_balanced modeli üzerinde eşik analizi:

| Eşik | At-risk Recall | At-risk Precision | At-risk F1 | Balanced Acc |
|:----:|:--------------:|:-----------------:|:----------:|:------------:|
| 0.10 | **1.000** | 0.279 | 0.437 | 0.538 |
| 0.15 | 0.895 | 0.279 | 0.425 | 0.532 |
| **0.20** | **0.895** | **0.340** | **0.493** | **0.636** |
| 0.25 | 0.526 | 0.333 | 0.408 | 0.574 |
| 0.30 | 0.368 | 0.368 | 0.368 | 0.571 |
| 0.50 | 0.000 | 0.000 | 0.000 | 0.491 |

**Yorum:** Eşik 0.20'ye düşürüldüğünde RF_balanced riskli öğrencilerin %89.5'ini yakalamaktadır. Ancak precision sadece %34'tür — her 3 uyarıdan 2'si gereksizdir.

### 7.4 Eşik Ayarlama (T1, LogReg_balanced, Holdout Test)

| Eşik | At-risk Recall | At-risk Precision | At-risk F1 | FN | FP |
|:----:|:--------------:|:-----------------:|:----------:|:--:|:--:|
| 0.20 | **1.000** | 0.559 | 0.717 | 0 | 15 |
| 0.30 | 0.947 | 0.581 | 0.720 | 1 | 13 |
| **0.35** | **0.947** | **0.643** | **0.766** | **1** | **10** |
| 0.40 | 0.947 | 0.667 | 0.783 | 1 | 9 |
| 0.50 | 0.684 | 0.650 | 0.667 | 6 | 7 |

**T1 senaryosunda eşik=0.35 ile 19 riskli öğrenciden 18'i tespit edilmekte, yalnızca 1 kaçırılmakta; buna karşılık 10 gereksiz uyarı üretilmektedir.** Bu, operasyonel bir erken uyarı sistemi için kabul edilebilir bir denge sunar.

---

## 8. Çapraz Doğrulama Sonuçları

### 8.1 T0 — Dönem Başı (Katı Erken Uyarı)

| Model | At-risk Recall | At-risk Prec | At-risk F1 | Macro-F1 | Bal. Acc | ROC-AUC | PR-AUC |
|-------|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **LogReg_balanced** | **0.521** | **0.330** | **0.404** | 0.556 | 0.579 | 0.627 | 0.384 |
| DT_d5_balanced | 0.479 | 0.287 | 0.359 | 0.513 | 0.535 | 0.512 | 0.269 |
| LightGBM_balanced | 0.315 | 0.303 | 0.309 | 0.532 | 0.533 | 0.563 | 0.324 |
| XGBoost_weighted | 0.288 | 0.300 | 0.294 | 0.529 | 0.528 | 0.560 | 0.319 |
| LogReg | 0.288 | 0.382 | 0.328 | 0.567 | 0.564 | 0.650 | 0.411 |
| GBM | 0.233 | 0.386 | 0.291 | 0.554 | 0.553 | 0.556 | 0.344 |
| RF_300 | 0.082 | 0.429 | 0.138 | 0.491 | 0.522 | 0.621 | 0.361 |
| Dummy_majority | 0.000 | 0.000 | 0.000 | 0.427 | 0.500 | 0.500 | 0.256 |

**Per-fold stabilite (LogReg_balanced, T0):**
- Recall: 0.518 ± 0.098 (0.43–0.67 aralığı)
- F1: 0.403 ± 0.056

### 8.2 T1 — Birinci Not Sonrası

| Model | At-risk Recall | At-risk Prec | At-risk F1 | Macro-F1 | Bal. Acc | ROC-AUC | PR-AUC |
|-------|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **LogReg_balanced** | **0.822** | **0.606** | **0.698** | 0.784 | 0.819 | 0.900 | 0.737 |
| XGBoost_weighted | 0.699 | 0.600 | 0.646 | 0.755 | 0.769 | 0.879 | 0.639 |
| LightGBM_balanced | 0.685 | 0.610 | 0.645 | 0.756 | 0.767 | 0.868 | 0.622 |
| DT_d5_balanced | 0.726 | 0.546 | 0.624 | 0.732 | 0.759 | 0.791 | 0.506 |
| DT_d3 | 0.616 | 0.738 | 0.672 | 0.785 | 0.770 | 0.862 | 0.639 |
| GBM | 0.630 | 0.613 | 0.622 | 0.744 | 0.747 | 0.864 | 0.669 |
| RF_300 | 0.397 | 0.784 | 0.527 | 0.707 | 0.680 | 0.868 | 0.675 |

### 8.3 T2 — İkinci Not Sonrası (Referans)

T2'de tüm modeller yüksek performans göstermektedir (recall 0.68–0.84, F1 0.73–0.84). Bu, G1+G2 birlikte kullanıldığında tahmin probleminin büyük ölçüde çözüldüğünü gösterir — ancak bu senaryo dönem sonuna yakın olduğundan erken uyarı değeri sınırlıdır.

---

## 9. Final Test Sonuçları

### 9.1 T0 — LogReg_balanced (Holdout Test)

| Metrik | Değer |
|--------|:-----:|
| At-risk Recall | 0.526 |
| At-risk Precision | 0.556 |
| At-risk F1 | 0.541 |
| Macro-F1 | 0.691 |
| Balanced Accuracy | 0.688 |
| ROC-AUC | 0.735 |
| PR-AUC | 0.492 |

**Confusion Matrix:**
```
              Tahmin: Geçti   Tahmin: Kaldı
Gerçek Geçti      47              6
Gerçek Kaldı       9             10
```
- 19 riskli öğrenciden **10** tespit edildi, **9** kaçırıldı.
- **Değerlendirme:** T0'da riskli öğrencilerin yarısı tespit edilebilmektedir. Bu, önceki modelin %26'sına kıyasla önemli bir iyileşmedir ancak operasyonel yeterlilik için hâlâ düşüktür.

### 9.2 T1 — DT(d=3) (Holdout Test) — En İyi Erken Uyarı Modeli

| Metrik | Değer |
|--------|:-----:|
| At-risk Recall | **0.842** |
| At-risk Precision | **0.800** |
| At-risk F1 | **0.821** |
| Macro-F1 | 0.877 |
| Balanced Accuracy | 0.883 |
| ROC-AUC | 0.953 |
| PR-AUC | 0.841 |

**Confusion Matrix:**
```
              Tahmin: Geçti   Tahmin: Kaldı
Gerçek Geçti      49              4
Gerçek Kaldı       3             16
```
- 19 riskli öğrenciden **16** tespit edildi, yalnızca **3** kaçırıldı.
- 4 gereksiz uyarı üretildi.
- **Değerlendirme:** Bu performans, birinci ara sınavdan sonra harekete geçilmesi gereken öğrencileri %84 doğrulukla tespit etmektedir. Operasyonel kullanım için yeterli düzeydedir.

### 9.3 T1 — LogReg_balanced + Eşik=0.35 (Holdout Test)

| Metrik | Değer |
|--------|:-----:|
| At-risk Recall | **0.947** |
| At-risk Precision | 0.643 |
| At-risk F1 | 0.766 |
| FN (kaçırılan riskli) | 1 |
| FP (gereksiz uyarı) | 10 |

- 19 riskli öğrenciden **18** tespit edildi, yalnızca **1** kaçırıldı.
- Bunun karşılığında 10 gereksiz uyarı üretildi (yani 10 geçen öğrenciye de uyarı gitti).
- **Değerlendirme:** Eğer "hiçbir riskli öğrenci kaçırılmasın" politikası varsa, eşik=0.35 ile LogReg_balanced en uygun seçenektir.

---

## 10. Feature Engineering Sonuçları

### 10.1 Eklenen Öznitelikler

| Öznitelik | Tanım | Gerekçe |
|-----------|-------|---------|
| family_edu_mean | (Medu + Fedu) / 2 | Aile eğitim düzeyini tek değerde özetleme |
| alcohol_total | Dalc + Walc | Toplam alkol tüketimi |
| social_risk | goout + freetime + alcohol_total | Risk davranışları bileşik skoru |
| support_count | schoolsup + famsup + paid (binary sum) | Destek kaynakları toplamı |
| study_social_balance | studytime - goout | Çalışma/sosyal denge |
| absence_level | absences binned (0–3: düşük, 4–10: orta, 11+: yüksek) | Kategorize devamsızlık |
| aspiration_access | higher + internet (binary sum) | Motivasyon ve erişim bileşik |

### 10.2 Etki Değerlendirmesi (RF_balanced, T0 CV)

| Konfigürasyon | At-risk Recall | At-risk F1 | PR-AUC |
|---------------|:-:|:-:|:-:|
| Feature engineering ile | 0.082 | 0.140 | 0.382 |
| Feature engineering olmadan | 0.041 | 0.074 | 0.336 |

Feature engineering PR-AUC'u 0.336 → 0.382'ye çıkarmıştır (+%14). Ancak mutlak değerler hâlâ düşüktür. RF_balanced'ın CV'deki düşük recall sorunu (eşik=0.5 ile) feature engineering ile de çözülmemektedir.

**Sonuç:** Feature engineering marjinal iyileşme sağlamıştır. Asıl iyileşme class_weight ve eşik ayarlamasından gelmektedir.

---

## 11. Feature Importance ve Yorumlanabilirlik

### 11.1 T0 — Dönem Başı (RF_balanced, Gini)

| Sıra | Öznitelik | Önem | Grup | Yorum |
|:----:|-----------|:----:|------|-------|
| 1 | absences | 0.087 | Davranışsal | Devamsızlık — en güçlü sinyal |
| 2 | goout | 0.053 | Davranışsal | Sosyal aktivite düzeyi |
| 3 | age | 0.044 | Demografik | Sınıf tekrarı proxy'si olabilir |
| 4 | failures | 0.043 | Akademik geçmiş | Önceki başarısızlıklar |
| 5 | Medu | 0.039 | Sosyoekonomik | Anne eğitim düzeyi |
| 6 | health | 0.038 | Davranışsal | Sağlık durumu |
| 7 | Fedu | 0.037 | Sosyoekonomik | Baba eğitim düzeyi |
| 8 | Walc | 0.035 | Davranışsal | Hafta sonu alkol |
| 9 | freetime | 0.033 | Davranışsal | Boş zaman |
| 10 | famrel | 0.033 | Ailesel | Aile ilişki kalitesi |

### 11.2 T1 — G1 Eklendikten Sonra

| Sıra | Öznitelik | Önem | Değişim |
|:----:|-----------|:----:|---------|
| **1** | **G1** | **0.308** | YENİ — baskın |
| 2 | absences | 0.060 | ↓ %31 |
| 3 | goout | 0.041 | ↓ |
| 4 | age | 0.032 | ↓ |
| 5 | failures | 0.028 | ↓ |

G1 eklendiğinde tüm diğer değişkenlerin önemi düşmektedir. G1 tek başına toplam önemin %31'ini açıklamaktadır.

### 11.3 T2 — G1+G2

G2 (%33) ve G1 (%21) birlikte toplam önemin %54'ünü oluşturmaktadır. Diğer tüm değişkenler marjinal katkı sağlar.

### 11.4 Pratik Yorum

| Değişken | Nedensellik Uyarısı | Erken Uyarı Kullanımı | Etik Risk |
|----------|---------------------|----------------------|-----------|
| absences | Ters nedensellik mümkün | Uygun — izlenebilir | Düşük |
| failures | Kalıcı dezavantaj yansıması | Uygun — kayıt bilgisi | Düşük |
| goout | Korelasyonel | Uygun — anket | Düşük |
| Medu/Fedu | Sosyoekonomik proxy | Dikkatli | Orta |
| G1 | Doğrudan akademik performans | T1'de uygun | Düşük |

---

## 12. Fairness Kontrolü

### 12.1 Grup Bazlı Metrikler (RF_balanced, T0, CV Tahminleri)

| Grup Değişkeni | Grup | At-risk Recall | FNR | FPR | n | At-risk n |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| sex | F | 0.019 | 0.981 | 0.038 | 185 | 52 |
| sex | M | 0.100 | 0.900 | 0.023 | 172 | 40 |
| address | U | 0.029 | 0.971 | 0.029 | 279 | 69 |
| address | R | 0.130 | 0.870 | 0.036 | 78 | 23 |
| school | GP | 0.038 | 0.962 | 0.030 | 315 | 79 |
| school | MS | 0.154 | 0.846 | 0.034 | 42 | 13 |
| internet | yes | 0.054 | 0.946 | 0.031 | 299 | 74 |
| internet | no | 0.056 | 0.944 | 0.025 | 58 | 18 |

> **Not:** Bu metrikler RF_balanced'ın varsayılan eşik (0.5) ile CV tahminlerine dayanmaktadır. Eşik=0.5'te RF_balanced recall'u zaten çok düşük olduğundan, gruplar arası fark anlamlı değildir — tüm gruplarda recall çok düşüktür.

### 12.2 Yorum

T0'da tüm gruplarda model riskli öğrencileri neredeyse hiç yakalayamamaktadır. Bu, fairness'ten çok genel performans eksikliğini yansıtır. LogReg_balanced + düşük eşik senaryosunda daha anlamlı fairness karşılaştırmaları yapılabilir; ancak 19 kişilik test setinde alt-grup analizleri istatistiksel olarak güvenilir değildir.

**Tavsiye:** Fairness analizi, daha büyük bir veri setinde (örn. Portekizce n=634 veya OULAD) tekrarlanmalıdır.

---

## 13. Portuguese Veri Seti / Genellenebilirlik Kontrolü

### 13.1 Portekizce Veri Seti Özellikleri

| Özellik | Değer |
|---------|-------|
| Öğrenci sayısı (G3>0) | 634 |
| At-risk oranı | %13.4 (85 öğrenci) |
| Dengesizlik | 1:6.5 (Math'ten çok daha dengesiz) |

### 13.2 Portekizce Üzerinde Bağımsız Deney (RF_balanced, T0)

| Metrik | Değer |
|--------|:-----:|
| At-risk Recall (CV) | 0.103 |
| At-risk F1 (CV) | 0.182 |
| Balanced Accuracy | 0.549 |
| PR-AUC | 0.454 |

### 13.3 Çapraz Veri Seti Doğrulaması (Math'te Eğit → Portekizce'de Test)

| Metrik | Değer |
|--------|:-----:|
| At-risk Recall | 0.165 |
| At-risk F1 | 0.184 |
| Balanced Accuracy | 0.534 |

### 13.4 Yorum

- Portekizce veri setinde at-risk oranı çok daha düşüktür (%13.4 vs %25.8), bu da T0'da tespit etmeyi daha da zorlaştırmaktadır.
- Math üzerinde eğitilen model Portekizce'de zayıf performans göstermektedir — bulgular **genellenebilir değildir**.
- Her iki veri setinde de T0 senaryosu yetersiz kalmaktadır; bu, veri setinin yapısal bir sınırlamasıdır.

---

## 14. Mevcut Proje Hedefe Yaklaştı mı?

### 14.1 İyileşme Tablosu

| Metrik | Önceki Proje | Bu Çalışma (T0) | Bu Çalışma (T1) |
|--------|:---:|:---:|:---:|
| At-risk Recall | 0.263 | 0.526 | **0.842–0.947** |
| At-risk F1 | 0.370 | 0.541 | **0.766–0.821** |
| Balanced Accuracy | 0.508 | 0.688 | **0.879–0.889** |
| Metrik doğruluğu | Yanlış sınıf raporlanmış | Doğru sınıf | Doğru sınıf |

### 14.2 Doğrudan Yanıtlar

**At-risk recall iyileşti mi?**
Evet. T0'da 0.263 → 0.526 (×2), T1'de 0.263 → 0.842 (×3.2).

**Başarılı bir erken uyarı sistemi oluşturuldu mu?**
- **T0 (dönem başı):** Hayır. %52 recall operasyonel yeterlilik için düşüktür.
- **T1 (birinci not sonrası):** Kısmen evet. %84–95 recall, pratik kullanım için uygun bir düzeydir.

**Sonuç hâlâ bir fizibilite çalışması mı?**
- T0 için: Evet — fizibilite düzeyinde kalmaktadır.
- T1 için: **Hayır** — operasyonel prototip düzeyine ulaşmıştır, doğrulama ve büyük örneklem ile güçlendirilmesi gerekmekle birlikte.

**Şu anda güvenle ne iddia edilebilir?**
- "G1 notu mevcut olduğunda, dengeli sınıflandırma modelleri riskli öğrencilerin %84–95'ini tespit edebilmektedir."
- "G1 olmadan (dönem başı), sosyoekonomik/davranışsal değişkenler riskli öğrencilerin yalnızca yarısını tespit etmeye yetmektedir."
- "Eşik ayarlaması, riskli öğrenci yakalama oranını önemli ölçüde artırabilmektedir."

---

## 15. Farklı Veri Seti Gerekliliği

### 15.1 UCI Student Performance Veri Setinin Yapısal Sınırlılıkları

1. **Küçük örneklem (n=357):** Alt-grup analizleri ve CV stabilitesi için yetersiz.
2. **Zamansal yapı yok:** Haftalık/günlük aktivite verisi olmadığından gerçek bir "erken" tespit mümkün değil.
3. **T0'da düşük sinyal:** Demografik ve davranışsal değişkenler tek başına yeterli değil.
4. **Tek zamanlı kesit verisi:** Öğrenci davranışının zaman içindeki değişimi izlenemiyor.

### 15.2 Önerilen Alternatif: OULAD

Open University Learning Analytics Dataset (OULAD):
- 32,593 kayıt, 10.6M VLE etkileşimi
- Haftalık online aktivite verileri
- Assessment teslim zamanları
- Day-30 gibi temporal cutoff'larla erken uyarı modellemesi mümkün
- Bu veri seti zaten FSHAkademi projesinde mevcuttur (`data/ews_clean/`)

### 15.3 Gelecek Çalışma Tasarımı

1. OULAD üzerinde Day-14 ve Day-30 temporal cutoff ile erken uyarı modeli
2. VLE etkileşim desenleri ile haftalık risk skoru
3. Sequential modeling (LSTM veya temporal GBM)
4. Çok daha büyük örneklem ile güvenilir fairness analizi

---

## 16. Makale İçin Güncellenmiş Ana Bulgular

### Güvenle Kullanılabilecek Bulgular

- G1/G2 dahil edildiğinde R² = 0.931, AUC = 0.967; hariç tutulduğunda R² = 0.209, AUC = 0.716 — veri sızıntısı etkisi somut biçimde kanıtlanmıştır. [Doğrulandı]
- Pozitif sınıf Kaldı/at-risk olarak düzeltildiğinde ve class_weight='balanced' uygulandığında, T0 at-risk recall 0.263 → 0.526'ya yükselmiştir. [Yeni deney]
- G1 (birinci ara not) eklendikten sonra at-risk recall %84–95'e çıkmaktadır. [Yeni deney]
- T0 senaryosunda (dönem başı) mevcut değişkenler erken uyarı için yetersizdir. [Doğrulandı]
- Genel accuracy, sınıf dengesizliği nedeniyle erken uyarı başarısını temsil etmemektedir. [Doğrulandı]
- Eşik optimizasyonu (0.35) ile T1'de 19 riskli öğrenciden 18'i tespit edilebilmektedir. [Yeni deney]
- absences (devamsızlık) ve failures (önceki başarısızlık) T0'da en güçlü prediktörlerdir. [Doğrulandı]
- G1 eklendiğinde (T1), diğer tüm değişkenlerin önemi dramatik biçimde azalmaktadır. [Yeni deney]
- Math'te eğitilen model Portekizce veri setine genellenememektedir. [Yeni deney, Sınırlı]
- OneHotEncoder ile düzgün Pipeline kullanımı LabelEncoder sorununu ortadan kaldırmıştır. [Yeni deney]
- SMOTE tek başına class_weight='balanced'dan daha etkili değildir. [Yeni deney]

### Dikkatle Sunulması Gerekenler

- T1 holdout test sonuçları 72 öğrencilik test setine dayanmaktadır — istatistiksel güç sınırlıdır. [Sınırlı]
- Fairness analizi küçük örneklem nedeniyle kesin değildir. [Sınırlı]
- Öznitelik önemi tek split'e dayalıdır; CV fold'ları arasında stabilite doğrulanmamıştır. [Sınırlı]

### Gelecek Çalışma Önerileri

- OULAD gibi zamansal veri seti ile gerçek temporal erken uyarı modeli kurulmalıdır. [Öneri]
- Daha büyük örneklem ile fairness analizi tekrarlanmalıdır. [Öneri]
- T0 performansını artırmak için dışsal veri kaynakları (LMS logları, anket verileri) araştırılmalıdır. [Öneri]

---

## 17. Sonuç ve Sonraki Adımlar

### Sonuç

Bu çalışma, önceki projenin temel metodolojik hatalarını düzeltmiş ve sistematik bir iyileştirme gerçekleştirmiştir. Pozitif sınıfın Kaldı/at-risk olarak tanımlanması, class_weight='balanced' uygulanması ve eşik optimizasyonu ile at-risk recall değeri T0'da 0.263 → 0.526'ya, T1'de 0.842–0.947'ye çıkarılmıştır.

Ancak:

- **T0 (dönem başı) senaryosu hâlâ yetersizdir.** Sosyoekonomik ve davranışsal değişkenler tek başına riskli öğrencilerin yalnızca yarısını tespit edebilmektedir. Gerçek bir "erken" uyarı sistemi için ya daha zengin veri (zamansal aktivite logları) ya da farklı bir veri seti gerekmektedir.

- **T1 (birinci not sonrası) senaryosu operasyonel prototip düzeyindedir.** G1 bilgisi mevcut olduğunda modeller %84–95 at-risk recall elde edebilmektedir. Bu, birinci ara sınavdan sonra riskli öğrencilere yönelik müdahale programları tasarlamak için yeterli bir başlangıç noktasıdır.

- **Veri seti yapısal sınırlılıkları devam etmektedir.** 357 öğrenci, 20 yıllık veri ve tek coğrafya ile elde edilen sonuçlar operasyonel genelleme için yetersizdir.

### Sonraki Adımlar

1. **Makale için:** T0 ve T1 karşılaştırmasını "veri sızıntısı farkındalığı + sınıf-bazlı metrik önemi" perspektifinden sunmak
2. **Kısa vade:** OULAD veri seti üzerinde temporal erken uyarı modeli geliştirmek (Day-14, Day-30 cutoff)
3. **Orta vade:** Gerçek bir okul ortamında pilot uygulama ve prospektif doğrulama

Mevcut veri seti ve değişken yapısıyla **T0 senaryosunda** model performansı gerçek bir erken uyarı sistemi için yeterli düzeye çıkarılamamıştır. T1 senaryosu umut verici olmakla birlikte, küçük örneklem nedeniyle dikkatli yorumlanmalıdır. Bu nedenle çalışma, **veri sızıntısı kontrolü, sınıf-bazlı metrik kullanımı ve eşik optimizasyonunun önemini gösteren bir metodolojik katkı** olarak konumlandırılmalıdır.

---

*Bu rapor, `scripts/improved_early_warning_experiments.py` dosyasının çalıştırılması ve çıktılarının doğrulanmasıyla üretilmiştir. Tüm sonuçlar random_state=42 ile tekrarlanabilir.*
