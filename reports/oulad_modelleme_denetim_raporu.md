# OULAD Kullanımı ve Modelleme Durumu Denetim Raporu

**Rapor Tarihi:** 2026-05-18
**Proje:** FSH Akademi — Early Warning System (EWS) for Student Performance Prediction
**Denetim Yöntemi:** Tüm dosyalar, scriptler, çıktılar ve raporlar doğrudan repo içeriğinden doğrulandı.

---

## 1. Yönetici Özeti

| Soru | Yanıt | Durum |
|---|---|---|
| OULAD verisi repoda mevcut mu? | **Evet** — 3 ayrı kopyada (source1_kmi, source2_uci, ews_clean) | ✅ Doğrulandı |
| OULAD üzerinde modelleme yapılmış mı? | **Evet** — 8 model + hiperparametre ayarı + eşik optimizasyonu | ✅ Doğrulandı |
| Metrikler raporlanmış mı? | **Evet** — arena_results.csv, tuning_results.csv, model_evaluation_report.md | ✅ Doğrulandı |
| Hedef değişken doğru mu? | **Evet** — At-Risk = Fail + Withdrawn (%52.8) | ✅ Doğrulandı |
| Zaman kesiti kullanılmış mı? | **Yalnızca Gün 30** — çoklu kesit (7, 14, 60) henüz yapılmamış | ⚠️ Kısmen |
| Sızıntı kontrolü var mı? | **Evet** — cutoff_day parametresi ile VLE ve değerlendirme verileri filtreleniyor | ✅ Doğrulandı |
| Çoklu zaman kesiti var mı? | **Hayır** — yalnızca Day 30 deneyleri yapılmış | ❌ Eksik |
| Fairness analizi var mı? | **Hayır** — gender, imd_band, disability bazlı denetim yapılmamış | ❌ Eksik |
| Modül bazlı genelleme testi var mı? | **Hayır** — tüm modüller birlikte eğitilmiş | ❌ Eksik |
| SHAP açıklanabilirlik analizi var mı? | **Hayır** — dosya mevcut ama içi boş (yalnızca docstring) | ❌ Eksik |
| Kaydedilmiş model dosyası var mı? | **Hayır** — .pkl, .joblib veya .model dosyası yok | ❌ Eksik |

### En Büyük Boşluk
Çoklu zaman kesiti (day 7, 14, 30, 60) karşılaştırması yapılmamıştır. Bu, erken uyarı sistemi iddiasının temelini oluşturan "ne kadar erken, ne kadar doğru?" sorusunu cevaplayamaz durumdadır.

### Önerilen Sonraki Adım
Mevcut pipeline **devam ettirilebilir** durumdadır. `build_temporal_features(cutoff_day=N)` ve `build_assessment_features(cutoff_day=N)` fonksiyonları cutoff_day parametresini zaten kabul etmektedir. Day 7, 14, 30, 60 için paralel deneyler yapılması, fairness ve SHAP analizlerinin eklenmesi yeterlidir.

---

## 2. Repoda Bulunan OULAD Dosyaları

### 2.1 Ham Veri Kaynakları

| Dosya / Klasör | Tür | Satır × Sütun | İçerik | Durum |
|---|---|---|---|---|
| `data/source1_kmi/studentInfo.csv` | Ham CSV | 32.593 × 12 | KMi portalından indirilen orijinal | ✅ Doğrulandı |
| `data/source1_kmi/studentVle.csv` | Ham CSV | 10.655.280 × 6 | VLE tıklama verileri | ✅ Doğrulandı |
| `data/source1_kmi/studentAssessment.csv` | Ham CSV | 173.912 × 5 | Değerlendirme puanları | ✅ Doğrulandı |
| `data/source1_kmi/studentRegistration.csv` | Ham CSV | 32.593 × 5 | Kayıt/terk tarihleri | ✅ Doğrulandı |
| `data/source1_kmi/courses.csv` | Ham CSV | 22 × 3 | Ders kataloğu | ✅ Doğrulandı |
| `data/source1_kmi/assessments.csv` | Ham CSV | 206 × 6 | Değerlendirme meta verisi | ✅ Doğrulandı |
| `data/source1_kmi/vle.csv` | Ham CSV | 6.364 × 6 | VLE sayfa kataloğu | ✅ Doğrulandı |
| `data/source2_uci/*` | Ham CSV | Aynı | UCI Repository kopyası | ✅ Doğrulandı |
| `data/source3_github/*` | Ham CSV | Aynı | GitHub R paketi kopyası | ✅ Doğrulandı |

