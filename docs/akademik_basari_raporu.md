# Akademik Başarı Tahmini Projesi: Doğrulanmış Yöntem ve Bulgular Raporu

**Proje:** Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin Makine Öğrenmesi Yöntemleriyle Analizi ve Tahmini  
**Veri Seti:** UCI Student Performance Dataset (Cortez & Silva, 2008)  
**Tarih:** Mayıs 2026  
**Bağlam:** Uygulamalarla Yapay Zeka Dersi — Proje Raporu  
**Denetim Tarihi:** 18 Mayıs 2026

---

# Denetim Özeti

Bu bölüm, rapordaki tüm iddiaların proje dosyalarından doğrulanma durumunu göstermektedir.

| Kontrol Edilen Unsur | Durum | Kanıt / Dosya | Açıklama |
|---|---|---|---|
| Veri seti kaynağı | Doğrulandı | `student/student-mat.csv`, `student/student-por.csv`, `student.txt` | UCI ML Repository, Cortez & Silva 2008 |
| Veri seti boyutu (Math 395×33, Por 649×33) | Doğrulandı | Notebook Cell 4 çıktısı, dosyalar çalıştırılarak teyit edildi | Math 395 satır × 33 sütun, Por 649 × 33 |
| Eksik veri yok | Doğrulandı | `isnull().sum().sum()` = 0 (her iki veri seti) | Çalıştırılarak doğrulandı |
| Mükerrer satır yok | Doğrulandı | `duplicated().sum()` = 0 (her iki veri seti) | Çalıştırılarak doğrulandı |
| G3=0 filtreleme (Math: 38 → 357 satır) | Doğrulandı | Notebook Cell 20 çıktısı + kod çalıştırma | Math'te 38 öğrenci G3=0, filtreleme sonrası 357 |
| Ortak öğrenci sayısı | Kısmen doğrulandı | Notebook Cell 16 çıktısı: 366; `student.txt` belgesinde 382 | Fark: Python `drop_duplicates` uyguluyor, R scripti uygulamıyor. 366 proje kodunun bulduğu değerdir |
| Hedef dönüşümü (G3≥10 = Geçti) | Doğrulandı | Notebook Cell 45, 52, 53 kaynak kodları | `(y_cont >= 10).astype(int)` |
| G1/G2 sızıntı senaryosu | Doğrulandı | Notebook Cell 49, 52, 57–59 | İki senaryo açıkça tanımlanmış ve çalıştırılmış |
| Train/test split (%80/%20, stratified, rs=42) | Doğrulandı | Cell 49 (regresyon: stratified yok), Cell 52 (sınıflandırma: stratify=y) | Regresyonda stratification yok, sınıflandırmada var |
| Çapraz doğrulama | Kısmen doğrulandı | Cell 55: 5-Fold R² (regresyon) | Notebook'ta yalnızca **5-katlı regresyon CV** var; sınıflandırma CV'si notebook'ta mevcut değil |
| Regresyon modelleri (4 model × 2 senaryo) | Doğrulandı | Cell 49 + çalıştırma ile teyit | Tüm metrik değerler birebir eşleşiyor |
| Sınıflandırma modelleri (3 model × 2 senaryo) | Doğrulandı | Cell 52, 53 + çalıştırma ile teyit | Accuracy Cell 52'de; Precision/Recall/F1/AUC ek çalıştırma ile doğrulandı |
| Model metrikleri tutarlılığı | Doğrulandı | Kod yeniden çalıştırıldı | Tüm değerler notebook çıktıları ile uyumlu |
| Öznitelik önemi | Doğrulandı | Cell 53 + yeniden çalıştırma | Değerler yeniden hesaplandı; küçük yuvarlama farkları düzeltildi |
| XGBoost | Dosyalarda doğrulanamadı | Tüm notebook ve script dosyaları tarandı | XGBoost yalnızca Cell 61'de metin olarak "olası risk" bağlamında geçiyor; hiçbir model eğitilmemiş |
| K-Means kümeleme | Dosyalarda doğrulanamadı | `KMeans` import veya çağrısı bulunmuyor | Uygulanmamış |
| Fairness analizi (nicel) | Dosyalarda doğrulanamadı | Cell 65: gruplar arası ortalama G3 karşılaştırması var; formal fairness metrikleri yok | Yalnızca betimsel istatistik düzeyinde |
| SHAP | Dosyalarda doğrulanamadı | `shap` kütüphanesi import edilmemiş, `SHAP` çağrısı yok | Uygulanmamış |
| Hiperparametre optimizasyonu | Dosyalarda doğrulanamadı | `GridSearchCV`, `RandomizedSearchCV` import veya çağrısı yok | Uygulanmamış |

---

## 1. Yönetici Özeti

Bu rapor, ortaöğretim öğrencilerinin dönem sonu akademik başarılarının (G3 notu) sosyoekonomik, ailesel, davranışsal ve demografik değişkenler kullanılarak makine öğrenmesi yöntemleriyle tahmin edilip edilemeyeceğini sistematik biçimde araştırmaktadır.

**Veri seti:** Portekiz'deki iki ortaöğretim okulundan toplanan UCI Student Performance veri seti kullanılmıştır. Çalışmada Matematik alt veri seti (395 öğrenci, filtreleme sonrası 357) üzerinde modelleme yapılmıştır.

**Hedef değişken:** G3 (dönem sonu notu, 0–20). İkili sınıflandırma için G3 ≥ 10 → Geçti, G3 < 10 → Kaldı dönüşümü uygulanmıştır.

**Temel metodolojik bulgu:** Ara dönem notları (G1, G2) modele dahil edildiğinde regresyon R² = 0.931, sınıflandırma AUC = 0.967'ye ulaşmaktadır. Bu değişkenler çıkarıldığında R² = 0.209, AUC = 0.716 düzeyine inmektedir. Bu dramatik fark, G1/G2'nin veri sızıntısı (data leakage) yarattığını açıkça göstermektedir.

**En iyi model (sızıntısız senaryo):** Random Forest — Accuracy: 0.764, Recall (Geçti sınıfı): 0.943, F1 (Geçti sınıfı): 0.855, ROC-AUC: 0.716.

