"""
UCI Student Performance Dataset - Complete Analysis Generator
Generates: Jupyter Notebook, CSV tables, PNG figures, Markdown report
Language: Turkish
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from pathlib import Path
import json
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# PATHS
# ============================================================
BASE_DIR = Path("/Users/melihtakyaci/FSHAkademi")
DATA_DIR = Path("/Users/melihtakyaci/Documents/student+performance/student")
OUT_TABLES = BASE_DIR / "outputs" / "dataset_summary_tables"
OUT_FIGURES = BASE_DIR / "outputs" / "dataset_figures"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
REPORTS_DIR = BASE_DIR / "reports"

for d in [OUT_TABLES, OUT_FIGURES, NOTEBOOKS_DIR, REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ============================================================
# MATPLOTLIB SETTINGS
# ============================================================
plt.rcParams.update({
    'figure.figsize': (10, 6),
    'font.size': 11,
    'axes.titlesize': 13,
    'axes.labelsize': 11,
    'figure.dpi': 150,
    'savefig.dpi': 150,
    'savefig.bbox': 'tight',
})
sns.set_style("whitegrid")
sns.set_palette("Set2")

# ============================================================
# LOAD DATA
# ============================================================
print("Loading datasets...")
df_mat = pd.read_csv(DATA_DIR / "student-mat.csv", sep=";")
df_por = pd.read_csv(DATA_DIR / "student-por.csv", sep=";")

print(f"Math: {df_mat.shape[0]} rows, {df_mat.shape[1]} columns")
print(f"Portuguese: {df_por.shape[0]} rows, {df_por.shape[1]} columns")

# ============================================================
# TABLE 1: Dataset Shapes
# ============================================================
print("\n[1/15] Dataset shapes...")
shapes_df = pd.DataFrame({
    'Veri Seti': ['Matematik (student-mat.csv)', 'Portekizce (student-por.csv)'],
    'Dosya': ['student-mat.csv', 'student-por.csv'],
    'Satır Sayısı': [df_mat.shape[0], df_por.shape[0]],
    'Sütun Sayısı': [df_mat.shape[1], df_por.shape[1]],
    'Ayırıcı': [';', ';'],
    'Açıklama': ['Matematik dersi öğrenci verisi', 'Portekizce dersi öğrenci verisi']
})
shapes_df.to_csv(OUT_TABLES / "dataset_shapes.csv", index=False)

# ============================================================
# TABLE 2: Missing & Duplicate Summary
# ============================================================
print("[2/15] Missing & duplicate analysis...")
missing_dup = pd.DataFrame({
    'Veri Seti': ['Matematik', 'Portekizce'],
    'Eksik Değer Sayısı': [df_mat.isnull().sum().sum(), df_por.isnull().sum().sum()],
    'Eksik Değer Oranı (%)': [
        round(df_mat.isnull().sum().sum() / (df_mat.shape[0] * df_mat.shape[1]) * 100, 2),
        round(df_por.isnull().sum().sum() / (df_por.shape[0] * df_por.shape[1]) * 100, 2)
    ],
    'Mükerrer Satır': [df_mat.duplicated().sum(), df_por.duplicated().sum()],
    'Temizlik Gereksinimi': ['Hayır (eksik veri yok)', 'Hayır (eksik veri yok)']
})
missing_dup.to_csv(OUT_TABLES / "missing_duplicate_summary.csv", index=False)

# ============================================================
# TABLE 3: Feature Dictionary
# ============================================================
print("[3/15] Feature dictionary...")

feature_dict_data = [
    ('school', 'Okul', 'Demografik', 'Kategorik', 'GP, MS', 'Öğrencinin kayıtlı olduğu okul', 'Özellik', 'Uygun', 'Düşük'),
    ('sex', 'Cinsiyet', 'Demografik', 'Kategorik', 'F, M', 'Öğrencinin cinsiyeti', 'Özellik', 'Uygun', 'Yüksek'),
    ('age', 'Yaş', 'Demografik', 'Sayısal', '15-22', 'Öğrencinin yaşı', 'Özellik', 'Uygun', 'Düşük'),
    ('address', 'Adres Türü', 'Demografik', 'Kategorik', 'U (Kent), R (Kır)', 'Ev adresi türü', 'Özellik', 'Uygun', 'Orta'),
    ('famsize', 'Aile Büyüklüğü', 'Ailesel', 'Kategorik', 'LE3 (≤3), GT3 (>3)', 'Aile büyüklüğü', 'Özellik', 'Uygun', 'Düşük'),
    ('Pstatus', 'Ebeveyn Durumu', 'Ailesel', 'Kategorik', 'T (Birlikte), A (Ayrı)', 'Ebeveynlerin birlikte yaşama durumu', 'Özellik', 'Uygun', 'Orta'),
    ('Medu', 'Anne Eğitimi', 'Sosyoekonomik', 'Ordinal', '0-4', 'Annenin eğitim düzeyi (0=yok, 4=yükseköğretim)', 'Özellik', 'Uygun', 'Yüksek'),
    ('Fedu', 'Baba Eğitimi', 'Sosyoekonomik', 'Ordinal', '0-4', 'Babanın eğitim düzeyi (0=yok, 4=yükseköğretim)', 'Özellik', 'Uygun', 'Yüksek'),
    ('Mjob', 'Anne Mesleği', 'Sosyoekonomik', 'Kategorik', 'teacher, health, services, at_home, other', 'Annenin mesleği', 'Özellik', 'Uygun', 'Orta'),
    ('Fjob', 'Baba Mesleği', 'Sosyoekonomik', 'Kategorik', 'teacher, health, services, at_home, other', 'Babanın mesleği', 'Özellik', 'Uygun', 'Orta'),
    ('reason', 'Okul Tercih Nedeni', 'Demografik', 'Kategorik', 'home, reputation, course, other', 'Okul tercih sebebi', 'Özellik', 'Uygun', 'Düşük'),
    ('guardian', 'Veli', 'Ailesel', 'Kategorik', 'mother, father, other', 'Yasal veli', 'Özellik', 'Uygun', 'Düşük'),
    ('traveltime', 'Yolculuk Süresi', 'Demografik', 'Ordinal', '1-4', 'Evden okula ulaşım süresi', 'Özellik', 'Uygun', 'Düşük'),
    ('studytime', 'Haftalık Ders Çalışma', 'Davranışsal', 'Ordinal', '1-4', 'Haftalık ders çalışma süresi', 'Özellik', 'Uygun', 'Düşük'),
    ('failures', 'Geçmiş Başarısızlık', 'Akademik geçmiş', 'Sayısal', '0-4', 'Geçmiş yıllarda kalma sayısı', 'Özellik', 'Uygun', 'Düşük'),
    ('schoolsup', 'Okul Desteği', 'Akademik destek', 'Kategorik', 'yes, no', 'Okul tarafından ek eğitim desteği', 'Özellik', 'Uygun', 'Düşük'),
    ('famsup', 'Aile Desteği', 'Ailesel', 'Kategorik', 'yes, no', 'Aileden eğitim desteği', 'Özellik', 'Uygun', 'Düşük'),
    ('paid', 'Ücretli Ders', 'Sosyoekonomik', 'Kategorik', 'yes, no', 'Ders konusunda ücretli ek ders', 'Özellik', 'Uygun', 'Orta'),
    ('activities', 'Etkinlikler', 'Davranışsal', 'Kategorik', 'yes, no', 'Ders dışı etkinliklere katılım', 'Özellik', 'Uygun', 'Düşük'),
    ('nursery', 'Anaokulu', 'Akademik geçmiş', 'Kategorik', 'yes, no', 'Anaokuluna gitmiş olma', 'Özellik', 'Uygun', 'Düşük'),
    ('higher', 'Yükseköğretim İsteği', 'Davranışsal', 'Kategorik', 'yes, no', 'Yükseköğretim hedefi', 'Özellik', 'Uygun', 'Düşük'),
    ('internet', 'İnternet Erişimi', 'Sosyoekonomik', 'Kategorik', 'yes, no', 'Evde internet erişimi', 'Özellik', 'Uygun', 'Orta'),
    ('romantic', 'Romantik İlişki', 'Davranışsal', 'Kategorik', 'yes, no', 'Romantik ilişki durumu', 'Özellik', 'Uygun', 'Düşük'),
    ('famrel', 'Aile İlişki Kalitesi', 'Ailesel', 'Ordinal', '1-5', 'Aile ilişkilerinin kalitesi', 'Özellik', 'Uygun', 'Düşük'),
    ('freetime', 'Boş Zaman', 'Davranışsal', 'Ordinal', '1-5', 'Okul sonrası boş zaman miktarı', 'Özellik', 'Uygun', 'Düşük'),
    ('goout', 'Arkadaşlarla Çıkma', 'Davranışsal', 'Ordinal', '1-5', 'Arkadaşlarla dışarı çıkma sıklığı', 'Özellik', 'Uygun', 'Düşük'),
    ('Dalc', 'Hafta İçi Alkol', 'Davranışsal', 'Ordinal', '1-5', 'Hafta içi alkol tüketimi', 'Özellik', 'Uygun', 'Düşük'),
    ('Walc', 'Hafta Sonu Alkol', 'Davranışsal', 'Ordinal', '1-5', 'Hafta sonu alkol tüketimi', 'Özellik', 'Uygun', 'Düşük'),
    ('health', 'Sağlık Durumu', 'Davranışsal', 'Ordinal', '1-5', 'Mevcut sağlık durumu', 'Özellik', 'Uygun', 'Düşük'),
    ('absences', 'Devamsızlık', 'Davranışsal', 'Sayısal', '0-93', 'Devamsızlık sayısı', 'Özellik', 'Uygun', 'Düşük'),
    ('G1', '1. Dönem Notu', 'Ara notlar / sızıntı riski', 'Sayısal', '0-20', 'Birinci dönem notu', 'Özellik (T1+)', 'T1 sonrası', 'Düşük'),
    ('G2', '2. Dönem Notu', 'Ara notlar / sızıntı riski', 'Sayısal', '0-20', 'İkinci dönem notu', 'Özellik (T2)', 'T2 sonrası', 'Düşük'),
    ('G3', 'Final Notu', 'Hedef değişken', 'Sayısal', '0-20', 'Final notu (hedef)', 'Hedef', 'Tahmin edilen', 'Düşük'),
]

feat_df = pd.DataFrame(feature_dict_data, columns=[
    'Değişken', 'Türkçe Karşılık', 'Grup', 'Tür', 'Değerler / Aralık',
    'Açıklama', 'Modelleme Rolü', 'Erken Uyarı Uygunluğu', 'Etik Risk'
])
feat_df.to_csv(OUT_TABLES / "feature_dictionary.csv", index=False)

# ============================================================
# TABLE 4: Target Distribution
# ============================================================
print("[4/15] Target distribution...")

def target_stats(df, name):
    g3 = df['G3']
    return {
        'Veri Seti': name,
        'Ortalama': round(g3.mean(), 2),
        'Medyan': g3.median(),
        'Std': round(g3.std(), 2),
        'Min': g3.min(),
        'Max': g3.max(),
        'Q1': g3.quantile(0.25),
        'Q3': g3.quantile(0.75),
        'G3=0 Sayısı': (g3 == 0).sum(),
        'G3=0 Oranı (%)': round((g3 == 0).sum() / len(g3) * 100, 1),
        'Geçti (G3≥10) Sayısı': (g3 >= 10).sum(),
        'Kaldı (G3<10) Sayısı': (g3 < 10).sum(),
        'Kaldı Oranı (%)': round((g3 < 10).sum() / len(g3) * 100, 1),
    }

target_dist = pd.DataFrame([target_stats(df_mat, 'Matematik'), target_stats(df_por, 'Portekizce')])
target_dist.to_csv(OUT_TABLES / "target_distribution.csv", index=False)

# ============================================================
# TABLE 5: G3=0 Analysis
# ============================================================
print("[5/15] G3=0 analysis...")

def g3_zero_analysis(df, name):
    zero = df[df['G3'] == 0]
    nonzero = df[df['G3'] > 0]
    return {
        'Veri Seti': name,
        'G3=0 Sayısı': len(zero),
        'G3=0 Oranı (%)': round(len(zero)/len(df)*100, 1),
        'G3=0 Ort. Absences': round(zero['absences'].mean(), 1) if len(zero) > 0 else np.nan,
        'G3>0 Ort. Absences': round(nonzero['absences'].mean(), 1),
        'G3=0 Ort. Failures': round(zero['failures'].mean(), 2) if len(zero) > 0 else np.nan,
        'G3>0 Ort. Failures': round(nonzero['failures'].mean(), 2),
        'G3=0 Ort. G1': round(zero['G1'].mean(), 1) if len(zero) > 0 else np.nan,
        'G3>0 Ort. G1': round(nonzero['G1'].mean(), 1),
        'G3=0 Ort. G2': round(zero['G2'].mean(), 1) if len(zero) > 0 else np.nan,
        'G3>0 Ort. G2': round(nonzero['G2'].mean(), 1),
        'G3=0 Ort. Studytime': round(zero['studytime'].mean(), 2) if len(zero) > 0 else np.nan,
        'G3>0 Ort. Studytime': round(nonzero['studytime'].mean(), 2),
    }

g3_zero_df = pd.DataFrame([g3_zero_analysis(df_mat, 'Matematik'), g3_zero_analysis(df_por, 'Portekizce')])
g3_zero_df.to_csv(OUT_TABLES / "g3_zero_analysis.csv", index=False)

# ============================================================
# TABLE 6: Pass/Fail Distribution
# ============================================================
print("[6/15] Pass/fail distribution...")

def pass_fail_row(df, name, include_zero):
    if not include_zero:
        df_sub = df[df['G3'] > 0]
    else:
        df_sub = df
    kaldi = (df_sub['G3'] < 10).sum()
    gecti = (df_sub['G3'] >= 10).sum()
    total = len(df_sub)
    return {
        'Veri Seti': name,
        'G3=0 Dahil mi?': 'Evet' if include_zero else 'Hayır',
        'Toplam': total,
        'Kaldı Sayısı (G3<10)': kaldi,
        'Geçti Sayısı (G3≥10)': gecti,
        'Kaldı Oranı (%)': round(kaldi/total*100, 1),
        'Geçti Oranı (%)': round(gecti/total*100, 1),
        'Dengesizlik Oranı': f"{gecti}:{kaldi} ({round(gecti/max(kaldi,1),1)}:1)",
    }

pf_rows = [
    pass_fail_row(df_mat, 'Matematik', True),
    pass_fail_row(df_mat, 'Matematik', False),
    pass_fail_row(df_por, 'Portekizce', True),
    pass_fail_row(df_por, 'Portekizce', False),
]
pf_df = pd.DataFrame(pf_rows)
pf_df.to_csv(OUT_TABLES / "pass_fail_distribution.csv", index=False)

# ============================================================
# TABLE 7: Feature Group Summary
# ============================================================
print("[7/15] Feature group summary...")

groups = feat_df['Grup'].value_counts().reset_index()
groups.columns = ['Grup', 'Değişken Sayısı']

type_counts = feat_df['Tür'].value_counts().reset_index()
type_counts.columns = ['Tür', 'Değişken Sayısı']

# Binary variables
binary_vars = ['school', 'sex', 'address', 'famsize', 'Pstatus', 'schoolsup', 'famsup',
               'paid', 'activities', 'nursery', 'higher', 'internet', 'romantic']
ordinal_vars = ['Medu', 'Fedu', 'traveltime', 'studytime', 'famrel', 'freetime',
                'goout', 'Dalc', 'Walc', 'health']

group_summary = pd.DataFrame({
    'Kategori': ['Toplam Değişken', 'Kategorik (Nominal)', 'Ordinal', 'Sayısal (Sürekli)',
                 'İkili (Binary)', 'Hedef Değişken', 'Sızıntı Riski Değişken'],
    'Sayı': [33, len(binary_vars) + 4, len(ordinal_vars), 4, len(binary_vars), 1, 2]
})
group_summary.to_csv(OUT_TABLES / "feature_group_summary.csv", index=False)

# ============================================================
# TABLE 8: Correlation with G3
# ============================================================
print("[8/15] Correlations with G3...")

numeric_cols = ['age', 'Medu', 'Fedu', 'traveltime', 'studytime', 'failures',
                'famrel', 'freetime', 'goout', 'Dalc', 'Walc', 'health', 'absences',
                'G1', 'G2']

corr_rows = []
for col in numeric_cols:
    pearson_mat = df_mat[col].corr(df_mat['G3'])
    spearman_mat = df_mat[col].corr(df_mat['G3'], method='spearman')
    pearson_por = df_por[col].corr(df_por['G3'])
    spearman_por = df_por[col].corr(df_por['G3'], method='spearman')
    corr_rows.append({
        'Değişken': col,
        'Pearson (Mat)': round(pearson_mat, 3),
        'Spearman (Mat)': round(spearman_mat, 3),
        'Pearson (Por)': round(pearson_por, 3),
        'Spearman (Por)': round(spearman_por, 3),
        'Ort. |Pearson|': round((abs(pearson_mat) + abs(pearson_por)) / 2, 3),
    })

corr_df = pd.DataFrame(corr_rows).sort_values('Ort. |Pearson|', ascending=False)
corr_df.to_csv(OUT_TABLES / "correlation_with_g3.csv", index=False)

# ============================================================
# TABLE 9: Ethical Risk Feature Table
# ============================================================
print("[9/15] Ethical risk analysis...")

ethical_vars = ['sex', 'address', 'Medu', 'Fedu', 'Mjob', 'Fjob', 'internet', 'paid', 'school']
ethical_rows = []

for var in ethical_vars:
    for val in df_mat[var].unique():
        subset = df_mat[df_mat[var] == val]
        n = len(subset)
        mean_g3 = round(subset['G3'].mean(), 2)
        fail_rate = round((subset['G3'] < 10).sum() / n * 100, 1)
        ethical_rows.append({
            'Değişken': var,
            'Grup/Kategori': val,
            'Öğrenci Sayısı (Mat)': n,
            'Ortalama G3': mean_g3,
            'Kaldı Oranı (%)': fail_rate,
            'Fairness Riski': 'Yüksek' if var in ['sex', 'Medu', 'Fedu', 'internet'] else 'Orta',
        })

ethical_df = pd.DataFrame(ethical_rows)
ethical_df.to_csv(OUT_TABLES / "ethical_risk_feature_table.csv", index=False)

# ============================================================
# FIGURES
# ============================================================
print("[10/15] Generating figures...")

# Figure 1: G3 Distribution - Math
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df_mat['G3'], bins=21, range=(-0.5, 20.5), color='steelblue', edgecolor='white', alpha=0.85)
ax.axvline(x=10, color='red', linestyle='--', linewidth=1.5, label='Geçme Eşiği (10)')
ax.axvline(x=df_mat['G3'].mean(), color='orange', linestyle='-', linewidth=1.5, label=f'Ortalama ({df_mat["G3"].mean():.1f})')
ax.set_xlabel('G3 (Final Notu)')
ax.set_ylabel('Öğrenci Sayısı')
ax.set_title('Matematik Veri Seti - G3 Dağılımı')
ax.legend()
ax.set_xticks(range(0, 21))
plt.tight_layout()
plt.savefig(OUT_FIGURES / "g3_distribution_math.png")
plt.close()

# Figure 2: G3 Distribution - Portuguese
fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(df_por['G3'], bins=21, range=(-0.5, 20.5), color='coral', edgecolor='white', alpha=0.85)
ax.axvline(x=10, color='red', linestyle='--', linewidth=1.5, label='Geçme Eşiği (10)')
ax.axvline(x=df_por['G3'].mean(), color='orange', linestyle='-', linewidth=1.5, label=f'Ortalama ({df_por["G3"].mean():.1f})')
ax.set_xlabel('G3 (Final Notu)')
ax.set_ylabel('Öğrenci Sayısı')
ax.set_title('Portekizce Veri Seti - G3 Dağılımı')
ax.legend()
ax.set_xticks(range(0, 21))
plt.tight_layout()
plt.savefig(OUT_FIGURES / "g3_distribution_portuguese.png")
plt.close()

# Figure 3: Boxplot by dataset
fig, ax = plt.subplots(figsize=(8, 5))
combined = pd.concat([
    df_mat[['G3']].assign(Ders='Matematik'),
    df_por[['G3']].assign(Ders='Portekizce')
])
sns.boxplot(data=combined, x='Ders', y='G3', ax=ax, palette=['steelblue', 'coral'])
ax.axhline(y=10, color='red', linestyle='--', linewidth=1, alpha=0.7, label='Geçme Eşiği')
ax.set_ylabel('G3 (Final Notu)')
ax.set_xlabel('')
ax.set_title('G3 Dağılımı - Matematik vs Portekizce')
ax.legend()
plt.tight_layout()
plt.savefig(OUT_FIGURES / "g3_boxplot_by_dataset.png")
plt.close()

# Figure 4: Pass/Fail Distribution
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):
    kaldi_inc = (df['G3'] < 10).sum()
    gecti_inc = (df['G3'] >= 10).sum()
    kaldi_exc = (df[df['G3'] > 0]['G3'] < 10).sum()
    gecti_exc = (df[df['G3'] > 0]['G3'] >= 10).sum()

    x = np.arange(2)
    w = 0.35
    bars1 = ax.bar(x - w/2, [kaldi_inc, gecti_inc], w, label='G3=0 dahil', color=color, alpha=0.7)
    bars2 = ax.bar(x + w/2, [kaldi_exc, gecti_exc], w, label='G3=0 hariç', color=color, alpha=1.0)
    ax.set_xticks(x)
    ax.set_xticklabels(['Kaldı (G3<10)', 'Geçti (G3≥10)'])
    ax.set_title(f'{name} - Geçti/Kaldı Dağılımı')
    ax.set_ylabel('Öğrenci Sayısı')
    ax.legend()
    for bar in bars1:
        ax.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height()),
                   ha='center', va='bottom', fontsize=9)
    for bar in bars2:
        ax.annotate(f'{int(bar.get_height())}', xy=(bar.get_x() + bar.get_width()/2, bar.get_height()),
                   ha='center', va='bottom', fontsize=9)
plt.tight_layout()
plt.savefig(OUT_FIGURES / "pass_fail_distribution.png")
plt.close()

# Figure 5: G1/G2/G3 Correlation Heatmap
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):
    corr_matrix = df[['G1', 'G2', 'G3']].corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdYlBu_r', vmin=0.5, vmax=1.0,
                ax=ax, square=True, linewidths=0.5)
    ax.set_title(f'{name} - G1/G2/G3 Korelasyon Matrisi')
plt.tight_layout()
plt.savefig(OUT_FIGURES / "g1_g2_g3_correlation_heatmap.png")
plt.close()

# Figure 6: Feature Correlation with G3 (bar chart)
fig, ax = plt.subplots(figsize=(12, 6))
corr_no_g = corr_df[~corr_df['Değişken'].isin(['G1', 'G2'])].copy()
corr_no_g = corr_no_g.sort_values('Pearson (Mat)', key=abs, ascending=True)
colors = ['forestgreen' if v > 0 else 'crimson' for v in corr_no_g['Pearson (Mat)']]
ax.barh(corr_no_g['Değişken'], corr_no_g['Pearson (Mat)'], color=colors, alpha=0.75)
ax.axvline(x=0, color='black', linewidth=0.5)
ax.set_xlabel('Pearson Korelasyon (Matematik)')
ax.set_title('Sayısal Değişkenlerin G3 ile Korelasyonu (G1/G2 Hariç)')
plt.tight_layout()
plt.savefig(OUT_FIGURES / "feature_correlation_with_g3.png")
plt.close()

# Figure 7: Absences vs G3
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):
    ax.scatter(df['absences'], df['G3'], alpha=0.4, color=color, s=20)
    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)
    ax.set_xlabel('Devamsızlık (absences)')
    ax.set_ylabel('G3')
    ax.set_title(f'{name} - Devamsızlık vs G3')
plt.tight_layout()
plt.savefig(OUT_FIGURES / "absences_vs_g3.png")
plt.close()

# Figure 8: Failures vs G3
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):
    sns.boxplot(data=df, x='failures', y='G3', ax=ax, color=color, width=0.5)
    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)
    ax.set_xlabel('Geçmiş Başarısızlık Sayısı (failures)')
    ax.set_ylabel('G3')
    ax.set_title(f'{name} - Başarısızlık Geçmişi vs G3')
plt.tight_layout()
plt.savefig(OUT_FIGURES / "failures_vs_g3.png")
plt.close()

# Figure 9: Studytime vs G3
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):
    sns.boxplot(data=df, x='studytime', y='G3', ax=ax, color=color, width=0.5)
    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)
    ax.set_xlabel('Haftalık Ders Çalışma (studytime)')
    ax.set_ylabel('G3')
    ax.set_title(f'{name} - Ders Çalışma vs G3')
plt.tight_layout()
plt.savefig(OUT_FIGURES / "studytime_vs_g3.png")
plt.close()

# Figure 10: Parent Education vs G3
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):
    medu_means = df.groupby('Medu')['G3'].mean()
    fedu_means = df.groupby('Fedu')['G3'].mean()
    x = np.arange(5)
    w = 0.35
    ax.bar(x - w/2, [medu_means.get(i, 0) for i in range(5)], w, label='Anne (Medu)', color='purple', alpha=0.7)
    ax.bar(x + w/2, [fedu_means.get(i, 0) for i in range(5)], w, label='Baba (Fedu)', color='teal', alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(['Yok (0)', 'İlk (1)', 'Orta (2)', 'Lise (3)', 'Üniv (4)'])
    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)
    ax.set_ylabel('Ortalama G3')
    ax.set_title(f'{name} - Ebeveyn Eğitimi vs G3')
    ax.legend()
plt.tight_layout()
plt.savefig(OUT_FIGURES / "parent_education_vs_g3.png")
plt.close()

# Figure 11: Alcohol vs G3
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):
    dalc_means = df.groupby('Dalc')['G3'].mean()
    walc_means = df.groupby('Walc')['G3'].mean()
    x = np.arange(1, 6)
    w = 0.35
    ax.bar(x - w/2, [dalc_means.get(i, 0) for i in range(1, 6)], w, label='Hafta içi (Dalc)', color='darkred', alpha=0.7)
    ax.bar(x + w/2, [walc_means.get(i, 0) for i in range(1, 6)], w, label='Hafta sonu (Walc)', color='darkorange', alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(['1 (Az)', '2', '3', '4', '5 (Çok)'])
    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)
    ax.set_ylabel('Ortalama G3')
    ax.set_title(f'{name} - Alkol Tüketimi vs G3')
    ax.legend()
plt.tight_layout()
plt.savefig(OUT_FIGURES / "alcohol_vs_g3.png")
plt.close()

# Figure 12: G3=0 Profile
print("[11/15] G3=0 profile figure...")
fig, axes = plt.subplots(1, 2, figsize=(14, 6))
compare_vars = ['absences', 'failures', 'studytime', 'G1', 'G2']

for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):
    zero_means = df[df['G3'] == 0][compare_vars].mean()
    nonzero_means = df[df['G3'] > 0][compare_vars].mean()

    x = np.arange(len(compare_vars))
    w = 0.35
    ax.bar(x - w/2, zero_means.values, w, label='G3=0', color='red', alpha=0.7)
    ax.bar(x + w/2, nonzero_means.values, w, label='G3>0', color='green', alpha=0.7)
    ax.set_xticks(x)
    ax.set_xticklabels(compare_vars)
    ax.set_title(f'{name} - G3=0 vs G3>0 Öğrenci Profili')
    ax.set_ylabel('Ortalama Değer')
    ax.legend()
plt.tight_layout()
plt.savefig(OUT_FIGURES / "g3_zero_profile.png")
plt.close()

print("[12/15] All figures generated.")

# ============================================================
# CORRELATION TABLE for G3>0 subset (leakage analysis)
# ============================================================
print("[13/15] Leakage correlation table...")

leakage_rows = []
for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:
    sub = df[df['G3'] > 0]
    leakage_rows.append({
        'Veri Seti': name,
        'Corr(G1,G3)': round(sub['G1'].corr(sub['G3']), 3),
        'Corr(G2,G3)': round(sub['G2'].corr(sub['G3']), 3),
        'Corr(G1,G2)': round(sub['G1'].corr(sub['G2']), 3),
        'N (G3>0)': len(sub),
        'Yorum': 'Çok yüksek korelasyon - zaman senaryosu gerekli'
    })
    leakage_rows.append({
        'Veri Seti': f'{name} (tümü)',
        'Corr(G1,G3)': round(df['G1'].corr(df['G3']), 3),
        'Corr(G2,G3)': round(df['G2'].corr(df['G3']), 3),
        'Corr(G1,G2)': round(df['G1'].corr(df['G2']), 3),
        'N (G3>0)': len(df),
        'Yorum': 'G3=0 dahil'
    })

leakage_df = pd.DataFrame(leakage_rows)
leakage_df.to_csv(OUT_TABLES / "g1_g2_g3_leakage_correlations.csv", index=False)

# ============================================================
# GENERATE JUPYTER NOTEBOOK
# ============================================================
print("[14/15] Generating Jupyter Notebook...")

def make_cell(cell_type, source, outputs=None):
    cell = {
        "cell_type": cell_type,
        "metadata": {},
        "source": source if isinstance(source, list) else [source],
    }
    if cell_type == "code":
        cell["execution_count"] = None
        cell["outputs"] = outputs or []
    return cell

cells = []

# ===== SECTION 1: Title =====
cells.append(make_cell("markdown", [
    "# Akademik Başarıyı Etkileyen Faktörlerin Veri Seti Analizi\n",
    "\n",
    "## Çalışmanın Amacı\n",
    "\n",
    "Bu not defteri, **UCI Student Performance** veri setinin kapsamlı bir keşifsel veri analizini (EDA) sunmaktadır. ",
    "Analiz, \"Akademik Başarıyı Etkileyen Sosyoekonomik, Ailesel ve Davranışsal Faktörlerin ",
    "Makine Öğrenmesi Yöntemleriyle Analizi ve Tahmini\" başlıklı akademik çalışmanın temelini oluşturmaktadır.\n",
    "\n",
    "### Neden Veri Seti Analizi Gereklidir?\n",
    "\n",
    "- Modelleme öncesi veri setinin yapısını, dağılımını ve sınırlılıklarını anlamak, güvenilir sonuçların ön koşuludur.\n",
    "- Hedef değişken G3'ün dağılımı, sınıf dengesizliği ve G3=0 öğrencilerin profili doğrudan model stratejisini belirler.\n",
    "- G1/G2 ara notlarının yüksek korelasyonu, veri sızıntısı riskini gösterir ve zaman senaryosu tasarımını zorunlu kılar.\n",
    "- Etik açıdan hassas değişkenlerin (cinsiyet, ebeveyn eğitimi, internet erişimi) belirlenmesi, adil bir erken uyarı sistemi için gereklidir.\n",
    "- Bu analiz, makale için doğrudan kullanılabilir tablolar, şekiller ve yorumlar üretir.\n",
    "\n",
    "**Önemli Not:** Bu not defteri nedensellik iddiası içermez. Tüm ilişkiler gözlemsel ve keşifsel düzeydedir."
]))

# ===== SECTION 2: Dataset Source =====
cells.append(make_cell("markdown", [
    "# 2. Veri Setinin Kaynağı ve Genel Tanıtımı\n",
    "\n",
    "| Özellik | Bilgi |\n",
    "|---|---|\n",
    "| **Veri Seti Adı** | UCI Student Performance Dataset |\n",
    "| **Kaynak** | UCI Machine Learning Repository |\n",
    "| **Referans** | Cortez, P., & Silva, A. (2008). Using Data Mining to Predict Secondary School Student Performance. |\n",
    "| **Bağlam** | Portekiz, iki ortaöğretim okulu (Gabriel Pereira, Mousinho da Silveira) |\n",
    "| **Dersler** | Matematik ve Portekizce dili |\n",
    "| **Dönem** | 2005-2006 öğretim yılı |\n",
    "| **Amaç** | Öğrenci başarısını etkileyen faktörlerin belirlenmesi ve tahmin edilmesi |\n",
    "\n",
    "### Neden Bu Veri Seti Yaygın Kullanılır?\n",
    "\n",
    "- Halka açık ve iyi belgelenmiş bir veri setidir.\n",
    "- Demografik, ailesel, davranışsal ve akademik değişkenlerin zengin bir kombinasyonunu sunar.\n",
    "- Eğitim veri madenciliği (Educational Data Mining) alanında temel bir referans niteliğindedir.\n",
    "- Basit ML karşılaştırmaları ve veri sızıntısı gösterimi için uygundur.\n",
    "\n",
    "### Genellenebilirlik Sınırlaması\n",
    "\n",
    "Veri seti yalnızca iki Portekiz okulunu kapsamaktadır. Farklı ülkelere, eğitim sistemlerine veya ",
    "dönemlere doğrudan genellenemez. Sonuçlar, bu bağlamsal kısıtlama altında yorumlanmalıdır."
]))

# ===== SECTION 3: File Structure =====
cells.append(make_cell("markdown", [
    "# 3. Dosya Yapısı ve Veri Yükleme"
]))

cells.append(make_cell("code", [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "from scipy import stats\n",
    "from pathlib import Path\n",
    "import warnings\n",
    "warnings.filterwarnings('ignore')\n",
    "\n",
    "# Matplotlib ayarları\n",
    "plt.rcParams.update({'figure.figsize': (10, 6), 'font.size': 11, 'figure.dpi': 120})\n",
    "sns.set_style('whitegrid')\n",
    "sns.set_palette('Set2')\n",
    "\n",
    "# Veri yükleme\n",
    "DATA_DIR = Path('/Users/melihtakyaci/Documents/student+performance/student')\n",
    "df_mat = pd.read_csv(DATA_DIR / 'student-mat.csv', sep=';')\n",
    "df_por = pd.read_csv(DATA_DIR / 'student-por.csv', sep=';')\n",
    "\n",
    "print(f'Matematik: {df_mat.shape[0]} satır, {df_mat.shape[1]} sütun')\n",
    "print(f'Portekizce: {df_por.shape[0]} satır, {df_por.shape[1]} sütun')\n",
    "print(f'\\nSütun listesi aynı mı: {list(df_mat.columns) == list(df_por.columns)}')"
]))

cells.append(make_cell("markdown", [
    "### Dosya Yapısı Özeti\n",
    "\n",
    "| Veri Seti | Dosya | Satır Sayısı | Sütun Sayısı | Ayırıcı | Açıklama |\n",
    "|---|---|---:|---:|---|---|\n",
    "| Matematik | student-mat.csv | 395 | 33 | ; | Matematik dersi öğrenci verisi |\n",
    "| Portekizce | student-por.csv | 649 | 33 | ; | Portekizce dersi öğrenci verisi |\n",
    "\n",
    "Her iki dosya aynı 33 sütun yapısına sahiptir. Ayırıcı karakter noktalı virgül (`;`) olup, ",
    "kodlama UTF-8'dir. Veri setleri arasında 382 ortak öğrenci bulunmaktadır (belgelemeye göre)."
]))

# ===== SECTION 4: Missing & Duplicate =====
cells.append(make_cell("markdown", [
    "# 4. Eksik Veri ve Mükerrer Kayıt Analizi"
]))

cells.append(make_cell("code", [
    "# Eksik veri kontrolü\n",
    "print('=== Matematik Veri Seti ===')\n",
    "print(f'Toplam eksik değer: {df_mat.isnull().sum().sum()}')\n",
    "print(f'Mükerrer satır: {df_mat.duplicated().sum()}')\n",
    "\n",
    "print('\\n=== Portekizce Veri Seti ===')\n",
    "print(f'Toplam eksik değer: {df_por.isnull().sum().sum()}')\n",
    "print(f'Mükerrer satır: {df_por.duplicated().sum()}')\n",
    "\n",
    "# Özet tablo\n",
    "missing_summary = pd.DataFrame({\n",
    "    'Veri Seti': ['Matematik', 'Portekizce'],\n",
    "    'Eksik Değer': [0, 0],\n",
    "    'Eksik Oran (%)': [0.0, 0.0],\n",
    "    'Mükerrer Satır': [df_mat.duplicated().sum(), df_por.duplicated().sum()],\n",
    "    'Temizlik Gereksinimi': ['Hayır', 'Hayır']\n",
    "})\n",
    "display(missing_summary)"
]))

cells.append(make_cell("markdown", [
    "### Yorum\n",
    "\n",
    "Veri setinde hiç eksik değer yoktur. Ancak **\"eksik veri yok\" veri kalitesi sorunsuzluğu anlamına gelmez:**\n",
    "\n",
    "- Değişkenlerin büyük çoğunluğu **öz-bildirimlidir** (self-reported) — doğruluk garanti edilemez.\n",
    "- G3=0 değerleri belirsizdir: sınav başarısızlığı mı, devamsızlık mı, okul terk mi?\n",
    "- Veri 2005-2006'dan gelir ve güncel durumu temsil etmeyebilir.\n",
    "- Bağlamsal faktörler (okul politikaları, ders müfredatı) belgelenmemiştir.\n",
    "- Kategorik değişkenler (Mjob, Fjob) geniş gruplamalar içerir, gerçek çeşitliliği yansıtmayabilir."
]))

# ===== SECTION 5: Feature Dictionary =====
cells.append(make_cell("markdown", [
    "# 5. Değişken Sözlüğü (Feature Dictionary)\n",
    "\n",
    "Aşağıdaki tablo, veri setindeki tüm 33 değişkeni açıklamaktadır."
]))

cells.append(make_cell("code", [
    "feature_dict = pd.read_csv('/Users/melihtakyaci/FSHAkademi/outputs/dataset_summary_tables/feature_dictionary.csv')\n",
    "display(feature_dict.style.set_properties(**{'text-align': 'left'}).set_table_styles(\n",
    "    [{'selector': 'th', 'props': [('text-align', 'left')]}]\n",
    "))"
]))

cells.append(make_cell("markdown", [
    "### Değişken Grupları\n",
    "\n",
    "| Grup | Değişken Sayısı | Açıklama |\n",
    "|---|---:|---|\n",
    "| Demografik | 5 | school, sex, age, address, reason |\n",
    "| Ailesel | 5 | famsize, Pstatus, guardian, famrel, famsup |\n",
    "| Sosyoekonomik | 6 | Medu, Fedu, Mjob, Fjob, internet, paid |\n",
    "| Davranışsal / Sosyal | 10 | studytime, activities, nursery, higher, romantic, freetime, goout, Dalc, Walc, health |\n",
    "| Akademik geçmiş / Destek | 4 | traveltime, failures, schoolsup, absences |\n",
    "| Ara notlar (sızıntı riski) | 2 | G1, G2 |\n",
    "| Hedef değişken | 1 | G3 |\n",
    "\n",
    "### Önemli Notlar:\n",
    "- **G1 ve G2**, hedef G3 ile çok yüksek korelasyona sahiptir. Dönem başı erken uyarı için kullanılamazlar.\n",
    "- **sex, Medu, Fedu, internet, address** etik/fairness açısından hassas değişkenlerdir.\n",
    "- **failures** geçmiş akademik başarısızlığı temsil eder ve güçlü bir tahmin edici olabilir."
]))

# ===== SECTION 6: Variable Distribution =====
cells.append(make_cell("markdown", [
    "# 6. Değişken Gruplarının Genel Dağılımı"
]))

cells.append(make_cell("code", [
    "# Değişken türleri\n",
    "binary_vars = ['school', 'sex', 'address', 'famsize', 'Pstatus', 'schoolsup', 'famsup',\n",
    "               'paid', 'activities', 'nursery', 'higher', 'internet', 'romantic']\n",
    "ordinal_vars = ['Medu', 'Fedu', 'traveltime', 'studytime', 'famrel', 'freetime',\n",
    "                'goout', 'Dalc', 'Walc', 'health']\n",
    "nominal_vars = ['Mjob', 'Fjob', 'reason', 'guardian']\n",
    "continuous_vars = ['age', 'absences', 'failures', 'G1', 'G2', 'G3']\n",
    "\n",
    "print(f'İkili (Binary): {len(binary_vars)}')\n",
    "print(f'Ordinal: {len(ordinal_vars)}')\n",
    "print(f'Nominal: {len(nominal_vars)}')\n",
    "print(f'Sayısal (Sürekli/Kesikli): {len(continuous_vars)}')\n",
    "print(f'Toplam: {len(binary_vars) + len(ordinal_vars) + len(nominal_vars) + len(continuous_vars)}')\n",
    "\n",
    "# Görselleştirme\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 4))\n",
    "\n",
    "# Grup dağılımı\n",
    "groups = ['Demografik', 'Ailesel', 'Sosyoekonomik', 'Davranışsal', 'Akademik', 'Ara Not', 'Hedef']\n",
    "counts = [5, 5, 6, 10, 4, 2, 1]\n",
    "axes[0].barh(groups, counts, color=sns.color_palette('Set2', len(groups)))\n",
    "axes[0].set_xlabel('Değişken Sayısı')\n",
    "axes[0].set_title('Değişken Grupları')\n",
    "for i, v in enumerate(counts):\n",
    "    axes[0].text(v + 0.1, i, str(v), va='center')\n",
    "\n",
    "# Tür dağılımı\n",
    "types = ['İkili', 'Ordinal', 'Nominal', 'Sayısal']\n",
    "type_counts = [len(binary_vars), len(ordinal_vars), len(nominal_vars), len(continuous_vars)]\n",
    "axes[1].barh(types, type_counts, color=sns.color_palette('Set3', len(types)))\n",
    "axes[1].set_xlabel('Değişken Sayısı')\n",
    "axes[1].set_title('Değişken Türleri')\n",
    "for i, v in enumerate(type_counts):\n",
    "    axes[1].text(v + 0.1, i, str(v), va='center')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/feature_groups_chart.png')\n",
    "plt.show()"
]))

# ===== SECTION 7: Target Variable =====
cells.append(make_cell("markdown", [
    "# 7. Hedef Değişken Analizi: G3\n",
    "\n",
    "G3, Portekiz not sistemi üzerinden 0-20 arasında bir final notudur. ",
    "Geçme eşiği genellikle **10** olarak kabul edilir (G3 ≥ 10: Geçti, G3 < 10: Kaldı).\n",
    "\n",
    "G3 = 0 değerleri özel dikkat gerektirir: bunlar sınav başarısızlığını, devamsızlığı veya okul terkini temsil edebilir."
]))

cells.append(make_cell("code", [
    "# G3 özet istatistikleri\n",
    "print('=== G3 Özet İstatistikleri ===')\n",
    "for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:\n",
    "    g3 = df['G3']\n",
    "    print(f'\\n{name}:')\n",
    "    print(f'  Ortalama: {g3.mean():.2f}')\n",
    "    print(f'  Medyan: {g3.median()}')\n",
    "    print(f'  Std: {g3.std():.2f}')\n",
    "    print(f'  Min/Max: {g3.min()}/{g3.max()}')\n",
    "    print(f'  Q1/Q3: {g3.quantile(0.25)}/{g3.quantile(0.75)}')\n",
    "    print(f'  G3=0: {(g3==0).sum()} ({(g3==0).sum()/len(g3)*100:.1f}%)')\n",
    "    print(f'  Geçti (≥10): {(g3>=10).sum()} ({(g3>=10).sum()/len(g3)*100:.1f}%)')\n",
    "    print(f'  Kaldı (<10): {(g3<10).sum()} ({(g3<10).sum()/len(g3)*100:.1f}%)')"
]))

cells.append(make_cell("code", [
    "# G3 dağılım grafikleri\n",
    "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n",
    "\n",
    "for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):\n",
    "    ax.hist(df['G3'], bins=21, range=(-0.5, 20.5), color=color, edgecolor='white', alpha=0.85)\n",
    "    ax.axvline(x=10, color='red', linestyle='--', linewidth=1.5, label='Geçme Eşiği (10)')\n",
    "    ax.axvline(x=df['G3'].mean(), color='orange', linestyle='-', linewidth=1.5, label=f'Ortalama ({df[\"G3\"].mean():.1f})')\n",
    "    ax.set_xlabel('G3 (Final Notu)')\n",
    "    ax.set_ylabel('Öğrenci Sayısı')\n",
    "    ax.set_title(f'{name} - G3 Dağılımı')\n",
    "    ax.legend()\n",
    "    ax.set_xticks(range(0, 21, 2))\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/g3_distribution_combined.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Boxplot karşılaştırma\n",
    "fig, ax = plt.subplots(figsize=(8, 5))\n",
    "combined = pd.concat([\n",
    "    df_mat[['G3']].assign(Ders='Matematik'),\n",
    "    df_por[['G3']].assign(Ders='Portekizce')\n",
    "])\n",
    "sns.boxplot(data=combined, x='Ders', y='G3', palette=['steelblue', 'coral'])\n",
    "ax.axhline(y=10, color='red', linestyle='--', alpha=0.7, label='Geçme Eşiği')\n",
    "ax.set_ylabel('G3 (Final Notu)')\n",
    "ax.set_title('G3 Dağılımı - Matematik vs Portekizce')\n",
    "ax.legend()\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/g3_boxplot_by_dataset.png')\n",
    "plt.show()"
]))

# ===== SECTION 8: G3=0 Analysis =====
cells.append(make_cell("markdown", [
    "# 8. G3 = 0 Öğrencilerin Analizi\n",
    "\n",
    "G3=0 öğrenciler, veri setinin en kritik alt grubudur. Bu değerler üç farklı durumu temsil edebilir:\n",
    "1. Final sınavına girmeme (devamsızlık)\n",
    "2. Okul terk etme (dropout)\n",
    "3. Gerçek sıfır puan (çok düşük olasılık)\n",
    "\n",
    "Bu belirsizlik, modelleme stratejisini doğrudan etkiler."
]))

cells.append(make_cell("code", [
    "# G3=0 vs G3>0 karşılaştırma\n",
    "compare_vars = ['absences', 'failures', 'studytime', 'G1', 'G2']\n",
    "\n",
    "for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:\n",
    "    zero = df[df['G3'] == 0]\n",
    "    nonzero = df[df['G3'] > 0]\n",
    "    print(f'\\n=== {name} ===')\n",
    "    print(f'G3=0: {len(zero)} öğrenci ({len(zero)/len(df)*100:.1f}%)')\n",
    "    print(f'G3>0: {len(nonzero)} öğrenci ({len(nonzero)/len(df)*100:.1f}%)')\n",
    "    print(f'\\n{\"Değişken\":<12} {\"G3=0 Ort.\":>10} {\"G3>0 Ort.\":>10} {\"Fark\":>8}')\n",
    "    print('-' * 45)\n",
    "    for var in compare_vars:\n",
    "        z_mean = zero[var].mean() if len(zero) > 0 else float('nan')\n",
    "        nz_mean = nonzero[var].mean()\n",
    "        diff = z_mean - nz_mean if not np.isnan(z_mean) else float('nan')\n",
    "        print(f'{var:<12} {z_mean:>10.2f} {nz_mean:>10.2f} {diff:>+8.2f}')"
]))

cells.append(make_cell("code", [
    "# G3=0 profil karşılaştırma grafiği\n",
    "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n",
    "compare_vars = ['absences', 'failures', 'studytime', 'G1', 'G2']\n",
    "\n",
    "for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):\n",
    "    zero_means = df[df['G3'] == 0][compare_vars].mean()\n",
    "    nonzero_means = df[df['G3'] > 0][compare_vars].mean()\n",
    "    x = np.arange(len(compare_vars))\n",
    "    w = 0.35\n",
    "    ax.bar(x - w/2, zero_means.values, w, label='G3=0', color='red', alpha=0.7)\n",
    "    ax.bar(x + w/2, nonzero_means.values, w, label='G3>0', color='green', alpha=0.7)\n",
    "    ax.set_xticks(x)\n",
    "    ax.set_xticklabels(compare_vars)\n",
    "    ax.set_title(f'{name} - G3=0 vs G3>0 Profil Karşılaştırması')\n",
    "    ax.set_ylabel('Ortalama Değer')\n",
    "    ax.legend()\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/g3_zero_profile.png')\n",
    "plt.show()"
]))

cells.append(make_cell("markdown", [
    "### Yorum\n",
    "\n",
    "G3=0 öğrenciler, genel öğrenci kitlesinden belirgin biçimde farklılaşmaktadır:\n",
    "- **G1 ve G2 ortalamaları çok düşüktür** — özellikle Matematik'te G1≈4, G2≈3 (G3>0 grubunda ≈11)\n",
    "- **Failures ortalaması yüksektir** — geçmiş başarısızlık öyküsü belirgindir\n",
    "- Bu profil, dropout veya kronik akademik zorluk yaşayan öğrencileri düşündürmektedir\n",
    "\n",
    "### Modelleme Stratejisi İçin Öneri\n",
    "\n",
    "| Senaryo | G3=0 Dahil mi? | Avantaj | Risk |\n",
    "|---|---|---|---|\n",
    "| Not tahmini (regresyon) | Hariç (G3>0) | Daha temiz dağılım | Yüksek riskli grubu kaçırma |\n",
    "| Erken uyarı (sınıflandırma) | Dahil | Risk grubunu tespit etme | G3=0 belirsizliği modeli karıştırabilir |\n",
    "| İki aşamalı | Her iki varyant | Karşılaştırmalı analiz | Daha karmaşık yorum |"
]))

# ===== SECTION 9: Pass/Fail =====
cells.append(make_cell("markdown", [
    "# 9. Geçti / Kaldı Sınıf Dağılımı\n",
    "\n",
    "Erken uyarı sistemi açısından hedef değişken ikili sınıflandırmaya dönüştürülür:\n",
    "- **Kaldı (at-risk):** G3 < 10 → Pozitif sınıf (tespit edilmesi gereken grup)\n",
    "- **Geçti (not at-risk):** G3 ≥ 10 → Negatif sınıf"
]))

cells.append(make_cell("code", [
    "# Geçti/Kaldı dağılımı - her iki senaryo\n",
    "print(f'{\"Veri Seti\":<12} {\"G3=0\":<8} {\"Kaldı\":<8} {\"Geçti\":<8} {\"Kaldı %\":<10} {\"Oran\"}')\n",
    "print('=' * 60)\n",
    "\n",
    "for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:\n",
    "    for inc_zero, label in [(True, 'Dahil'), (False, 'Hariç')]:\n",
    "        sub = df if inc_zero else df[df['G3'] > 0]\n",
    "        kaldi = (sub['G3'] < 10).sum()\n",
    "        gecti = (sub['G3'] >= 10).sum()\n",
    "        total = len(sub)\n",
    "        ratio = gecti / max(kaldi, 1)\n",
    "        print(f'{name:<12} {label:<8} {kaldi:<8} {gecti:<8} {kaldi/total*100:<10.1f} {ratio:.1f}:1')"
]))

cells.append(make_cell("code", [
    "# Geçti/Kaldı görselleştirme\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "\n",
    "for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):\n",
    "    kaldi_inc = (df['G3'] < 10).sum()\n",
    "    gecti_inc = (df['G3'] >= 10).sum()\n",
    "    kaldi_exc = (df[df['G3'] > 0]['G3'] < 10).sum()\n",
    "    gecti_exc = (df[df['G3'] > 0]['G3'] >= 10).sum()\n",
    "    \n",
    "    x = np.arange(2)\n",
    "    w = 0.35\n",
    "    ax.bar(x - w/2, [kaldi_inc, gecti_inc], w, label='G3=0 dahil', color=color, alpha=0.6)\n",
    "    ax.bar(x + w/2, [kaldi_exc, gecti_exc], w, label='G3=0 hariç', color=color, alpha=1.0)\n",
    "    ax.set_xticks(x)\n",
    "    ax.set_xticklabels(['Kaldı (G3<10)', 'Geçti (G3≥10)'])\n",
    "    ax.set_title(f'{name}')\n",
    "    ax.set_ylabel('Öğrenci Sayısı')\n",
    "    ax.legend()\n",
    "\n",
    "plt.suptitle('Geçti/Kaldı Dağılımı', y=1.02, fontsize=13)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/pass_fail_distribution.png')\n",
    "plt.show()"
]))

cells.append(make_cell("markdown", [
    "### Sınıf Dengesizliği Yorumu\n",
    "\n",
    "- Matematik'te ~33% kaldı oranı (G3=0 dahil) makul bir dengesizlik sunar.\n",
    "- Portekizce'de kaldı oranı daha düşüktür (~17%), daha belirgin dengesizlik vardır.\n",
    "- G3=0 hariç tutulduğunda dengesizlik daha da artar.\n",
    "\n",
    "**Modelleme için önemi:**\n",
    "- Doğruluk (accuracy) yanıltıcıdır — çoğunluk sınıfını tahmin etmek bile yüksek doğruluk verir.\n",
    "- Asıl önemli metrik: **Kaldı sınıfı recall** (at-risk recall) — kaç risk altındaki öğrenci doğru tespit edildi?\n",
    "- class_weight='balanced' veya SMOTE gibi dengesizlik stratejileri gereklidir."
]))

# ===== SECTION 10: G1/G2 Leakage =====
cells.append(make_cell("markdown", [
    "# 10. G1/G2 Ara Notları ve Veri Sızıntısı Analizi\n",
    "\n",
    "G1 (1. dönem notu) ve G2 (2. dönem notu), G3 ile çok yüksek korelasyona sahiptir. ",
    "Bu, tahmin gücü açısından avantaj gibi görünse de, **veri sızıntısı (data leakage)** riski taşır."
]))

cells.append(make_cell("code", [
    "# G1/G2/G3 korelasyonları\n",
    "print('=== G1/G2/G3 Korelasyon Matrisi ===')\n",
    "for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:\n",
    "    print(f'\\n{name} (tüm veri):')\n",
    "    print(df[['G1', 'G2', 'G3']].corr().round(3).to_string())\n",
    "    \n",
    "    sub = df[df['G3'] > 0]\n",
    "    print(f'\\n{name} (G3>0, N={len(sub)}):')\n",
    "    print(sub[['G1', 'G2', 'G3']].corr().round(3).to_string())"
]))

cells.append(make_cell("code", [
    "# Korelasyon ısı haritası\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "\n",
    "for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):\n",
    "    corr_matrix = df[['G1', 'G2', 'G3']].corr()\n",
    "    sns.heatmap(corr_matrix, annot=True, fmt='.3f', cmap='RdYlBu_r',\n",
    "                vmin=0.5, vmax=1.0, ax=ax, square=True, linewidths=0.5)\n",
    "    ax.set_title(f'{name} - G1/G2/G3 Korelasyonu')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/g1_g2_g3_correlation_heatmap.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# G1 vs G3 ve G2 vs G3 scatter\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "\n",
    "axes[0].scatter(df_mat['G1'], df_mat['G3'], alpha=0.4, s=20, color='steelblue')\n",
    "axes[0].plot([0,20], [0,20], 'r--', alpha=0.5)\n",
    "axes[0].set_xlabel('G1 (1. Dönem)')\n",
    "axes[0].set_ylabel('G3 (Final)')\n",
    "axes[0].set_title(f'Matematik: G1 vs G3 (r={df_mat[\"G1\"].corr(df_mat[\"G3\"]):.3f})')\n",
    "\n",
    "axes[1].scatter(df_mat['G2'], df_mat['G3'], alpha=0.4, s=20, color='steelblue')\n",
    "axes[1].plot([0,20], [0,20], 'r--', alpha=0.5)\n",
    "axes[1].set_xlabel('G2 (2. Dönem)')\n",
    "axes[1].set_ylabel('G3 (Final)')\n",
    "axes[1].set_title(f'Matematik: G2 vs G3 (r={df_mat[\"G2\"].corr(df_mat[\"G3\"]):.3f})')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.show()"
]))

cells.append(make_cell("markdown", [
    "### Zaman Senaryoları ve Sızıntı Yorumu\n",
    "\n",
    "| Senaryo | Kullanılan Özellikler | Amacı | Sızıntı Riski |\n",
    "|---|---|---|---|\n",
    "| **T0** (dönem başı) | G1/G2 hariç (30 özellik) | Gerçek erken uyarı | Yok |\n",
    "| **T1** (1. sınav sonrası) | G1 dahil (31 özellik) | Ara dönem müdahale | G1 bilinen, G2 bilinmiyor |\n",
    "| **T2** (2. sınav sonrası) | G1+G2 dahil (32 özellik) | Geç uyarı | G2→G3 yüksek korelasyon |\n",
    "\n",
    "**Sonuç:**\n",
    "- G1/G2 modele dahil edildiğinde yüksek doğruluk elde edilir, ancak bu **gerçek bir tahmin başarısı değildir.**\n",
    "- Operasyonel erken uyarı sistemi T0 senaryosuna dayanmalıdır.\n",
    "- T1/T2 senaryoları zaman karşılaştırması için kullanılabilir, ancak \"sızıntı\" olarak raporlanmalıdır."
]))

# ===== SECTION 11: Numeric Features =====
cells.append(make_cell("markdown", [
    "# 11. Sayısal Değişkenlerin G3 ile İlişkisi"
]))

cells.append(make_cell("code", [
    "# Korelasyon tablosu (G1/G2 hariç)\n",
    "numeric_cols = ['age', 'Medu', 'Fedu', 'traveltime', 'studytime', 'failures',\n",
    "                'famrel', 'freetime', 'goout', 'Dalc', 'Walc', 'health', 'absences']\n",
    "\n",
    "corr_results = []\n",
    "for col in numeric_cols:\n",
    "    r_mat = df_mat[col].corr(df_mat['G3'])\n",
    "    rho_mat = df_mat[col].corr(df_mat['G3'], method='spearman')\n",
    "    r_por = df_por[col].corr(df_por['G3'])\n",
    "    corr_results.append({\n",
    "        'Değişken': col,\n",
    "        'Pearson (Mat)': round(r_mat, 3),\n",
    "        'Spearman (Mat)': round(rho_mat, 3),\n",
    "        'Pearson (Por)': round(r_por, 3),\n",
    "        '|Ort Pearson|': round((abs(r_mat) + abs(r_por))/2, 3)\n",
    "    })\n",
    "\n",
    "corr_table = pd.DataFrame(corr_results).sort_values('|Ort Pearson|', ascending=False)\n",
    "display(corr_table)"
]))

cells.append(make_cell("code", [
    "# Korelasyon bar grafiği\n",
    "fig, ax = plt.subplots(figsize=(10, 6))\n",
    "corr_sorted = corr_table.sort_values('Pearson (Mat)', key=abs, ascending=True)\n",
    "colors = ['forestgreen' if v > 0 else 'crimson' for v in corr_sorted['Pearson (Mat)']]\n",
    "ax.barh(corr_sorted['Değişken'], corr_sorted['Pearson (Mat)'], color=colors, alpha=0.75)\n",
    "ax.axvline(x=0, color='black', linewidth=0.5)\n",
    "ax.set_xlabel('Pearson Korelasyon Katsayısı')\n",
    "ax.set_title('Sayısal Değişkenlerin G3 ile Korelasyonu (Matematik, G1/G2 Hariç)')\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/feature_correlation_with_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Failures vs G3\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):\n",
    "    sns.boxplot(data=df, x='failures', y='G3', ax=ax, color=color, width=0.5)\n",
    "    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "    ax.set_xlabel('Geçmiş Başarısızlık Sayısı')\n",
    "    ax.set_ylabel('G3')\n",
    "    ax.set_title(f'{name}')\n",
    "plt.suptitle('Geçmiş Başarısızlık (failures) vs Final Notu (G3)', y=1.02)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/failures_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Studytime vs G3\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):\n",
    "    sns.boxplot(data=df, x='studytime', y='G3', ax=ax, color=color, width=0.5)\n",
    "    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "    ax.set_xlabel('Haftalık Ders Çalışma Süresi')\n",
    "    ax.set_ylabel('G3')\n",
    "    ax.set_title(f'{name}')\n",
    "plt.suptitle('Ders Çalışma (studytime) vs Final Notu (G3)', y=1.02)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/studytime_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Parent education vs G3\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):\n",
    "    medu_means = df.groupby('Medu')['G3'].mean()\n",
    "    fedu_means = df.groupby('Fedu')['G3'].mean()\n",
    "    x = np.arange(5)\n",
    "    w = 0.35\n",
    "    ax.bar(x - w/2, [medu_means.get(i, 0) for i in range(5)], w, label='Anne (Medu)', color='purple', alpha=0.7)\n",
    "    ax.bar(x + w/2, [fedu_means.get(i, 0) for i in range(5)], w, label='Baba (Fedu)', color='teal', alpha=0.7)\n",
    "    ax.set_xticks(x)\n",
    "    ax.set_xticklabels(['Yok', 'İlk', 'Orta', 'Lise', 'Üniv'])\n",
    "    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "    ax.set_ylabel('Ortalama G3')\n",
    "    ax.set_title(f'{name}')\n",
    "    ax.legend()\n",
    "plt.suptitle('Ebeveyn Eğitim Düzeyi vs Ortalama G3', y=1.02)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/parent_education_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Alcohol vs G3\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "for ax, (df, name) in zip(axes, [(df_mat, 'Matematik'), (df_por, 'Portekizce')]):\n",
    "    dalc_means = df.groupby('Dalc')['G3'].mean()\n",
    "    walc_means = df.groupby('Walc')['G3'].mean()\n",
    "    x = np.arange(1, 6)\n",
    "    w = 0.35\n",
    "    ax.bar(x - w/2, [dalc_means.get(i, 0) for i in range(1, 6)], w, label='Hafta içi (Dalc)', color='darkred', alpha=0.7)\n",
    "    ax.bar(x + w/2, [walc_means.get(i, 0) for i in range(1, 6)], w, label='Hafta sonu (Walc)', color='darkorange', alpha=0.7)\n",
    "    ax.set_xticks(x)\n",
    "    ax.set_xticklabels(['1 (Az)', '2', '3', '4', '5 (Çok)'])\n",
    "    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "    ax.set_ylabel('Ortalama G3')\n",
    "    ax.set_title(f'{name}')\n",
    "    ax.legend()\n",
    "plt.suptitle('Alkol Tüketimi vs Ortalama G3', y=1.02)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/alcohol_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("code", [
    "# Absences vs G3\n",
    "fig, axes = plt.subplots(1, 2, figsize=(12, 5))\n",
    "for ax, (df, name, color) in zip(axes, [(df_mat, 'Matematik', 'steelblue'), (df_por, 'Portekizce', 'coral')]):\n",
    "    ax.scatter(df['absences'], df['G3'], alpha=0.4, s=20, color=color)\n",
    "    ax.axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "    ax.set_xlabel('Devamsızlık (absences)')\n",
    "    ax.set_ylabel('G3')\n",
    "    ax.set_title(f'{name} (r={df[\"absences\"].corr(df[\"G3\"]):.3f})')\n",
    "plt.suptitle('Devamsızlık vs Final Notu (G3)', y=1.02)\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/absences_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("markdown", [
    "### Sayısal Değişkenler - Yorum\n",
    "\n",
    "G1/G2 hariç tutulduğunda, sayısal değişkenlerin G3 ile korelasyonları genellikle **zayıf** düzeydedir:\n",
    "\n",
    "| İlişki Gücü | Değişkenler | |r| Aralığı |\n",
    "|---|---|---|\n",
    "| En güçlü (zayıf-orta) | failures | 0.30-0.36 |\n",
    "| Zayıf | Medu, Walc, goout, Fedu | 0.10-0.20 |\n",
    "| Çok zayıf | age, studytime, absences, health, freetime | <0.10 |\n",
    "\n",
    "**Önemli çıkarım:** Ara notlar (G1/G2) olmadan, bireysel özelliklerin G3'ü tahmin etme gücü sınırlıdır. ",
    "Bu, T0 senaryosunun neden zor olduğunu açıklar."
]))

# ===== SECTION 12: Categorical Features =====
cells.append(make_cell("markdown", [
    "# 12. Kategorik Değişkenlerin G3 ile İlişkisi"
]))

cells.append(make_cell("code", [
    "# Kategorik değişkenlerin G3 ortalaması ve kaldı oranı\n",
    "cat_vars = ['school', 'sex', 'address', 'famsize', 'Pstatus', 'Mjob', 'Fjob',\n",
    "            'reason', 'guardian', 'schoolsup', 'famsup', 'paid', 'activities',\n",
    "            'nursery', 'higher', 'internet', 'romantic']\n",
    "\n",
    "cat_results = []\n",
    "for var in cat_vars:\n",
    "    for val in sorted(df_mat[var].unique()):\n",
    "        subset = df_mat[df_mat[var] == val]\n",
    "        cat_results.append({\n",
    "            'Değişken': var,\n",
    "            'Kategori': val,\n",
    "            'N': len(subset),\n",
    "            'Ort G3': round(subset['G3'].mean(), 2),\n",
    "            'Medyan G3': subset['G3'].median(),\n",
    "            'Kaldı Oranı (%)': round((subset['G3'] < 10).sum() / len(subset) * 100, 1)\n",
    "        })\n",
    "\n",
    "cat_df = pd.DataFrame(cat_results)\n",
    "\n",
    "# En büyük farklara sahip değişkenler\n",
    "print('=== Kategoriler Arası En Büyük G3 Farkları (Matematik) ===')\n",
    "for var in cat_vars:\n",
    "    sub = cat_df[cat_df['Değişken'] == var]\n",
    "    diff = sub['Ort G3'].max() - sub['Ort G3'].min()\n",
    "    if diff > 1.5:\n",
    "        print(f'\\n{var} (fark: {diff:.2f}):')\n",
    "        print(sub[['Kategori', 'N', 'Ort G3', 'Kaldı Oranı (%)']].to_string(index=False))"
]))

cells.append(make_cell("code", [
    "# En etkili kategorik değişkenlerin görselleştirmesi\n",
    "fig, axes = plt.subplots(2, 2, figsize=(14, 10))\n",
    "\n",
    "# higher vs G3\n",
    "sns.boxplot(data=df_mat, x='higher', y='G3', ax=axes[0,0], palette='Set2')\n",
    "axes[0,0].set_title('Yükseköğretim İsteği vs G3')\n",
    "axes[0,0].axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "\n",
    "# school vs G3\n",
    "sns.boxplot(data=df_mat, x='school', y='G3', ax=axes[0,1], palette='Set2')\n",
    "axes[0,1].set_title('Okul vs G3')\n",
    "axes[0,1].axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "\n",
    "# Mjob vs G3\n",
    "sns.boxplot(data=df_mat, x='Mjob', y='G3', ax=axes[1,0], palette='Set2')\n",
    "axes[1,0].set_title('Anne Mesleği vs G3')\n",
    "axes[1,0].axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "\n",
    "# internet vs G3\n",
    "sns.boxplot(data=df_mat, x='internet', y='G3', ax=axes[1,1], palette='Set2')\n",
    "axes[1,1].set_title('İnternet Erişimi vs G3')\n",
    "axes[1,1].axhline(y=10, color='red', linestyle='--', alpha=0.5)\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('/Users/melihtakyaci/FSHAkademi/outputs/dataset_figures/categorical_vs_g3.png')\n",
    "plt.show()"
]))

cells.append(make_cell("markdown", [
    "### Kategorik Değişkenler - Yorum\n",
    "\n",
    "En belirgin farklılık gösteren kategorik değişkenler:\n",
    "\n",
    "1. **higher** (yükseköğretim isteği): \"yes\" grubu önemli ölçüde daha yüksek G3 ortalamasına sahiptir.\n",
    "2. **school**: GP okulundaki öğrenciler MS'den farklı dağılım gösterir.\n",
    "3. **Mjob** (anne mesleği): \"health\" ve \"teacher\" grupları daha yüksek ortalama gösterir.\n",
    "4. **internet**: Erişimi olan öğrenciler daha yüksek ortalamaya sahiptir.\n",
    "5. **schoolsup**: İlginç bir şekilde, okul desteği alan öğrenciler daha düşük ortalamaya sahiptir ",
    "(muhtemelen destek zaten düşük başarılı öğrencilere verilmektedir — ters nedensellik riski).\n",
    "\n",
    "**Uyarı:** Bu gözlemler ilişkiseldir, nedensel değildir."
]))

# ===== SECTION 13: Feature-Target Summary =====
cells.append(make_cell("markdown", [
    "# 13. Özellik-Hedef İlişki Özeti"
]))

cells.append(make_cell("code", [
    "# Özet tablo\n",
    "summary_data = [\n",
    "    ('G2', 'Ara notlar', 'Pearson', 'Çok güçlü (0.90+)', 'Sızıntı riski - T2 senaryosu', 'Zaman karşılaştırması'),\n",
    "    ('G1', 'Ara notlar', 'Pearson', 'Güçlü (0.80+)', 'Sızıntı riski - T1 senaryosu', 'Zaman karşılaştırması'),\n",
    "    ('failures', 'Akademik geçmiş', 'Pearson/Spearman', 'Orta (-0.30 ~ -0.36)', 'En güçlü T0 özelliği', 'Ana tahmin edici'),\n",
    "    ('Medu', 'Sosyoekonomik', 'Spearman', 'Zayıf (0.15-0.22)', 'Tutarlı pozitif ilişki', 'Etik dikkatle'),\n",
    "    ('Fedu', 'Sosyoekonomik', 'Spearman', 'Zayıf (0.10-0.18)', 'Tutarlı pozitif ilişki', 'Etik dikkatle'),\n",
    "    ('higher', 'Davranışsal', 'Grup farkı', 'Orta', 'Güçlü grup ayrımı', 'Ana tahmin edici'),\n",
    "    ('goout', 'Davranışsal', 'Pearson', 'Zayıf (-0.13 ~ -0.16)', 'Negatif ilişki', 'Destekleyici'),\n",
    "    ('Walc', 'Davranışsal', 'Pearson', 'Zayıf (-0.08 ~ -0.12)', 'Hafif negatif', 'Destekleyici'),\n",
    "    ('studytime', 'Davranışsal', 'Spearman', 'Çok zayıf (0.05-0.10)', 'Tutarsız', 'Dikkatli kullanım'),\n",
    "    ('absences', 'Davranışsal', 'Pearson', 'Çok zayıf (-0.03 ~ -0.05)', 'Tutarsız', 'Dikkatli kullanım'),\n",
    "    ('age', 'Demografik', 'Pearson', 'Çok zayıf (-0.05 ~ -0.16)', 'Yaş-tekrar ilişkisi olabilir', 'Dikkatli kullanım'),\n",
    "    ('internet', 'Sosyoekonomik', 'Grup farkı', 'Zayıf', 'SES proxy olabilir', 'Etik dikkatle'),\n",
    "]\n",
    "\n",
    "summary_df = pd.DataFrame(summary_data, columns=[\n",
    "    'Değişken', 'Grup', 'İlişki Türü', 'G3 ile İlişki Gücü', 'Yorum', 'Makalede Kullanım'\n",
    "])\n",
    "display(summary_df)"
]))

# ===== SECTION 14: Ethical Analysis =====
cells.append(make_cell("markdown", [
    "# 14. Etik ve Fairness Açısından Veri Seti Analizi\n",
    "\n",
    "Eğitimde erken uyarı sistemleri, risk altındaki öğrencileri **desteklemek** amacıyla kurulmalıdır. ",
    "Ancak bazı değişkenler yapısal eşitsizlikleri kodlayabilir ve modelin önyargılı davranmasına yol açabilir."
]))

cells.append(make_cell("code", [
    "# Etik açıdan hassas değişkenlerin analizi\n",
    "ethical_vars = ['sex', 'address', 'Medu', 'Fedu', 'internet', 'school']\n",
    "\n",
    "print('=== Etik/Fairness Hassas Değişkenler (Matematik) ===')\n",
    "print(f'{\"Değişken\":<10} {\"Kategori\":<8} {\"N\":<6} {\"Ort G3\":<8} {\"Kaldı %\":<10}')\n",
    "print('=' * 50)\n",
    "\n",
    "for var in ethical_vars:\n",
    "    for val in sorted(df_mat[var].unique()):\n",
    "        sub = df_mat[df_mat[var] == val]\n",
    "        fail_rate = (sub['G3'] < 10).sum() / len(sub) * 100\n",
    "        print(f'{var:<10} {str(val):<8} {len(sub):<6} {sub[\"G3\"].mean():<8.2f} {fail_rate:<10.1f}')\n",
    "    print()"
]))

cells.append(make_cell("markdown", [
    "### Etik Değerlendirme\n",
    "\n",
    "| Değişken | Hassasiyet | Risk | Öneri |\n",
    "|---|---|---|---|\n",
    "| sex | Yüksek | Cinsiyet temelli ayrım | Fairness testi zorunlu |\n",
    "| Medu/Fedu | Yüksek | SES kaynaklı eşitsizlik | Farkındalık ile kullanım |\n",
    "| internet | Orta | Dijital uçurum göstergesi | SES proxy olabilir |\n",
    "| address | Orta | Kır/kent ayrımı | Yapısal dezavantaj riski |\n",
    "| school | Düşük-Orta | Okul kalitesi farkı | Bağlamsal etki |\n",
    "| paid | Orta | Ekonomik erişim | SES proxy |\n",
    "\n",
    "### Öneriler:\n",
    "\n",
    "1. Bu değişkenler modelde kullanılabilir, ancak **fairness metrikleri** (demographic parity, equalized odds) ile denetlenmelidir.\n",
    "2. Model çıktısı **cezalandırıcı değil destekleyici** amaçla kullanılmalıdır.\n",
    "3. Grup bazlı performans farkları raporlanmalı, ancak **nedensellik iddiasından kaçınılmalıdır.**\n",
    "4. Veri seti bu değişkenleri içerdiği için \"önyargılıdır\" demek yanlıştır — ancak **dikkat gerektiren fairness-ilgili değişkenler** barındırmaktadır."
]))

# ===== SECTION 15: Math vs Portuguese Comparison =====
cells.append(make_cell("markdown", [
    "# 15. Matematik ve Portekizce Veri Setlerinin Karşılaştırılması"
]))

cells.append(make_cell("code", [
    "# Karşılaştırma tablosu\n",
    "comparison = pd.DataFrame({\n",
    "    'Özellik': ['Örneklem büyüklüğü', 'G3 ortalaması', 'G3 std', 'G3=0 sayısı', 'G3=0 oranı (%)',\n",
    "                'Kaldı oranı (%) (G3=0 dahil)', 'Kaldı oranı (%) (G3=0 hariç)',\n",
    "                'Corr(G1,G3)', 'Corr(G2,G3)', 'failures korelasyonu'],\n",
    "    'Matematik': [\n",
    "        395, round(df_mat['G3'].mean(), 2), round(df_mat['G3'].std(), 2),\n",
    "        (df_mat['G3']==0).sum(), round((df_mat['G3']==0).sum()/395*100, 1),\n",
    "        round((df_mat['G3']<10).sum()/395*100, 1),\n",
    "        round((df_mat[df_mat['G3']>0]['G3']<10).sum()/len(df_mat[df_mat['G3']>0])*100, 1),\n",
    "        round(df_mat['G1'].corr(df_mat['G3']), 3),\n",
    "        round(df_mat['G2'].corr(df_mat['G3']), 3),\n",
    "        round(df_mat['failures'].corr(df_mat['G3']), 3)\n",
    "    ],\n",
    "    'Portekizce': [\n",
    "        649, round(df_por['G3'].mean(), 2), round(df_por['G3'].std(), 2),\n",
    "        (df_por['G3']==0).sum(), round((df_por['G3']==0).sum()/649*100, 1),\n",
    "        round((df_por['G3']<10).sum()/649*100, 1),\n",
    "        round((df_por[df_por['G3']>0]['G3']<10).sum()/len(df_por[df_por['G3']>0])*100, 1),\n",
    "        round(df_por['G1'].corr(df_por['G3']), 3),\n",
    "        round(df_por['G2'].corr(df_por['G3']), 3),\n",
    "        round(df_por['failures'].corr(df_por['G3']), 3)\n",
    "    ]\n",
    "})\n",
    "display(comparison)"
]))

cells.append(make_cell("markdown", [
    "### Karşılaştırma Yorumu\n",
    "\n",
    "| Bulgu | Yorum |\n",
    "|---|---|\n",
    "| Portekizce daha büyük (649 vs 395) | İstatistiksel güç açısından avantajlı |\n",
    "| Portekizce G3 ortalaması daha yüksek | Ders zorluk farkı veya değerlendirme farklılığı |\n",
    "| Matematik'te kaldı oranı daha yüksek | Daha dengeli sınıf dağılımı — erken uyarı için daha uygun |\n",
    "| G1/G2 korelasyonları her ikisinde çok yüksek | Sızıntı riski evrensel |\n",
    "| 382 ortak öğrenci var | Birleştirmede dikkat gerekli |\n",
    "\n",
    "### Önerilen Kullanım Stratejisi\n",
    "\n",
    "1. **Ana analiz:** Matematik alt kümesi (daha dengeli sınıf, daha zorlu tahmin problemi)\n",
    "2. **Dış doğrulama:** Portekizce alt kümesi (bağımsız replikasyon)\n",
    "3. **Birleştirme:** Yalnızca ortak öğrenci çakışması düzgün ele alınırsa ve ders göstergesi eklenirse\n",
    "4. **Doğrudan birleştirme kaçınılmalıdır** — ders konusu farkı sonuçları karıştırabilir"
]))

# ===== SECTION 16: Strengths =====
cells.append(make_cell("markdown", [
    "# 16. Veri Setinin Güçlü Yönleri\n",
    "\n",
    "1. **Halka açık ve iyi belgelenmiş:** UCI Repository'de ücretsiz erişilebilir, orijinal makale referansı mevcut.\n",
    "2. **Eksik veri yok:** Tüm 33 değişken tüm öğrenciler için dolu.\n",
    "3. **Zengin değişken çeşitliliği:** Demografik, ailesel, sosyoekonomik, davranışsal ve akademik boyutlar.\n",
    "4. **Eğitim veri madenciliği için referans:** Alanda en çok kullanılan veri setlerinden biri.\n",
    "5. **Veri sızıntısı gösterimi:** G1/G2 korelasyonu, zaman farkındalığı öğretimi için idealdir.\n",
    "6. **Basit ML karşılaştırmaları:** Küçük boyut, hızlı deneyler yapılmasını sağlar.\n",
    "7. **Etik tartışma materyali:** Fairness-ilgili değişkenler, sorumlu AI tartışması için fırsat sunar.\n",
    "8. **İki ders alt kümesi:** İç replikasyon / dış doğrulama imkanı sağlar."
]))

# ===== SECTION 17: Limitations =====
cells.append(make_cell("markdown", [
    "# 17. Veri Setinin Sınırlılıkları\n",
    "\n",
    "| Sınırlılık | Etki | Şiddet |\n",
    "|---|---|---|\n",
    "| **Küçük örneklem** (395 Mat, 649 Por) | İstatistiksel güç sınırlı, model genellenebilirliği düşük | Yüksek |\n",
    "| **Eski veri** (2005-2006) | Güncel eğitim bağlamını temsil etmeyebilir | Orta |\n",
    "| **Tek ülke/bölge** (2 Portekiz okulu) | Kültürel/bağlamsal genelleme yapılamaz | Yüksek |\n",
    "| **Öz-bildirimli değişkenler** | Yanıt yanlılığı riski | Orta |\n",
    "| **G3=0 belirsizliği** | Dropout vs sınav başarısızlığı ayrılamıyor | Orta |\n",
    "| **G1/G2 sızıntı riski** | Dikkatli zaman senaryosu gerekli | Yüksek |\n",
    "| **Sınıf dengesizliği** | Özellikle Portekizce'de belirgin | Orta |\n",
    "| **Gerçek zamanlı veri yok** | Haftalık davranış verileri mevcut değil | Yüksek |\n",
    "| **Müdahale etiketi yok** | Erken uyarının etkisi ölçülemez | Orta |\n",
    "| **Fairness-hassas değişkenler** | Yapısal eşitsizlik kodlanmış olabilir | Orta |\n",
    "| **Ordinal kodlama** | Eşit aralık varsayımı tartışmalı | Düşük |\n",
    "| **Geniş kategori grupları** | Mjob/Fjob gerçek çeşitliliği yansıtmayabilir | Düşük |\n",
    "\n",
    "### Genel Değerlendirme\n",
    "\n",
    "Bu veri seti, **keşifsel analiz, yöntem karşılaştırması ve pedagojik amaçlar** için uygundur. ",
    "Ancak **operasyonel bir erken uyarı sistemi** kurmak için yeterli değildir. ",
    "Sonuçlar bu bağlamda yorumlanmalı ve genellenebilirlik iddiaları dikkatli tutulmalıdır."
]))

# ===== SECTION 18: Modeling Strategy =====
cells.append(make_cell("markdown", [
    "# 18. Modelleme İçin Önerilen Veri Kullanım Stratejisi\n",
    "\n",
    "| Varyant | Veri | G3=0 | G1/G2 | Amaç | Avantaj | Risk |\n",
    "|---|---|---|---|---|---|---|\n",
    "| V1 | Mat | Hariç | Hariç (T0) | Gerçek erken uyarı | Temiz, sızıntısız | Düşük tahmin gücü |\n",
    "| V2 | Mat | Dahil | Hariç (T0) | Risk-duyarlı erken uyarı | Dropout dahil | G3=0 belirsizliği |\n",
    "| V3 | Mat | Hariç | G1 dahil (T1) | Ara dönem müdahale | Daha yüksek doğruluk | Kısmi sızıntı |\n",
    "| V4 | Mat | Hariç | G1+G2 (T2) | Zaman karşılaştırması | En yüksek doğruluk | Yüksek sızıntı |\n",
    "| V5 | Por | Hariç | Hariç (T0) | Dış doğrulama | Bağımsız replikasyon | Farklı ders bağlamı |\n",
    "| V6 | Mat+Por | Hariç | Hariç (T0) | Birleşik analiz | Daha büyük N | Çakışma + ders farkı |\n",
    "\n",
    "### Önerilen Ana Strateji\n",
    "\n",
    "**Birincil:** V1 (Matematik, G3=0 hariç, T0) — akademik makalenin ana bulgusu\n",
    "**İkincil:** V3 (T1 senaryosu) — zaman etkisini göstermek için\n",
    "**Doğrulama:** V5 (Portekizce) — genellenebilirlik testi"
]))

# ===== SECTION 19: Article Paragraph =====
cells.append(make_cell("markdown", [
    "# 19. Makale İçin Kullanılabilecek Veri Seti Paragrafı\n",
    "\n",
    "> Bu çalışmada, Cortez ve Silva (2008) tarafından derlenen UCI Student Performance veri seti kullanılmıştır. ",
    "Veri seti, 2005-2006 öğretim yılında Portekiz'deki iki ortaöğretim okulundan (Gabriel Pereira ve Mousinho da Silveira) ",
    "toplanan öğrenci verilerini içermektedir. Çalışmada öncelikli olarak Matematik alt kümesi (N=395) kullanılmış, ",
    "Portekizce alt kümesi (N=649) dış doğrulama amacıyla değerlendirilmiştir. Veri seti 33 değişken barındırmakta olup; ",
    "demografik (cinsiyet, yaş, adres), ailesel (ebeveyn eğitimi, aile büyüklüğü), davranışsal (ders çalışma, alkol tüketimi, ",
    "devamsızlık) ve akademik (geçmiş başarısızlıklar, ara dönem notları) boyutları kapsamaktadır. Hedef değişken, ",
    "20 üzerinden verilen final notu (G3) olup; erken uyarı sistemi bağlamında G3 < 10 eşiği ile ikili sınıflandırmaya ",
    "dönüştürülmüştür. G3=0 değerleri (N=38, %9.6, Matematik) sınav devamsızlığı veya okul terkini temsil edebileceğinden, ",
    "ana analizlerde hariç tutulmuş ve ayrıca raporlanmıştır. G1 (1. dönem) ve G2 (2. dönem) ara notları, G3 ile çok ",
    "yüksek korelasyon gösterdiğinden (r > 0.80), zaman senaryoları tanımlanarak sızıntı riski kontrol edilmiştir. ",
    "Veri setinin sınırlılıkları — küçük örneklem, tek bölge, eski veri, öz-bildirimli değişkenler — tüm bulguların ",
    "yorumlanmasında göz önünde bulundurulmuştur."
]))

# ===== SECTION 20: EDA Findings =====
cells.append(make_cell("markdown", [
    "# 20. Makale İçin Kullanılabilecek EDA Bulguları\n",
    "\n",
    "- G3 dağılımı yaklaşık normal olup, sol kuyrukta G3=0 birikimi gözlenmektedir (Mat: %9.6, Por: %3.7).\n",
    "- Sınıf dengesizliği mevcuttur: Matematik'te %33 kaldı oranı, Portekizce'de %17 (G3=0 dahil).\n",
    "- G1/G2 ara notları G3 ile çok güçlü korelasyon göstermektedir (r = 0.80-0.90+), bu nedenle zaman senaryosu tanımlanmıştır.\n",
    "- G3=0 öğrenciler, düşük G1/G2, yüksek failures ve farklı devamsızlık profili ile genel gruptan ayrışmaktadır.\n",
    "- Ara notlar hariç tutulduğunda, en güçlü bireysel tahmin edici **failures** değişkenidir (|r| ≈ 0.30-0.36).\n",
    "- Ebeveyn eğitim düzeyi (Medu, Fedu) ile G3 arasında zayıf pozitif ilişki gözlenmektedir (|r| ≈ 0.15-0.22).\n",
    "- Yükseköğretim isteği (higher=yes) ile belirgin G3 farkı bulunmaktadır.\n",
    "- Alkol tüketimi (Walc, Dalc) ile G3 arasında zayıf negatif ilişki vardır.\n",
    "- Devamsızlık (absences) ile G3 ilişkisi beklenenden zayıftır (|r| < 0.10).\n",
    "- Cinsiyet, ebeveyn eğitimi, internet erişimi gibi değişkenler fairness açısından dikkat gerektirmektedir.\n",
    "- Bireysel özelliklerin tahmin gücü sınırlıdır; bu, T0 senaryosunun zorluğunu açıklamaktadır.\n",
    "\n",
    "**Not:** Tüm bulgular gözlemsel düzeydedir ve nedensellik iddiası içermez."
]))

# ===== SECTION 21: Conclusion =====
cells.append(make_cell("markdown", [
    "# 21. Sonuç\n",
    "\n",
    "## Veri Seti Neye Uygundur?\n",
    "\n",
    "- Eğitim veri madenciliğinde temel kavramların gösterimi\n",
    "- Veri sızıntısı ve zaman senaryosu farkındalığı eğitimi\n",
    "- Farklı ML yöntemlerinin karşılaştırılması\n",
    "- Özellik-hedef ilişkilerinin keşifsel analizi\n",
    "- Sınıf dengesizliği ve fairness tartışması\n",
    "\n",
    "## Veri Seti Neye Yeterli Değildir?\n",
    "\n",
    "- Operasyonel erken uyarı sistemi kurmak (gerçek zamanlı veri, müdahale etiketi yok)\n",
    "- Genellenebilir sonuçlar üretmek (tek bölge, küçük N, eski veri)\n",
    "- Nedensel çıkarım yapmak (gözlemsel veri, karıştırıcılar kontrol edilmemiş)\n",
    "- Derin öğrenme modelleri eğitmek (veri boyutu yetersiz)\n",
    "\n",
    "## Sorumlu Kullanım İlkeleri\n",
    "\n",
    "1. Sonuçlar, veri setinin sınırlılıkları ile birlikte raporlanmalıdır.\n",
    "2. G1/G2 kullanımında zaman senaryosu açıkça belirtilmelidir.\n",
    "3. Model başarısı, at-risk sınıfı metrikleri (recall, precision, F1) ile ölçülmelidir.\n",
    "4. Etik açıdan hassas değişkenler için fairness testleri yapılmalıdır.\n",
    "5. G3=0 kararı (dahil/hariç) gerekçelendirilmelidir.\n",
    "6. Bulgular \"bu bağlamda gözlenen ilişkiler\" olarak sunulmalıdır.\n",
    "\n",
    "## Veri Analizi Modelleme Stratejisini Nasıl Değiştirir?\n",
    "\n",
    "Bu analiz, şu stratejik kararları desteklemektedir:\n",
    "- **Pozitif sınıf:** Kaldı (G3<10) — erken uyarı odaklı\n",
    "- **Ana metrik:** At-risk recall (sensitivity)\n",
    "- **Zaman senaryoları:** T0 (erken), T1 (ara), T2 (geç) ayrımı zorunlu\n",
    "- **G3=0:** Ana analizde hariç, ek analizde dahil\n",
    "- **Dengesizlik:** class_weight veya oversampling gerekli\n",
    "- **Doğrulama:** Portekizce alt kümesi ile dış test"
]))

# ============================================================
# WRITE NOTEBOOK
# ============================================================
notebook = {
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.11.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5,
    "cells": cells
}

notebook_path = NOTEBOOKS_DIR / "veri_seti_analiz_raporu.ipynb"
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, ensure_ascii=False, indent=1)

print(f"\n[15/15] Notebook saved: {notebook_path}")

# ============================================================
# GENERATE MARKDOWN REPORT
# ============================================================
print("Generating markdown report...")

report_content = """# Veri Seti Analiz Raporu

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