### 2.2 Temizlenmiş Parquet Dosyaları

| Dosya | Boyut | Satır × Sütun | Tip Dönüşümü | Durum |
|---|---|---|---|---|
| `data/ews_clean/student_info.parquet` | 274 KB | 32.593 × 12 | Category + int tipler | ✅ Doğrulandı |
| `data/ews_clean/student_vle.parquet` | 28.9 MB | 10.655.280 × 6 | int32 + category | ✅ Doğrulandı |
| `data/ews_clean/student_assessment.parquet` | 696 KB | 173.912 × 5 | Float32 + bool + int32 | ✅ Doğrulandı |
| `data/ews_clean/student_registration.parquet` | 231 KB | 32.593 × 5 | Int16 (nullable) | ✅ Doğrulandı |
| `data/ews_clean/courses.parquet` | 2.8 KB | 22 × 3 | int16 + category | ✅ Doğrulandı |
| `data/ews_clean/assessments.parquet` | 6.2 KB | 206 × 6 | Int16 + category + float32 | ✅ Doğrulandı |
| `data/ews_clean/vle.parquet` | 45 KB | 6.364 × 6 | category + Int16 | ✅ Doğrulandı |

---

## 3. OULAD Veri Yapısı (Doğrulanmış)

| Metrik | Değer | Doğrulama |
|---|---|---|
| Toplam öğrenci-ders kaydı | 32.593 | ✅ studentInfo satır sayısı |
| Benzersiz öğrenci | 28.785 | ✅ id_student unique sayısı |
| Modül sayısı | 7 | ✅ code_module unique (AAA-GGG) |
| Sunum sayısı | 22 | ✅ courses tablosu |
| VLE log kaydı | 10.655.280 | ✅ student_vle satır sayısı |
| Değerlendirme kaydı | 173.912 | ✅ student_assessment satır sayısı |
| VLE etkinliği olan öğrenci | 26.074 | ✅ student_vle'de unique id_student |
| Değerlendirmesi olan öğrenci | 23.369 | ✅ student_assessment'te unique id_student |

### final_result Dağılımı (Doğrulanmış)

| Sonuç | Sayı | Oran |
|---|---:|---:|
| Pass | 12.361 | 37.9% |
| Withdrawn | 10.156 | 31.2% |
| Fail | 7.052 | 21.6% |
| Distinction | 3.024 | 9.3% |
| **At-Risk (Fail + Withdrawn)** | **17.208** | **52.8%** |
| **Safe (Pass + Distinction)** | **15.385** | **47.2%** |

---

## 4. Daha Önce Yapılmış OULAD Ön İşleme

| İşlem / Çıktı | Dosya | Açıklama | Durum |
|---|---|---|---|
| Çoklu kaynak karşılaştırması | `reports/OULAD_Source_Analysis_Report.md` | 4 kaynak karşılaştırıldı, KMi kanonik seçildi | ✅ Doğrulandı |
| CSV → Parquet dönüşümü | `src/data/ingestion_pipeline.py` → `data/ews_clean/*.parquet` | Tip dönüşümü, NA normalizasyonu, doğrulama | ✅ Doğrulandı |
| Standardize yükleyiciler | `src/data/loaders.py` | load_target(), load_student_vle() vb. | ✅ Doğrulandı |
| Zamansal özellik mühendisliği | `src/features/temporal.py` | VLE tıklama, haftalık trend, entopi, pre-course | ✅ Doğrulandı |
| Değerlendirme özellik müh. | `src/features/assessment.py` | Puan, teslim gecikmesi, TMA/CMA ayrımı | ✅ Doğrulandı |
| Demografik özellik müh. | `src/features/demographic.py` | Ordinal kodlama, one-hot, kayıt zamanlaması | ✅ Doğrulandı |
| Hedef değişken tanımı | `src/data/loaders.py:load_target()` | at_risk = Fail + Withdrawn | ✅ Doğrulandı |
| Mimari karar belgeleri (ADR) | `docs/architecture_and_decisions.md` | ADR-001 ~ ADR-004 | ✅ Doğrulandı |
| Kayıtlı özellik matrisi (CSV/parquet) | — | Özellik matrisi her seferde yeniden hesaplanıyor | ❌ Yok |
| Çoklu kesit özellik matrisleri | — | Yalnızca Day 30 | ❌ Yok (Day 7, 14, 60 eksik) |