**Temel sınırlılık:** Küçük örneklem (n=357), coğrafi spesifiklik (2 Portekiz okulu, ~2005–2006), hiperparametre optimizasyonu yapılmamış olması ve G1/G2 olmadan düşük genel ayrım gücü (AUC = 0.716).

---

## 2. Projenin Amacı ve Araştırma Problemi

Akademik başarısızlığın erken tespiti, eğitim kurumları için kritik bir sorundur. Geleneksel yöntemlerle öğrencilerin risk altında olduğu ancak dönem sonu sınavlarından sonra anlaşılmakta, bu noktada müdahale için çok geç kalınmaktadır.

Makine öğrenmesi, dönem başındaki yapısal değişkenlerden (aile yapısı, sosyoekonomik durum, davranışsal örüntüler) yararlanarak henüz dönemin erken aşamalarında risk tahmini yapma potansiyeli taşımaktadır. Bu yaklaşım, reaktif değil proaktif bir eğitim desteği sisteminin temelini oluşturabilir.

**Araştırma soruları:**

1. Öğrencilerin dönem sonu akademik başarıları, dönem başındaki sosyoekonomik, ailesel ve davranışsal değişkenler kullanılarak tahmin edilebilir mi?
2. Hangi değişkenler akademik başarı ile en güçlü ilişkiyi göstermektedir?
3. Ara dönem notları (G1, G2) kullanılmadığında tahmin kalitesi erken uyarı sistemi için yeterli midir?
4. Veri sızıntısı (data leakage) kontrol edilmediğinde sonuçlar ne ölçüde yanıltıcı olabilir?

---

## 3. Veri Seti ve Kapsam

### 3.1 Genel Bilgiler

| Özellik | Değer | Doğrulama |
|---------|-------|-----------|
| **Veri seti adı** | UCI Student Performance Dataset | Doğrulandı |
| **Kaynak** | UCI Machine Learning Repository | Doğrulandı |
| **Referans** | Cortez, P. & Silva, A. (2008) | Doğrulandı |
| **Ülke/Bağlam** | Portekiz, ortaöğretim (lise düzeyi), 2 okul (GP, MS) | Doğrulandı |
| **Matematik alt veri seti** | 395 öğrenci × 33 sütun | Doğrulandı |
| **Portekizce alt veri seti** | 649 öğrenci × 33 sütun | Doğrulandı |
| **Değişken sayısı** | 33 (30 prediktör + G1 + G2 + G3) | Doğrulandı |
| **Eksik veri** | 0 (tüm hücreler dolu) | Doğrulandı |
| **Mükerrer satır** | 0 | Doğrulandı |
| **Ortak öğrenci** | Resmi belge: 382; proje kodu (drop_duplicates ile): 366 | Kısmen doğrulandı |
| **Modelleme alt kümesi** | Yalnızca Matematik (G3 > 0 filtresi sonrası: 357 öğrenci) | Doğrulandı |

### 3.2 Değişken Grupları

| Grup | Değişkenler | Açıklama |
|------|------------|----------|
| **Demografik** | school, sex, age, address | Okul, cinsiyet, yaş, adres türü |
| **Ailesel** | famsize, Pstatus, Medu, Fedu, Mjob, Fjob, guardian, famsup, famrel | Aile büyüklüğü, ebeveyn durumu/eğitimi/mesleği |
| **Sosyoekonomik** | traveltime, internet, paid, nursery | Ulaşım, erişim, ücretli ders |
| **Davranışsal** | studytime, failures, schoolsup, activities, higher, romantic, freetime, goout, Dalc, Walc, health, absences | Çalışma alışkanlıkları, devamsızlık, sosyal aktiviteler |
| **Akademik (ara notlar)** | G1, G2 | 1. ve 2. dönem notları — **sızıntı riski** |
| **Hedef** | G3 | Dönem sonu notu (0–20) |

### 3.3 Kullanılmayan Alt Veri Seti

Portekizce veri seti (649 öğrenci) proje dosyalarında yüklenmekte ve betimsel istatistikleri raporlanmakta, ancak modelleme aşamasında kullanılmamaktadır. Tüm model eğitim ve değerlendirmeleri yalnızca Matematik veri seti üzerinde gerçekleştirilmiştir.

---

## 4. Değişken Yapısı ve Hedef Tanımı

### 4.1 Hedef Değişken: G3

G3, 0–20 arası bir sürekli değişkendir (Portekiz eğitim sistemi not ölçeği). Projede iki farklı görev tanımlanmıştır:

- **Regresyon:** G3'ün sayısal değerinin doğrudan tahmin edilmesi (MAE, RMSE, R² metrikleri).
- **İkili sınıflandırma:** G3 ≥ 10 → Geçti (1), G3 < 10 → Kaldı (0).

Portekiz eğitim sisteminde 10/20 geçme barajı standarttır; bu eşik pedagojik olarak anlamlıdır.

### 4.2 G3 = 0 Filtrelemesi

Matematik veri setinde 38 öğrenci (%9.6) G3 = 0 değerine sahiptir. Bu öğrenciler büyük olasılıkla okulu terk etmiş veya dönem sonu sınavına girmemiş bireylerdir. Modelleme aşamasında bu öğrenciler `df[df['G3'] > 0]` filtresiyle analiz dışı bırakılarak akademik performans sinyalinin daha temiz modellenmesi hedeflenmiştir.

**Filtreleme sonrası sınıf dağılımı:**
- Geçti (G3 ≥ 10): 265 öğrenci (%74.2)
- Kaldı (G3 < 10): 92 öğrenci (%25.8)
- Toplam: 357 öğrenci

### 4.3 G1 ve G2: Ara Dönem Notları ve Sızıntı Riski

| Korelasyon Çifti | r (G3 > 0 alt kümesi) |
|:---:|:---:|
| G1 – G3 | 0.892 |
| G2 – G3 | 0.966 |
| G1 – G2 | 0.902 |