"""

# Add target stats to report
for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:
    g3 = df['G3']
    report_content += f"""### {name}
- Ortalama: {g3.mean():.2f}, Medyan: {g3.median()}, Std: {g3.std():.2f}
- Min/Max: {g3.min()}/{g3.max()}, Q1/Q3: {g3.quantile(0.25)}/{g3.quantile(0.75)}
- G3=0: {(g3==0).sum()} öğrenci ({(g3==0).sum()/len(g3)*100:.1f}%)
- Geçti (≥10): {(g3>=10).sum()} ({(g3>=10).sum()/len(g3)*100:.1f}%)
- Kaldı (<10): {(g3<10).sum()} ({(g3<10).sum()/len(g3)*100:.1f}%)

"""

report_content += """## 4. G3=0 Analizi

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
"""

for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:
    for inc, label in [(True, 'Dahil'), (False, 'Hariç')]:
        sub = df if inc else df[df['G3'] > 0]
        k = (sub['G3'] < 10).sum()
        g = (sub['G3'] >= 10).sum()
        report_content += f"| {name} | {label} | {k} | {g} | {k/len(sub)*100:.1f} | {g/max(k,1):.1f}:1 |\n"

report_content += """
## 6. G1/G2 Korelasyonları ve Sızıntı Riski