---

## 5. Daha Önce OULAD Üzerinde Model Eğitilmiş mi?

**Evet. OULAD üzerinde tamamlanmış ve metrikleri raporlanmış iki aşamalı modelleme çalışması doğrulanmıştır.**

### Aşama 1: Grand Model Arena (8 Model Karşılaştırması)

| Model | Veri | Hedef | Cutoff | Accuracy | Precision | Recall | F1 | ROC-AUC | Durum |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| Logistic Regression | OULAD | At-Risk | Day 30 | 0.7383 | 0.7556 | 0.7455 | 0.7505 | 0.8198 | ✅ Doğrulandı |
| K-Nearest Neighbors | OULAD | At-Risk | Day 30 | 0.7204 | 0.7626 | 0.6830 | 0.7206 | 0.7929 | ✅ Doğrulandı |
| Gaussian Naive Bayes | OULAD | At-Risk | Day 30 | 0.6486 | 0.6216 | 0.8544 | 0.7197 | 0.7538 | ✅ Doğrulandı |
| SVM (RBF) | OULAD | At-Risk | Day 30 | 0.7619 | 0.8072 | 0.7214 | 0.7619 | 0.8412 | ✅ Doğrulandı |
| Random Forest | OULAD | At-Risk | Day 30 | 0.7665 | 0.8095 | 0.7295 | 0.7674 | **0.8533** | ✅ Doğrulandı |
| XGBoost | OULAD | At-Risk | Day 30 | 0.7662 | 0.7965 | 0.7484 | 0.7717 | 0.8523 | ✅ Doğrulandı |
| LightGBM | OULAD | At-Risk | Day 30 | 0.7656 | 0.7983 | 0.7440 | 0.7702 | 0.8477 | ✅ Doğrulandı |
| MLP Neural Network | OULAD | At-Risk | Day 30 | 0.7432 | 0.7842 | 0.7086 | 0.7445 | 0.8186 | ✅ Doğrulandı |

**Kaynak:** `reports/arena_results.csv`, `reports/arena_results.md`
**Kod:** `src/models/train_arena.py`
**Özellik sayısı:** 71
**Örneklem:** 26.074 train / 6.518 test (80/20 stratified split)

### Aşama 2: Hiperparametre Ayarı ve Eşik Optimizasyonu

| Model | Eşik | Accuracy | Precision | Recall | F1 | ROC-AUC | CV | Durum |
|---|---:|---:|---:|---:|---:|---:|---|---|
| XGBoost (Baseline) | 0.500 | 0.7662 | 0.7965 | 0.7484 | 0.7717 | 0.8523 | Hayır | ✅ Doğrulandı |
| **XGBoost (Tuned)** | **0.410** | 0.7628 | 0.7540 | **0.8175** | **0.7845** | **0.8583** | 5-Fold CV | ✅ Doğrulandı |
| LightGBM (Baseline) | 0.500 | 0.7656 | 0.7983 | 0.7440 | 0.7702 | 0.8477 | Hayır | ✅ Doğrulandı |
| LightGBM (Tuned) | 0.385 | 0.7563 | 0.7379 | 0.8350 | 0.7834 | 0.8580 | 5-Fold CV | ✅ Doğrulandı |