Bu değerler, G1 ve G2'nin G3'ün neredeyse doğrudan bir proxy'si olduğunu göstermektedir. Bir modele bu değişkenlerin dahil edilmesi, "gelecekteki bilgi" kullanılarak tahmin yapılması anlamına gelir ve klasik veri sızıntısı durumunu oluşturur.

---

## 5. Ön İşleme ve Deneysel Kurulum

### 5.1 Uygulanan Ön İşleme Adımları

| Adım | Uygulanan Yöntem | Doğrulama |
|------|-----------------|-----------|
| Veri yükleme | `pd.read_csv(..., sep=';')` | Doğrulandı (Cell 4) |
| G3 = 0 filtresi | `df[df['G3'] > 0]` | Doğrulandı (Cell 47) |
| Kategorik kodlama | **LabelEncoder** (her kategorik sütuna ayrı ayrı) | Doğrulandı (Cell 47) |
| Ölçeklendirme | **StandardScaler** (tüm özniteliklere) | Doğrulandı (Cell 49, 52, 53) |
| Hedef dönüşümü (sınıflandırma) | `(y >= 10).astype(int)` | Doğrulandı (Cell 52) |

### 5.2 Eğitim-Test Bölmesi

| Parametre | Değer | Doğrulama |
|-----------|-------|-----------|
| Oran | %80 eğitim / %20 test | Doğrulandı (`test_size=0.2`) |
| random_state | 42 | Doğrulandı |
| Stratification (regresyon) | Uygulanmamış | Doğrulandı (Cell 49: `stratify` parametresi yok) |
| Stratification (sınıflandırma) | Uygulanmış (`stratify=y`) | Doğrulandı (Cell 52) |
| Eğitim seti büyüklüğü | 285 öğrenci | Doğrulandı |
| Test seti büyüklüğü | 72 öğrenci | Doğrulandı |

### 5.3 Çapraz Doğrulama

Notebook'ta yalnızca **5-katlı çapraz doğrulama** uygulanmıştır ve bu yalnızca **regresyon görevi** (R² metriği) için gerçekleştirilmiştir. Sınıflandırma görevi için çapraz doğrulama notebook'ta mevcut değildir.

| Parametre | Değer |
|-----------|-------|
| Yöntem | 5-Fold CV (`cv=5`) |
| Görev | Regresyon |
| Metrik | R² |
| Senaryo | G1/G2 hariç |
| Stratified | Hayır (regresyon olduğu için) |

> **Önceki raporla tutarsızlık:** Önceki rapor "10-katlı stratified sınıflandırma CV" iddia etmekteydi. Bu iddia notebook dosyalarında doğrulanamamıştır. Notebook'ta yalnızca 5-katlı regresyon CV'si mevcuttur.

### 5.4 Modeller ve Hiperparametreler

#### Regresyon Modelleri

| Model | Hiperparametreler |
|-------|-------------------|
| Linear Regression | Varsayılan (sklearn) |
| Ridge Regression | `alpha=1.0` |
| Decision Tree Regressor | `max_depth=5, random_state=42` |
| Random Forest Regressor | `n_estimators=100, random_state=42` |

#### Sınıflandırma Modelleri

| Model | Hiperparametreler |
|-------|-------------------|
| Logistic Regression | `max_iter=500, random_state=42` |
| Decision Tree Classifier | `max_depth=5, random_state=42` |
| Random Forest Classifier | `n_estimators=100, random_state=42` |

### 5.5 Öznitelik Matrisi Boyutları

| Senaryo | Öznitelik Sayısı | Açıklama |
|---------|:---:|---|
| G1/G2 dahil | 32 | 30 prediktör + G1 + G2 (LabelEncoder ile) |
| G1/G2 hariç | 30 | 30 prediktör (G1, G2 çıkarılmış) |

> **Not:** Notebook Cell 71'de alternatif bir "standart pipeline" (One-Hot Encoding, binary mapping, absences clipping) tanımlanmıştır ve bu pipeline 43 öznitelik üretmektedir. Ancak model eğitimlerinde bu pipeline kullanılmamış, Cell 47'deki LabelEncoder yaklaşımı kullanılmıştır.

---

## 6. Veri Sızıntısı Deney Tasarımı

Bu proje için en kritik metodolojik karar, G1 ve G2 değişkenlerinin modele dahil edilip edilmeyeceğidir.

### 6.1 Senaryo A: G1/G2 Dahil (Sızıntılı)

**Dahil edilen öznitelikler:** school, sex, age, address, famsize, Pstatus, Medu, Fedu, Mjob, Fjob, reason, guardian, traveltime, studytime, failures, schoolsup, famsup, paid, activities, nursery, higher, internet, romantic, famrel, freetime, goout, Dalc, Walc, health, absences, **G1, G2** (toplam 32).

**Neden sızıntı:** G1 (1. dönem notu) ve G2 (2. dönem notu), kronolojik olarak G3'ten önce gelmekle birlikte, hedef değişkenle r = 0.89–0.97 arasında korelasyon göstermektedir. Bir erken uyarı sistemi dönem **başında** çalışmalıdır — o anda G1 ve G2 henüz mevcut değildir.

**Bu senaryo neyi gösterir:** Veri sızıntısının model performansını nasıl yapay biçimde şişirdiğini kanıtlar; pedagojik açıdan "yanlış güvenlik" örneği sunar.

### 6.2 Senaryo B: G1/G2 Hariç (Gerçekçi — Erken Uyarı)

**Dahil edilen öznitelikler:** school, sex, age, address, famsize, Pstatus, Medu, Fedu, Mjob, Fjob, reason, guardian, traveltime, studytime, failures, schoolsup, famsup, paid, activities, nursery, higher, internet, romantic, famrel, freetime, goout, Dalc, Walc, health, absences (toplam 30).

**Neden gerçekçi:** Bu değişkenler dönem başında kayıt sırasında veya kısa bir anket ile toplanabilir niteliktedir. Dolayısıyla gerçek bir erken uyarı senaryosuna karşılık gelir.

**Bu senaryonun önemi:** Rapordaki tüm operasyonel sonuçlar ve makalede kullanılacak asıl bulgular bu senaryoya dayanmaktadır.

---