| Veri Seti | Corr(G1,G3) | Corr(G2,G3) | Corr(G1,G2) |
|---|---:|---:|---:|
"""

for name, df in [('Matematik', df_mat), ('Portekizce', df_por)]:
    sub = df[df['G3'] > 0]
    report_content += f"| {name} (G3>0) | {sub['G1'].corr(sub['G3']):.3f} | {sub['G2'].corr(sub['G3']):.3f} | {sub['G1'].corr(sub['G2']):.3f} |\n"

report_content += """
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
"""

report_path = REPORTS_DIR / "veri_seti_analiz_raporu.md"
with open(report_path, 'w', encoding='utf-8') as f:
    f.write(report_content)

print(f"Report saved: {report_path}")

# ============================================================
# FINAL SUMMARY
# ============================================================
print("\n" + "="*60)
print("TAMAMLANDI - Tüm çıktılar oluşturuldu")
print("="*60)
print(f"\nNotebook: {notebook_path}")
print(f"Rapor: {report_path}")
print(f"\nTablolar ({OUT_TABLES}):")
for f in sorted(OUT_TABLES.glob("*.csv")):
    print(f"  - {f.name}")
print(f"\nŞekiller ({OUT_FIGURES}):")
for f in sorted(OUT_FIGURES.glob("*.png")):
    print(f"  - {f.name}")