**Kaynak:** `reports/tuning_results.csv`, `reports/tuning_results.md`
**Kod:** `src/models/tuning.py`
**Optimizasyon:** Optuna TPE, 80 deneme, 5-Fold Stratified CV
**Amaç:** ROC-AUC maksimizasyonu (CV) + F1 eşik optimizasyonu

### Aşama 3: Üretim Şampiyonu Seçimi

| Öznitelik | Değer |
|---|---|
| Seçilen model | XGBoost (Tuned) |
| Eşik | 0.410 |
| ROC-AUC | 0.8583 |
| F1-Score | 0.7845 |
| Recall (At-Risk) | 0.8175 |
| Precision (At-Risk) | 0.7540 |
| Genelleme farkı (AUC) | 0.0347 — SAĞLIKLI |

**Kaynak:** `docs/model_evaluation_report.md`

---

## 6. Hedef Değişken Kontrolü

| Kontrol | Sonuç | Kanıt |
|---|---|---|
| Hedef değişken tanımı | at_risk = Fail + Withdrawn | `src/data/loaders.py:64` |
| Pozitif sınıf | At-Risk (1) | `train_arena.py:59 — feature_cols "at_risk" hariç tutuluyor` |
| Negatif sınıf | Pass + Distinction (0) | `loaders.py: isin(["Withdrawn", "Fail"])` |
| Sınıf dengesi | %52.8 At-Risk / %47.2 Safe | `arena_results.md:30` doğrulanmış |
| Metrik pos_label | 1 (At-Risk) | `train_arena.py:178-181 — pos_label=1` |

**Durum:** ✅ Doğrulandı — Hedef değişken doğru ve tutarlı biçimde uygulanmıştır.

---

## 7. Zaman Kesiti / Early Warning Kontrolü

| Cutoff | Feature Fonksiyonu Destekliyor mu? | Model Eğitilmiş mi? | Metrik Var mı? | Sızıntı Kontrolü | Durum |
|---|---|---|---|---|---|
| Day 7 | ✅ (`cutoff_day=7` parametrik) | ❌ Yok | ❌ Yok | Mimari olarak destekli | ⚠️ Yapılmamış |
| Day 14 | ✅ (`cutoff_day=14` parametrik) | ❌ Yok | ❌ Yok | Mimari olarak destekli | ⚠️ Yapılmamış |
| **Day 30** | ✅ | **✅ 8 model + tuning** | **✅ Tam metrik seti** | ✅ Doğrulandı | ✅ Tamamlanmış |
| Day 60 | ✅ (`cutoff_day=60` parametrik) | ❌ Yok | ❌ Yok | Mimari olarak destekli | ⚠️ Yapılmamış |
| Full-course | Teknik olarak mümkün | ❌ Yok | ❌ Yok | ⚠️ Sızıntı riski yüksek | ❌ Yapılmamış |

**Kritik bulgu:** Yalnızca Day 30 için model eğitilmiştir. Erken uyarı sistemi makalesi için "zamanla tahmin gücü nasıl değişir?" sorusu cevaplanamamaktadır. Ancak pipeline mimari olarak çoklu kesiti desteklemektedir — `build_temporal_features(cutoff_day=N)` ve `build_assessment_features(cutoff_day=N)` fonksiyonları parametre alır.

---

## 8. Veri Sızıntısı Denetimi

### Day 30 Modeli İçin Sızıntı Kontrolü

| Kontrol Noktası | Kod Kanıtı | Sonuç |
|---|---|---|
| VLE tıklamaları cutoff sonrası hariç mi? | `temporal.py:16 — sv = sv[sv["date"] <= cutoff_day]` | ✅ Güvenli |
| Değerlendirme puanları cutoff sonrası hariç mi? | `assessment.py:21 — sa = sa[sa["date_submitted"] <= cutoff_day]` | ✅ Güvenli |
| final_result özellik olarak kullanılmış mı? | `train_arena.py:59 — feature_cols at_risk hariç` + `loaders.py: final_result → at_risk` | ✅ Güvenli |
| Terk tarihi (date_unregistration) özellik mi? | `demographic.py:46 — date_unregistration merge ediliyor ama sonra drop ediliyor (satır 54)` | ✅ Güvenli |
| Gelecek hafta verileri dahil mi? | `temporal.py:52 — week = (date.clip(lower=0) // 7) + 1, max_week = min(4, cutoff_day//7)` | ✅ Güvenli |