## 7. Keşifsel Veri Analizi Bulguları

Aşağıdaki bulgular notebook'ta (Cell 26–43) gerçekleştirilen EDA çalışmalarından doğrulanmıştır.

### 7.1 G3 Dağılımı [Doğrulandı]

- **Matematik:** G3 dağılımı bimodal yapıdadır; G3 = 0'da yığılma (muhtemel terk/devamsızlık) ve 10–14 aralığında bir tepe.
- **Portekizce:** Dağılım daha normal ve merkeze yakın; G3 = 0 yığılması çok daha az (15 öğrenci vs 38).

### 7.2 Not Progresyonu (G1 → G2 → G3) [Doğrulandı]

G1, G2 ve G3 arasında güçlü otokorelasyon mevcuttur (r > 0.89, G3 > 0 alt kümesinde). Bu bulgu hem scatter plot (Cell 40) hem de korelasyon matrisi (Cell 36–37) ile desteklenmektedir.

### 7.3 G3 ile En Güçlü Korelasyonlar (G1/G2 Hariç) [Doğrulandı]

Aşağıdaki korelasyonlar Matematik veri setinden (G3 > 0, LabelEncoder sonrası) hesaplanmıştır:

| Değişken | G3 ile Korelasyon (Pearson) | Yön |
|----------|:---:|:---:|
| failures | −0.294 | Güçlü negatif |
| schoolsup | −0.238 | Orta negatif |
| absences | −0.213 | Orta negatif |
| Medu | +0.190 | Orta pozitif |
| Walc | −0.190 | Orta negatif |
| goout | −0.177 | Hafif negatif |
| Fedu | +0.159 | Hafif pozitif |
| Dalc | −0.141 | Hafif negatif |
| age | −0.140 | Hafif negatif |
| studytime | +0.127 | Hafif pozitif |

### 7.4 Kategorik Değişken Gözlemleri [Doğrulandı]

- `higher` (yükseköğretim isteği): "Evet" yanıtı verenlerde ortalama G3 belirgin biçimde yüksek.
- `failures`: Bir önceki dönemdeki başarısızlık sayısı arttıkça ortalama G3 ciddi biçimde düşmektedir.
- `internet`: İnternet erişimi olan öğrenciler daha yüksek ortalama göstermektedir.

### 7.5 Ordinal Değişken Gözlemleri [Doğrulandı]

- `studytime`: Pozitif eğilim (daha fazla çalışma → daha yüksek not).
- `Medu/Fedu`: Ebeveyn eğitim düzeyi arttıkça G3 ortalaması yükselmektedir.
- `goout, Dalc, Walc`: Sosyal aktivite ve alkol tüketimi ile hafif negatif eğilim.

### 7.6 Etik Perspektif: Grup Ortalamaları [Doğrulandı]

Cell 65 çıktılarından doğrulanmıştır:
- **Cinsiyet:** Kız öğrenciler ort. G3 = 9.97, erkek öğrenciler ort. G3 = 10.91.
- **Adres:** Kırsal ort. G3 = 9.51, kentsel ort. G3 = 10.67.
- **Anne eğitimi (Medu):** Medu=0 → 13.0, Medu=1 → 8.68, Medu=4 → 11.76 (sosyoekonomik gradyan).

> **Önemli not:** Tüm gözlemler korelasyonel düzeydedir. Nedensel yorum yapılamaz; karıştırıcı değişkenler kontrol edilmemiştir.

---

## 8. Regresyon Modelleri ve Bulguları

### 8.1 Senaryo A: G1/G2 Dahil — 32 Öznitelik [Doğrulandı]

| Model | MAE | RMSE | R² |
|-------|:---:|:----:|:--:|
| Linear Regression | 0.665 | 0.888 | 0.918 |
| Ridge Regression (α=1.0) | 0.667 | 0.890 | 0.918 |
| Decision Tree (d=5) | 0.637 | 0.890 | 0.918 |
| **Random Forest (n=100)** | **0.596** | **0.816** | **0.931** |

### 8.2 Senaryo B: G1/G2 Hariç — 30 Öznitelik [Doğrulandı]

| Model | MAE | RMSE | R² |
|-------|:---:|:----:|:--:|
| Linear Regression | 2.291 | 2.775 | 0.201 |
| Ridge Regression (α=1.0) | 2.290 | 2.773 | 0.202 |
| Decision Tree (d=5) | 2.503 | 3.006 | 0.062 |
| **Random Forest (n=100)** | **2.251** | **2.760** | **0.209** |

### 8.3 Yorum

G1/G2 çıkarıldığında R² değeri 0.931 → 0.209'a düşmektedir. Bu, modelin açıklama gücünün yaklaşık %78'inin yalnızca G1 ve G2'den geldiğini göstermektedir.

Senaryo B'de en iyi model olan Random Forest bile G3 varyansının yalnızca %20.9'unu açıklayabilmektedir. Bu, sosyoekonomik ve davranışsal değişkenlerin tek başına sürekli not tahmini için yeterli olmadığını, ancak sıfır olmayan bir sinyal taşıdığını göstermektedir.

Decision Tree regresyon modelinin Senaryo B'de özellikle kötü performans göstermesi (R² = 0.062), bu modelin düşük sinyalli verilerle aşırı basitleştirme yapma eğilimini yansıtmaktadır.

---

## 9. Sınıflandırma Modelleri ve Bulguları

### 9.1 Senaryo A: G1/G2 Dahil [Doğrulandı]

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|:--------:|:---------:|:------:|:--:|:-------:|
| Logistic Regression | 0.875 | 0.958 | 0.868 | 0.911 | 0.947 |
| Decision Tree | 0.875 | 0.978 | 0.849 | 0.909 | 0.897 |
| Random Forest | 0.861 | 0.939 | 0.868 | 0.902 | 0.967 |

> **Not:** Precision, Recall, F1 değerleri **"Geçti" (pozitif) sınıfı** için raporlanmaktadır. Bu, notebook'un Cell 53 classification report yapısı ile tutarlıdır.

