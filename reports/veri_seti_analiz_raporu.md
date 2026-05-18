# Veri Seti Analiz Raporu

## Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin Analizi

**Veri Seti:** UCI Student Performance Dataset
**Referans:** Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance.
**Rapor Tarihi:** 2026-05-18

---

## 1. Veri Setinin Genel Yapısı

| Veri Seti | Dosya | Satır | Sütun | Ayırıcı |
|---|---|---:|---:|---|
| Matematik | student-mat.csv | 395 | 33 | ; |
| Portekizce | student-por.csv | 649 | 33 | ; |

- Her iki dosya aynı 33 sütun yapısına sahiptir.
- Eksik veri yoktur.
- 382 ortak öğrenci bulunmaktadır (belgelemeye göre).

## 2. Eksik Veri ve Mükerrer Kayıt Durumu

| Veri Seti | Eksik Değer | Mükerrer Satır | Temizlik |
|---|---:|---:|---|
| Matematik | 0 | 0 | Gerekli değil |
| Portekizce | 0 | 0 | Gerekli değil |

**Not:** "Eksik veri yok" veri kalitesi garantisi değildir. Öz-bildirimli değişkenler, G3=0 belirsizliği ve bağlamsal kısıtlamalar mevcuttur.

## 3. Hedef Değişken (G3) Özeti

### Matematik
- Ortalama: 10.42, Medyan: 11.0, Std: 4.58
- Min/Max: 0/20, Q1/Q3: 8.0/14.0
- G3=0: 38 öğrenci (9.6%)
- Geçti (≥10): 265 (67.1%)
- Kaldı (<10): 130 (32.9%)

### Portekizce
- Ortalama: 11.91, Medyan: 12.0, Std: 3.23
- Min/Max: 0/19, Q1/Q3: 10.0/14.0
- G3=0: 15 öğrenci (2.3%)
- Geçti (≥10): 549 (84.6%)
- Kaldı (<10): 100 (15.4%)

## 4. G3=0 Analizi

G3=0 öğrenciler, genel öğrenci kitlesinden belirgin biçimde farklılaşmaktadır:
- Düşük G1/G2 ortalamaları (dropout/devamsızlık profili)
- Yüksek failures geçmişi
- Muhtemel sınav devamsızlığı veya okul terki

### Modelleme Önerisi
- Not tahmini (regresyon): G3=0 hariç
- Erken uyarı (sınıflandırma): İki varyant — dahil ve hariç

## 5. Sınıf Dağılımı (Geçti/Kaldı)

| Veri Seti | G3=0 | Kaldı | Geçti | Kaldı % | Oran |
|---|---|---:|---:|---:|---|
| Matematik | Dahil | 130 | 265 | 32.9 | 2.0:1 |
| Matematik | Hariç | 92 | 265 | 25.8 | 2.9:1 |
| Portekizce | Dahil | 100 | 549 | 15.4 | 5.5:1 |
| Portekizce | Hariç | 85 | 549 | 13.4 | 6.5:1 |

## 6. G1/G2 Korelasyonları ve Sızıntı Riski

| Veri Seti | Corr(G1,G3) | Corr(G2,G3) | Corr(G1,G2) |
|---|---:|---:|---:|
| Matematik (G3>0) | 0.892 | 0.966 | 0.902 |
| Portekizce (G3>0) | 0.866 | 0.934 | 0.881 |

### Zaman Senaryoları
- **T0:** G1/G2 hariç — gerçek erken uyarı
- **T1:** G1 dahil — ara dönem müdahale
- **T2:** G1+G2 dahil — geç uyarı

## 7. En Güçlü Özellik-Hedef İlişkileri (G1/G2 Hariç)

| Değişken | Pearson (Mat) | Pearson (Por) | Güç |
|---|---:|---:|---|
| failures | -0.360 | -0.355 | En güçlü |
| Medu | 0.217 | 0.176 | Zayıf-Orta |
| higher (grup farkı) | ~2.5 puan | ~2.0 puan | Orta |
| goout | -0.133 | -0.163 | Zayıf |
| Walc | -0.078 | -0.120 | Zayıf |
| absences | -0.034 | -0.049 | Çok zayıf |

## 8. Etik Hassas Değişkenler

Fairness açısından dikkat gerektiren değişkenler: sex, Medu, Fedu, internet, address, paid, school.

Öneriler:
1. Fairness metrikleri (demographic parity, equalized odds) ile denetim
2. Destekleyici (cezalandırıcı değil) amaçla kullanım
3. Grup bazlı performans farklarının raporlanması
4. Nedensellik iddiasından kaçınma

## 9. Math vs Portuguese Karşılaştırması

- Matematik: Daha küçük (395), daha yüksek kaldı oranı (%33), daha dengeli sınıf dağılımı
- Portekizce: Daha büyük (649), daha düşük kaldı oranı (%17), daha belirgin dengesizlik
- Her ikisinde G1/G2 korelasyonları çok yüksek
- 382 ortak öğrenci çakışması birleştirmede sorun oluşturabilir

## 10. Sınırlılıklar

1. Küçük örneklem (395/649)
2. Eski veri (2005-2006)
3. Tek bölge (2 Portekiz okulu)
4. Öz-bildirimli değişkenler
5. G3=0 belirsizliği
6. G1/G2 sızıntı riski
7. Sınıf dengesizliği
8. Gerçek zamanlı veri yok
9. Müdahale etiketi yok
10. Fairness-hassas değişkenler

## 11. Modelleme Stratejisi Önerisi

**Ana analiz:** Matematik, G3=0 hariç, T0 senaryosu
**Zaman karşılaştırması:** T1 senaryosu ile
**Dış doğrulama:** Portekizce alt kümesi
**Ana metrik:** At-risk recall (sensitivity)
**Dengesizlik stratejisi:** class_weight='balanced'

## 12. Sonuç

Bu veri seti, eğitim veri madenciliğinde keşifsel analiz ve yöntem karşılaştırması için uygundur.
Ancak operasyonel erken uyarı sistemi kurmak için yeterli değildir. Sonuçlar, veri setinin
sınırlılıkları (küçük N, tek bölge, eski veri, G3=0 belirsizliği, sızıntı riski) ile birlikte
yorumlanmalı ve genellenebilirlik iddiaları dikkatli tutulmalıdır.