### Potansiyel Riskler (Yapılmamış Kontroller)

| Risk | Açıklama | Şiddet |
|---|---|---|
| Withdrawn öğrencilerin erken terk etkisi | Day 30'dan önce terk eden öğrenciler doğal olarak daha az VLE etkinliğine sahip — model "etkinlik yokluğunu" öğrenebilir, bu gerçek bir tahmin mi yoksa tautoloji mi? | Orta |
| Modül çapraz kontaminasyon | Aynı öğrenci birden fazla modülde → train/test bölünmesinde bilgi sızıntısı | Düşük-Orta |
| Sunum bazlı zamansal sızıntı | 2013J + 2014J + 2013B + 2014B karışık → gelecek sunumun verisi geçmişe sızabilir | Düşük |

**Genel Sızıntı Değerlendirmesi:** Mevcut pipeline Day 30 için **temel sızıntı kontrollerini doğru uygulamaktadır.** Ancak modül/sunum bazlı bölünme stratejisi (leave-one-presentation-out) henüz uygulanmamıştır.

---

## 9. Mevcut Metrikler ve Sonuçlar

### Arena Sonuçları (Day 30, Test Seti)

| Model | Accuracy | At-risk Recall | At-risk Precision | At-risk F1 | ROC-AUC | CV? |
|---|---:|---:|---:|---:|---:|---|
| Logistic Regression | 0.7383 | 0.7455 | 0.7556 | 0.7505 | 0.8198 | Hayır |
| K-Nearest Neighbors | 0.7204 | 0.6830 | 0.7626 | 0.7206 | 0.7929 | Hayır |
| Gaussian Naive Bayes | 0.6486 | 0.8544 | 0.6216 | 0.7197 | 0.7538 | Hayır |
| SVM (RBF) | 0.7619 | 0.7214 | 0.8072 | 0.7619 | 0.8412 | Hayır |
| Random Forest | 0.7665 | 0.7295 | 0.8095 | 0.7674 | 0.8533 | Hayır |
| XGBoost | 0.7662 | 0.7484 | 0.7965 | 0.7717 | 0.8523 | Hayır |
| LightGBM | 0.7656 | 0.7440 | 0.7983 | 0.7702 | 0.8477 | Hayır |
| MLP Neural Network | 0.7432 | 0.7086 | 0.7842 | 0.7445 | 0.8186 | Hayır |

### Tuning Sonuçları (Day 30, Test Seti, Optimize Edilmiş)

| Model | Eşik | Accuracy | At-risk Recall | At-risk Precision | At-risk F1 | ROC-AUC | CV? |
|---|---:|---:|---:|---:|---:|---:|---|
| **XGBoost (Tuned)** | 0.410 | 0.7628 | **0.8175** | 0.7540 | **0.7845** | **0.8583** | 5-Fold |
| LightGBM (Tuned) | 0.385 | 0.7563 | 0.8350 | 0.7379 | 0.7834 | 0.8580 | 5-Fold |

**Eksik Metrikler:**
- Macro-F1: Raporlanmamış
- Balanced Accuracy: Raporlanmamış
- PR-AUC: Raporlanmamış
- Confusion Matrix: Raporlanmamış (sayısal)
- Day 7/14/60 metrikleri: Yok
- Modül bazlı metrikler: Yok
- Fairness metrikleri: Yok

---

## 10. Mevcut İş Devam Ettirilebilir mi?