### 9.2 Senaryo B: G1/G2 Hariç — Erken Uyarı Senaryosu [Doğrulandı]

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|:--------:|:---------:|:------:|:--:|:-------:|
| Logistic Regression | 0.681 | 0.750 | 0.849 | 0.796 | 0.627 |
| Decision Tree | 0.722 | 0.780 | 0.868 | 0.821 | 0.654 |
| **Random Forest** | **0.764** | **0.781** | **0.943** | **0.855** | **0.716** |

### 9.3 Random Forest Detaylı Sınıflandırma Raporu (Senaryo B) [Doğrulandı]

Cell 53'ten doğrulanan confusion matrix ve classification report:

|  | Tahmin: Kaldı | Tahmin: Geçti |
|--|:---:|:---:|
| **Gerçek: Kaldı** | 5 | 14 |
| **Gerçek: Geçti** | 3 | 50 |

| Sınıf | Precision | Recall | F1-Score | Destek |
|-------|:---------:|:------:|:--------:|:------:|
| Kaldı (0) | 0.62 | 0.26 | 0.37 | 19 |
| Geçti (1) | 0.78 | 0.94 | 0.85 | 53 |
| **Ağırlıklı ort.** | 0.74 | 0.76 | 0.73 | 72 |

### 9.4 Yorum ve Değerlendirme

**Random Forest, Senaryo B'de en iyi performansı göstermektedir.** Ancak dikkat edilmesi gereken noktalar:

1. **Yüksek Recall (Geçti): 0.943** — Geçen öğrencilerin %94'ü doğru tespit edilmektedir.
2. **Düşük Recall (Kaldı): 0.26** — Başarısız öğrencilerin yalnızca %26'sı doğru tespit edilmektedir. Bu, erken uyarı sistemi açısından kritik bir zayıflıktır.
3. **AUC = 0.716** — Modelin genel ayrım gücü "kabul edilebilir" düzeydedir ancak "iyi" seviyenin altındadır (tipik olarak AUC > 0.80 "iyi" kabul edilir).

**Erken uyarı bağlamı değerlendirmesi:** Bir erken uyarı sistemi riskli öğrencileri (Kaldı sınıfını) yüksek recall ile tespit etmelidir. Mevcut modelde Kaldı sınıfı recall'u 0.26 ile oldukça düşüktür. Bu, riskli öğrencilerin %74'ünün kaçırıldığı anlamına gelir. Yüksek görünen "Recall: 0.943" değeri Geçti sınıfı içindir ve erken uyarı hedefiyle doğrudan ilişkili değildir.

> **Kritik düzeltme:** Önceki raporda "Random Forest %94.3 recall ile riskli öğrencilerin büyük çoğunluğunu tespit ediyor" ifadesi yanıltıcıydı. Bu recall değeri **Geçti sınıfı** içindir. Kaldı sınıfı recall'u 0.26'dır.

---

## 10. Çapraz Doğrulama Sonuçları

### 10.1 Notebook'ta Mevcut Olan CV [Doğrulandı]

Notebook'ta (Cell 55) yalnızca **regresyon** görevine yönelik 5-katlı CV uygulanmıştır:

| Model | Görev | CV | Metrik | Ortalama | Std | Min | Max |
|-------|-------|:--:|--------|:--------:|:---:|:---:|:---:|
| Linear Regression | Regresyon | 5-Fold | R² | 0.096 | 0.129 | −0.102 | 0.278 |
| Decision Tree (d=5) | Regresyon | 5-Fold | R² | −0.215 | 0.151 | −0.386 | 0.042 |
| Random Forest (n=100) | Regresyon | 5-Fold | R² | 0.099 | 0.102 | −0.045 | 0.215 |

### 10.2 Ek Doğrulama: Sınıflandırma CV (Denetim sırasında çalıştırıldı)

Önceki raporun "10-katlı sınıflandırma CV" iddiasını doğrulamak üzere, denetim sürecinde 10-katlı stratified CV ayrıca çalıştırılmıştır:

| Model | Görev | CV | Metrik | Ortalama | Std |
|-------|-------|:--:|--------|:--------:|:---:|
| Logistic Regression | Sınıflandırma | 10-Fold Stratified | Accuracy | 0.773 | 0.045 |
| Decision Tree (d=5) | Sınıflandırma | 10-Fold Stratified | Accuracy | 0.723 | 0.052 |
| Random Forest (n=100) | Sınıflandırma | 10-Fold Stratified | Accuracy | 0.740 | 0.051 |

> **Tutarsızlık notu:** Önceki rapordaki "0.742 ± 0.051, 0.714 ± 0.066, 0.731 ± 0.038" değerleri, notebook'ta mevcut olan herhangi bir çıktı ile eşleşmemektedir. Bu değerler muhtemelen farklı bir random_state veya farklı bir çalıştırma sırasından türetilmiştir. Notebook'ta sınıflandırma CV'si bulunmadığından, **bu raporun denetim sırasında çalıştırdığı yukarıdaki değerler** doğrulanmış değerlerdir.

### 10.3 CV Yorumu

- Regresyon CV (5-Fold, R²): Senaryo B'de modeller tutarsız ve düşük performans göstermektedir. Linear Regression ve Random Forest ortalama R² ≈ 0.10, Decision Tree negatif R² değerleri üretmektedir. Bu, tek bir train/test split'ten elde edilen R² = 0.20 değerinin bile istikrarsız olduğuna işaret eder.
- Sınıflandırma CV (10-Fold, Accuracy): Modeller %72–77 aralığında tutarlı accuracy göstermektedir. Standart sapmalar (0.045–0.052) makul düzeydedir.

---

## 11. Öznitelik Önemi ve Yorumlanabilirlik

### 11.1 Random Forest Öznitelik Önemi (Sınıflandırma, G1/G2 Hariç) [Doğrulandı]

Aşağıdaki değerler Random Forest sınıflandırıcının (n_estimators=100, random_state=42) Gini impurity bazlı öznitelik önemi çıktısıdır. Cell 53'te görselleştirilmiş ve denetim sırasında yeniden çalıştırılarak doğrulanmıştır:

| Sıra | Değişken | Önem Skoru | Kategori |
|:----:|----------|:----------:|----------|
| 1 | absences | 0.110 | Davranışsal |
| 2 | failures | 0.071 | Akademik geçmiş |
| 3 | goout | 0.061 | Davranışsal |
| 4 | age | 0.053 | Demografik |
| 5 | Mjob | 0.049 | Ailesel |
| 6 | health | 0.047 | Davranışsal |
| 7 | Medu | 0.044 | Sosyoekonomik |
| 8 | famrel | 0.044 | Ailesel |
| 9 | freetime | 0.039 | Davranışsal |
| 10 | Walc | 0.039 | Davranışsal |
| 11 | Fedu | 0.038 | Sosyoekonomik |
| 12 | Fjob | 0.035 | Ailesel |
| 13 | studytime | 0.035 | Davranışsal |
| 14 | schoolsup | 0.035 | Eğitimsel destek |
| 15 | reason | 0.033 | Demografik |

> **Önceki raporla tutarsızlık:** Önceki rapor failures=0.061, goout=0.059, Walc=0.046 değerlerini vermekteydi. Yeniden çalıştırma sonucunda failures=0.071, goout=0.061, Walc=0.039 bulunmuştur. Bu fark muhtemelen önceki raporda farklı bir run veya yuvarlama hatasından kaynaklanmaktadır. Bu rapordaki değerler, aynı random_state=42 ve n_estimators=100 ile tekrarlanabilir biçimde doğrulanmıştır.

### 11.2 Yorumlama

- **absences** (devamsızlık) açık farkla en önemli özniteliktir. Lineer korelasyonda −0.213 ile orta düzeyde çıkmasına rağmen RF'de birinci olması, absences-G3 ilişkisinin doğrusal olmadığını ve etkileşim etkileri içerdiğini düşündürmektedir.
- **failures** (önceki başarısızlık sayısı) ikinci sıradadır. Hem korelasyon (−0.294) hem RF önem sıralamasında güçlü çıkmaktadır.
- **Davranışsal değişkenler** (goout, health, freetime, Walc) toplu olarak önemli katkı sağlamaktadır.
- **Sosyoekonomik/ailesel değişkenler** (Mjob, Medu, Fedu, famrel) orta düzeyde katkı sunmaktadır.

> **Nedensellik uyarısı:** Öznitelik önemi nedensel ilişki göstermez. "absences önemlidir" ifadesi "devamsızlık başarısızlığa neden olur" anlamına gelmez. Ters nedensellik (başarısız olacak öğrenciler daha fazla devamsızlık yapıyor) veya ortak nedenler (motivasyon düşüklüğü hem devamsızlığı hem başarısızlığı artırıyor) mümkündür.

---

## 12. Uygulanmayan veya Gelecek Çalışmaya Bırakılan Yöntemler

Aşağıdaki yöntemler proje dosyalarında **uygulanmamıştır**. Notebook'ta yalnızca metin düzeyinde (öneri veya potansiyel risk olarak) geçmektedir.

| Yöntem | Durum | Dosyalardaki Kanıt |
|--------|-------|-------------------|
| XGBoost / LightGBM | Gelecek çalışma / öneri | Cell 61: "Advanced ensemble methods risk overfitting" metni |
| K-Means Kümeleme | Gelecek çalışma / öneri | Hiçbir yerde import veya çağrı yok |
| SHAP Değerleri | Gelecek çalışma / öneri | `shap` kütüphanesi import edilmemiş |
| GridSearchCV / RandomizedSearchCV | Gelecek çalışma / öneri | Hiçbir yerde import veya çağrı yok |
| Nicel Fairness Metrikleri | Gelecek çalışma / öneri | Demographic parity, equalized odds gibi metrikler hesaplanmamış |
| One-Hot Encoding karşılaştırması | Gelecek çalışma / öneri | Cell 71'de pipeline tanımlanmış ancak model eğitiminde kullanılmamış |
| Portekizce veri seti üzerinde doğrulama | Gelecek çalışma / öneri | Portekizce veri seti yüklenmiş ancak modelleme yapılmamış |

Bu yöntemler, makalede tamamlanmış çalışma olarak **sunulmamalıdır**. Yalnızca "gelecek çalışma önerileri" bölümünde yer alabilir.

---

## 13. Etik, Algoritmik Önyargı ve Fairness Değerlendirmesi

### 13.1 Projede Gerçekleştirilen Etik Analiz [Doğrulandı]

Notebook'ta (Cell 64–66) betimsel düzeyde bir etik değerlendirme yapılmıştır:

- **Cinsiyet farkı:** Kız öğrenciler ort. G3 = 9.97, erkek öğrenciler ort. G3 = 10.91.
- **Adres türü:** Kırsal ort. G3 = 9.51, kentsel ort. G3 = 10.67.
- **Ebeveyn eğitimi:** Medu arttıkça G3 ortalaması artış göstermektedir (sosyoekonomik gradyan).

Bu gözlemler, modelin mevcut toplumsal eşitsizlikleri kodlama riski taşıdığını ortaya koymaktadır.

### 13.2 Uygulanmamış Fairness Analizi [Dosyalarda doğrulanamadı]

Aşağıdaki nicel fairness metrikleri proje dosyalarında **hesaplanmamıştır:**

- Demografik Parite (tahmin oranlarının gruplar arası eşitliği)
- Eşit Fırsat (Equal Opportunity — recall eşitliği)
- Eşitlenmiş Fırsatlar (Equalized Odds — TPR ve FPR eşitliği)

### 13.3 Etik Çerçeve (Notebook'tan) [Doğrulandı]

Notebook'un etik tartışması (Cell 66, 78) şu ilkeyi vurgular: Erken uyarı sistemi **destekleyici** olmalı, **cezalandırıcı** olmamalıdır. Model çıktısı bir etiket değil, dikkat sinyali olarak kullanılmalıdır.

---

## 14. Sınırlılıklar

1. **Küçük örneklem:** 357 öğrenci (G3=0 filtresi sonrası). Özellikle Kaldı sınıfı (n=92) küçük olduğundan, model bu sınıfı öğrenmekte zorlanmaktadır.