| Mevcut Bileşen | Kullanılabilir mi? | Neden | Aksiyon |
|---|---|---|---|
| `data/ews_clean/*.parquet` (7 tablo) | ✅ Evet | Doğrulanmış, tip-dönüştürülmüş, 30 MB | Olduğu gibi kullan |
| `src/data/loaders.py` | ✅ Evet | load_target() doğru hedef tanımlı | Olduğu gibi kullan |
| `src/features/temporal.py` | ✅ Evet | cutoff_day parametrik, sızıntı-güvenli | Olduğu gibi kullan (farklı cutoff'lar için) |
| `src/features/assessment.py` | ✅ Evet | cutoff_day parametrik, sızıntı-güvenli | Olduğu gibi kullan |
| `src/features/demographic.py` | ✅ Evet | Ordinal + one-hot + kayıt zamanı | Olduğu gibi kullan |
| `src/models/train_arena.py` | ✅ Evet | 8 model, temiz pipeline | CUTOFF_DAY'ı parametrik yap |
| `src/models/tuning.py` | ✅ Evet | Optuna + eşik optimizasyonu | CUTOFF_DAY'ı parametrik yap |
| `src/models/evaluate.py` | ❌ Hayır (boş) | Yalnızca docstring | Yazılması gerekiyor |
| `src/utils/metrics.py` | ❌ Hayır (boş) | Yalnızca docstring | Yazılması gerekiyor |
| `src/utils/explainability.py` | ❌ Hayır (boş) | Yalnızca docstring | Yazılması gerekiyor |
| `src/models/train.py` | ❌ Hayır (boş) | Yalnızca docstring | train_arena tarafından karşılanıyor |
| Day 30 sonuçları | ✅ Evet | Doğrulanmış metrikler | Baseline olarak referans al |

**Karar: Mevcut çalışma devam ettirilebilir.** Pipeline altyapısı sağlamdır. Eksikler yeni kod yazılarak tamamlanabilir — sıfırdan başlamaya gerek yoktur.

---

## 11. OULAD İçin Tamamlanması Gereken Modelleme Planı

Mevcut Day 30 çalışması sağlam bir temeldir. Aşağıdaki adımlar eksik kısımları tamamlar:

### Öncelik 1: Çoklu Zaman Kesiti Deneyleri

```
for cutoff in [7, 14, 30, 60]:
    X, y = build_features(cutoff_day=cutoff)
    results = train_and_evaluate(X, y, models=[LogReg, RF, XGBoost])
    save_results(cutoff, results)
```

**Çıktı:** Zaman-doğruluk eğrisi (cutoff vs AUC/recall/F1)

### Öncelik 2: Eksik Metrikler
- Macro-F1, Balanced Accuracy, PR-AUC
- Confusion matrix (sayısal)
- Per-class classification report

### Öncelik 3: Fairness Analizi
- gender bazlı metrik karşılaştırması
- imd_band bazlı (SES) metrik karşılaştırması
- disability bazlı metrik karşılaştırması
- Demographic parity ve equalized odds hesaplama

### Öncelik 4: Modül/Sunum Genelleme Testi
- Leave-one-module-out cross-validation
- Leave-one-presentation-out cross-validation
- Sonuçlar modüller arası tutarlı mı?

### Öncelik 5: SHAP Açıklanabilirlik
- Global özellik önem sıralaması
- Özellik grubu katkısı (VLE vs değerlendirme vs demografik)
- Cutoff bazlı özellik önem değişimi

### Öncelik 6: Ablation Çalışması
- Yalnızca demografik özellikler
- Yalnızca VLE özellikleri
- Yalnızca değerlendirme özellikleri
- Tüm özellikler birlikte
- Her grubun marjinal katkısı

---

## 12. Mevcut Modelin Güvenilirlik Denetimi

| Kontrol | Sonuç | Detay |
|---|---|---|
| Metrikler makul mü? | ✅ Evet | AUC 0.85, Recall 0.82 — OULAD literatürüyle uyumlu |
| Aşırı öğrenme var mı? | ✅ Kontrol edilmiş | AUC gap 0.035 (XGBoost) — sağlıklı |
| Sızıntı var mı? | ✅ Temel kontroller mevcut | cutoff_day filtreleme doğru |
| CV kullanılmış mı? | ✅ Tuning aşamasında | 5-Fold Stratified CV (Optuna) |
| Sonuçlar şüpheli yüksek mi? | ❌ Hayır | %85 AUC, Day 30'da beklenen aralıkta |
| Per-class metrikler var mı? | ✅ Kısmen | Precision/Recall/F1 at-risk sınıfı için mevcut |
| Macro metrikler var mı? | ❌ Eksik | Macro-F1, balanced accuracy raporlanmamış |
| PR-AUC var mı? | ❌ Eksik | Raporlanmamış |

**Genel güvenilirlik:** Day 30 sonuçları **güvenilir ve tutarlıdır.** Sonuçlar şüpheli yüksek değildir ve sızıntı kontrolleri doğru uygulanmıştır.

---

## 13. Makale Açısından Ne Anlama Geliyor?

| Soru | Yanıt |
|---|---|
| OULAD üzerinde çalışıldığını iddia edebilir miyiz? | **Evet** — doğrulanmış pipeline, 8 model, tuning, metrikler |
| OULAD ana veri seti olabilir mi? | **Evet** — zaten ana veri seti olarak kurgulanmış |
| UCI düşürülmeli mi? | **Hayır — ama rolü değişmeli:** ön çalışma/gösterim olarak |
| Makale başlığı değişmeli mi? | **Evet** — OULAD ve erken uyarı odaklı olmalı |
| Mevcut Day 30 sonuçları makaleye yazılabilir mi? | **Evet, ama eksiktir** — çoklu zaman kesiti olmadan "erken uyarı" iddiası zayıf kalır |

### Önerilen Makale Konumlandırması

**Başlık önerisi:**
> "Sanal Öğrenme Ortamı Verilerine Dayalı Erken Uyarı Sistemi: OULAD Üzerinde Zaman Kesitli Bir Makine Öğrenmesi Çalışması"

**Makale yapısı:**
1. UCI Student Performance → ön çalışma / veri sızıntısı gösterimi (mevcut)
2. OULAD veri seti analizi (mevcut)
3. Day 30 modelleme sonuçları (mevcut ✅)
4. Day 7/14/60 zaman kesiti karşılaştırması (yapılması gerekiyor ⚠️)
5. Fairness analizi (yapılması gerekiyor ⚠️)
6. SHAP açıklanabilirlik (yapılması gerekiyor ⚠️)

---

## 14. Net Sonuç ve Sonraki Komut

### Sonuç

**OULAD üzerinde modelleme YAPILMIŞTIR.** Day 30 kesitinde 8 model karşılaştırması, hiperparametre ayarı (Optuna, 5-fold CV) ve eşik optimizasyonu tamamlanmıştır. Şampiyon model XGBoost (Tuned): ROC-AUC = 0.8583, At-Risk Recall = 0.8175, F1 = 0.7845.

**Ancak:** Çoklu zaman kesiti (day 7, 14, 60), fairness analizi, SHAP açıklanabilirlik ve modül genelleme testleri eksiktir. Bunlar tamamlanmadan "erken uyarı sistemi" iddiası tam güçle savunulamaz.

### Devam Yolu

Mevcut pipeline **doğrudan devam ettirilebilir:**
1. `src/features/temporal.py` ve `assessment.py` zaten cutoff_day parametresini kabul ediyor
2. `src/models/train_arena.py` CUTOFF_DAY sabiti parametrik hale getirilmeli
3. Day 7, 14, 30, 60 için deneyler paralel çalıştırılmalı
4. Zaman-doğruluk eğrisi ve fairness analizi eklenmeli
5. SHAP açıklanabilirlik tamamlanmalı

### Sonraki Uygulama Komutu Özeti

> "OULAD pipeline'ını genişleterek Day 7, 14, 30, 60 zaman kesitlerinde tam modelleme deneyleri yap. Her kesit için LogReg, RF, XGBoost modellerini 5-fold Stratified CV ile eğit. Zaman-doğruluk eğrisi oluştur. Fairness analizi (gender, imd_band, disability), SHAP özellik önem analizi ve modül genelleme testlerini ekle. Sonuçları Türkçe rapor olarak yaz."