2. **Test setinde sınıf dengesizliği:** Test setinde yalnızca 19 Kaldı / 53 Geçti öğrenci bulunmaktadır. Bu küçük test seti, özellikle Kaldı sınıfı metriklerini yüksek varyansa maruz bırakmaktadır.

3. **Coğrafi ve kültürel spesifiklik:** Veriler ~2005–2006 yıllarında Portekiz'deki iki okuldan toplanmıştır. Farklı eğitim sistemlerine doğrudan genellenemez.

4. **Veri yaşı:** Veri seti yaklaşık 20 yıl öncesine aittir; öğrenci davranış kalıpları ve teknoloji kullanımı önemli ölçüde değişmiş olabilir.

5. **LabelEncoder kullanımı:** Nominal değişkenlere (Mjob, Fjob, reason, guardian) ordinal kodlama uygulanması, ağaç tabanlı olmayan modellerde yanıltıcı ilişkiler yaratabilir. Bu, özellikle Lojistik Regresyon sonuçlarını etkileyebilir.

6. **Hiperparametre optimizasyonu yapılmamıştır:** Tüm modeller varsayılan veya minimal parametrelerle çalıştırılmıştır.

7. **Çapraz doğrulama eksikliği (sınıflandırma):** Notebook'ta sınıflandırma CV'si bulunmamaktadır; sunulan sonuçlar tek bir train/test split'e dayanmaktadır.

8. **Nedensellik iddiası yapılamaz:** Gözlemsel veri üzerinden yalnızca korelasyonel/prediktif ilişkiler raporlanabilir.

9. **Dış doğrulama yoktur:** Model performansı bağımsız bir veri seti ile test edilmemiştir.

10. **Erken uyarı için düşük Kaldı recall'u:** En iyi model bile riskli öğrencilerin yalnızca %26'sını tespit edebilmektedir.

---

## 15. Sonuç

Bu proje, ortaöğretim öğrencilerinin akademik başarısının makine öğrenmesi ile tahmin edilebilirliğini iki temel senaryo üzerinden incelemiştir.

**Doğrulanmış temel bulgular:**

1. **Veri sızıntısı etkisi dramatiktir:** G1/G2 dahil edildiğinde R² = 0.931, AUC = 0.967; çıkarıldığında R² = 0.209, AUC = 0.716. Model performansının büyük kısmı gerçek öğrenme değil, bilgi sızıntısından kaynaklanmaktadır.

2. **Sosyoekonomik ve davranışsal değişkenler sınırlı tahmin gücü sunar:** G1/G2 olmadan R² ≈ 0.20, Accuracy ≈ 0.76 düzeyi, "anlamlı ancak yetersiz" bir sinyal anlamına gelir.

3. **Devamsızlık ve önceki başarısızlık en güçlü prediktörlerdir:** RF öznitelik öneminde absences (0.110) ve failures (0.071) açık farkla öne çıkmaktadır.

4. **Mevcut model erken uyarı için yetersizdir:** Kaldı sınıfı recall'u (0.26) ile riskli öğrencilerin büyük çoğunluğu kaçırılmaktadır. Bu, modelin operasyonel bir erken uyarı sistemi olarak doğrudan kullanılamayacağını gösterir.

5. **Veri sızıntısı farkındalığı pedagojik açıdan en değerli bulgudur:** G1/G2 dahil/hariç karşılaştırması, makine öğrenmesinde yöntemsel titizliğin ne denli kritik olduğunu somut biçimde ortaya koymaktadır.

**Sonuç olarak:** Bu veri seti ve mevcut metodoloji ile "mükemmel tahmin" mümkün değildir ve böyle bir iddia yapılmamalıdır. Proje, veri sızıntısının tehlikesini somut biçimde göstermesi ve davranışsal/sosyoekonomik değişkenlerin sınırlı ama anlamlı tahmin gücünü ortaya koyması bakımından değerlidir. Operasyonel bir erken uyarı sistemi için daha fazla öznitelik mühendisliği, daha büyük örneklem ve hiperparametre optimizasyonu gerekmektedir.

---

## 16. Makale İçin Kullanılacak Kesin Bulgular

Aşağıdaki bulgular proje dosyalarından doğrulanmıştır ve makalede güvenle kullanılabilir:

- "Matematik veri seti 395 öğrenci ve 33 değişken içermektedir; eksik veri bulunmamaktadır." [Doğrulandı]
- "G3 = 0 olan 38 öğrenci (%9.6) filtrelenmiş, modelleme 357 öğrenci üzerinde yapılmıştır." [Doğrulandı]
- "G1 ve G2 değişkenleri, G3 ile sırasıyla r = 0.892 ve r = 0.966 korelasyon göstermektedir (G3 > 0 alt kümesinde)." [Doğrulandı]
- "G1/G2 dahil edildiğinde Random Forest regresyon modeli R² = 0.931 değerine ulaşmıştır." [Doğrulandı]
- "G1/G2 çıkarıldığında en iyi regresyon modeli (Random Forest) R² = 0.209 değerine düşmüştür." [Doğrulandı]
- "G1/G2 hariç Random Forest sınıflandırıcı Accuracy = 0.764, ROC-AUC = 0.716 elde etmiştir." [Doğrulandı]
- "Sınıflandırma modellerinde G1/G2 dahil AUC = 0.967, hariç AUC = 0.716 bulunmuştur." [Doğrulandı]
- "Random Forest öznitelik öneminde absences (0.110) ve failures (0.071) en yüksek değerleri almıştır." [Doğrulandı]
- "StandardScaler ve LabelEncoder ile ön işleme yapılmış, %80/%20 stratified split uygulanmıştır (sınıflandırma)." [Doğrulandı]
- "Kaldı sınıfı recall değeri 0.26 ile erken uyarı hedefi için yetersizdir." [Doğrulandı]

---

## 17. Makalede Dikkat Edilmesi Gereken İfadeler

### 17.1 Güvenle İddia Edilebilecekler

- "Sosyoekonomik ve davranışsal değişkenler, akademik başarı ile **istatistiksel olarak anlamlı bir ilişki** göstermektedir."
- "G1/G2 kullanımı **veri sızıntısı** oluşturur ve yapay performans artışına yol açar."
- "Devamsızlık ve önceki başarısızlık, ağaç tabanlı modellerde **en ayırt edici** özniteliklerdir."
- "LabelEncoder ile kodlama ve StandardScaler ile ölçeklendirme uygulanmıştır."

### 17.2 Dikkatle İfade Edilmesi Gerekenler

- ❌ "Devamsızlık başarısızlığa **neden olmaktadır**."
  ✅ "Devamsızlık ve akademik başarısızlık arasında **güçlü bir prediktif ilişki** gözlenmiştir."

- ❌ "Model %76 doğrulukla başarısız öğrencileri tespit etmektedir."
  ✅ "Model %76 genel doğruluk göstermekte, ancak başarısız öğrencileri tespit recall'u (0.26) düşük kalmaktadır."

- ❌ "Random Forest %94 recall ile üstün performans göstermiştir."
  ✅ "Random Forest, Geçti sınıfı için 0.943 recall değerine ulaşmıştır; ancak Kaldı sınıfı recall'u 0.26'dır."

- ❌ "Model erken uyarı sistemi olarak kullanılabilir."
  ✅ "Model, erken uyarı potansiyeli taşımakla birlikte mevcut haliyle operasyonel kullanım için **yetersizdir**."

### 17.3 Veri Sızıntısı Nasıl İfade Edilmeli

"G1 ve G2 değişkenleri hedef değişken G3 ile r > 0.89 korelasyon göstermektedir. Bu değişkenlerin modele dahil edilmesi, gerçek bir erken uyarı senaryosunda mevcut olmayan bilginin kullanılması anlamına gelir. Bu durum, literatürde **temporal data leakage** olarak adlandırılmaktadır (Kaufman vd., 2012). Çalışmamızda bu riski somutlaştırmak amacıyla her iki senaryo ayrı ayrı raporlanmıştır."

### 17.4 Öznitelik Önemi Nasıl İfade Edilmeli

"Random Forest modelinin Gini impurity bazlı öznitelik önemi sıralamasında devamsızlık (absences, önem=0.110) ve önceki başarısızlık sayısı (failures, önem=0.071) en yüksek değerleri almıştır. Bu sıralama, söz konusu değişkenlerin **modelin karar sürecindeki ağırlığını** yansıtmakta olup, nedensel bir ilişki olarak yorumlanmamalıdır."

### 17.5 Etik Nasıl İfade Edilmeli

"Model, cinsiyet, adres türü ve ebeveyn eğitim düzeyi gibi demografik değişkenleri kullanmaktadır. Bu değişkenler mevcut toplumsal eşitsizlikleri yansıtabilir; dolayısıyla model çıktılarının 'etiket' olarak değil 'dikkat sinyali' olarak kullanılması ve insan gözetiminin süreçte korunması gerekmektedir."

---

## 18. Makaleye Geçmeden Önce Eksik Kalanlar

| # | Görev | Neden Gerekli | Öncelik | Durum |
|:-:|-------|---------------|:-------:|:-----:|
| 1 | Sınıflandırma için sistematik CV çalıştırmak | Mevcut sonuçlar tek split'e dayalı; genelleme güvenilirliği için CV gerekli | Yüksek | Kısmen yapıldı (denetim sırasında) |
| 2 | Kaldı sınıfı recall'unu iyileştirme (class_weight, threshold tuning) | Mevcut %26 recall erken uyarı için yetersiz | Yüksek | Yapılmadı |
| 3 | XGBoost/Gradient Boosting eklemek | Literatürle karşılaştırma ve potansiyel performans artışı | Orta | Yapılmadı |
| 4 | Hiperparametre optimizasyonu (GridSearchCV) | Varsayılan parametreler suboptimal olabilir | Orta | Yapılmadı |
| 5 | One-Hot Encoding ile sonuçları karşılaştırmak | LabelEncoder nominal değişkenler için sorunlu | Orta | Yapılmadı |
| 6 | Confusion matrix ve öznitelik önemi şekillerini yüksek kalitede kaydetmek | Makale görselleri için gerekli | Orta | Kısmen yapıldı (notebook'ta mevcut) |
| 7 | Basit fairness kontrolü (cinsiyet/adres bazında recall) | Etik bölüm için somut kanıt | Orta | Yapılmadı |
| 8 | Portekizce veri seti üzerinde doğrulama | Genellenebilirlik kanıtı | Düşük | Yapılmadı |
| 9 | SHAP değerleri ile açıklanabilirlik | Öznitelik öneminin ötesinde model yorumu | Düşük | Yapılmadı |
| 10 | K-Means ile öğrenci profilleme | Keşifsel genişleme, makale zenginleştirme | Düşük | Yapılmadı |
| 11 | Makale taslağını yazmak | Nihai çıktı | Yüksek | Yapılmadı |

---

## 19. Kaynakça

1. Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance. *Proceedings of 5th Future Business Technology Conference (FUBUTEC 2008)*, pp. 5-12. Porto, Portugal.

2. Romero, C., & Ventura, S. (2020). Educational Data Mining and Learning Analytics: An Updated Survey. *WIREs Data Mining and Knowledge Discovery*, 10(3), e1355.

3. Baker, R. S., & Inventado, P. S. (2014). Educational Data Mining and Learning Analytics. In *Learning Analytics* (pp. 61-75). Springer, New York.

4. Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in Data Mining: Formulation, Detection, and Avoidance. *ACM Transactions on Knowledge Discovery from Data*, 6(4), 1-21.

5. Mehrabi, N., Morstatter, F., Saxena, N., Lerman, K., & Galstyan, A. (2021). A Survey on Bias and Fairness in Machine Learning. *ACM Computing Surveys*, 54(6), 1-35.

---

*Bu rapor, proje dosyalarının sistematik denetimi ve kodun yeniden çalıştırılması sonucunda üretilmiştir. Tüm metrik değerler random_state=42 ile tekrarlanabilir biçimde doğrulanmıştır. Denetim tarihi: 18 Mayıs 2026.*
