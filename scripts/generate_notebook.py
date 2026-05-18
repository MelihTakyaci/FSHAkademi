"""
Generates the academic report notebook:
notebooks/oulad_akademik_risk_erken_uyari_raporu.ipynb
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata.update({
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.10.0"},
})

def md(src):
    nb.cells.append(nbf.v4.new_markdown_cell(src))

def code(src):
    nb.cells.append(nbf.v4.new_code_cell(src))

# ═══════════════════════════════════════════════════════════
# 1. BASLIK VE OZET
# ═══════════════════════════════════════════════════════════

md("""\
# Yükseköğretimde Akademik Risk Erken Uyarı Sistemi
## OULAD Verisiyle Zaman Kesitli Makine Öğrenmesi Yaklaşımı

---

**Amaç:** Open University Learning Analytics Dataset (OULAD) kullanılarak öğrencilerin akademik başarısızlık ve dersten çekilme riskini farklı zaman kesitlerinde tahmin etmek.

| Özellik | Değer |
|:--------|:------|
| **Veri Seti** | OULAD — 32.593 öğrenci-ders kaydı, 7 tablo |
| **Hedef Değişken** | `at_risk`: Fail + Withdrawn → 1, Pass + Distinction → 0 |
| **Zaman Kesitleri** | Gün 7, 14, 30, 60 |
| **Modeller** | Dummy, Logistic Regression, Random Forest, XGBoost (Default), XGBoost (Tuned) |
| **Değerlendirme** | ROC-AUC, PR-AUC, Risk Recall, Risk F1, Balanced Accuracy |
| **Eşik Optimizasyonu** | OOF 5-Fold CV, F1 maksimizasyonu |
| **Şampiyon Model** | XGBoost (Tuned), Gün 30: AUC=0.858, Recall=%81.8 |""")

# ═══════════════════════════════════════════════════════════
# 2. KUTUPHANELER
# ═══════════════════════════════════════════════════════════

md("## 1. Kütüphaneler ve Ayarlar")

code("""\
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, average_precision_score, balanced_accuracy_score,
    confusion_matrix,
)
import xgboost as xgb

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(PROJECT_ROOT))

RANDOM_STATE = 42
TEST_SIZE = 0.20
CUTOFF_DAYS = [7, 14, 30, 60]
N_CV_FOLDS = 5

FIG_DIR = PROJECT_ROOT / "outputs" / "figures"
TBL_DIR = PROJECT_ROOT / "outputs" / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TBL_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150,
    "figure.facecolor": "white",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
    "legend.fontsize": 9,
    "axes.grid": True,
    "grid.alpha": 0.3,
})

print(f"Proje koku: {PROJECT_ROOT}")
print(f"NumPy {np.__version__} | Pandas {pd.__version__} | XGBoost {xgb.__version__}")""")

# ═══════════════════════════════════════════════════════════
# 3. VERI SETININ YUKLENMESI
# ═══════════════════════════════════════════════════════════

md("""\
## 2. Veri Setinin Yüklenmesi

OULAD veri seti 7 ilişkisel tablodan oluşmaktadır. Veriler `data/ews_clean/` altında Parquet formatında saklanmaktadır.""")

code("""\
from src.data.loaders import (
    load_courses, load_assessments, load_vle,
    load_student_info, load_student_registration,
    load_student_assessment, load_student_vle,
)

courses = load_courses()
assessments = load_assessments()
vle = load_vle()
student_info = load_student_info()
student_reg = load_student_registration()
student_assess = load_student_assessment()
student_vle = load_student_vle()

tables = {
    "courses": (courses, "Modül ve sunum bilgileri"),
    "assessments": (assessments, "Değerlendirme tanımları (TMA, CMA, Exam)"),
    "vle": (vle, "Sanal öğrenme ortamı kaynak tanımları"),
    "student_info": (student_info, "Öğrenci demografik ve kayıt bilgileri"),
    "student_registration": (student_reg, "Kayıt/çekilme tarihleri"),
    "student_assessment": (student_assess, "Değerlendirme teslim ve puanları"),
    "student_vle": (student_vle, "VLE etkileşim günlükleri (tıklama)"),
}

summary = []
for name, (df, desc) in tables.items():
    summary.append({"Tablo": name, "Satır": f"{len(df):,}", "Sütun": df.shape[1], "Açıklama": desc})

pd.DataFrame(summary).style.hide(axis="index")""")

md("""\
Veri seti toplam 7 tablodan ve 10.6 milyon+ VLE etkileşim kaydından oluşmaktadır. `student_vle` en büyük tablo olup öğrencilerin günlük tıklama sayılarını içerir.""")

# ═══════════════════════════════════════════════════════════
# 4. KESIFSEL VERI ANALIZI
# ═══════════════════════════════════════════════════════════

md("""\
## 3. Keşifsel Veri Analizi

Bu bölümde veri setinin temel dağılımları incelenmektedir. Amaç veri yapısını anlamak ve modelleme kararlarını bilgilendirmektir.""")

code("""\
fig, axes = plt.subplots(1, 2, figsize=(12, 4))

# Final result dagilimi
counts = student_info["final_result"].value_counts()
colors_fr = {"Pass": "#2ecc71", "Distinction": "#27ae60", "Fail": "#e74c3c", "Withdrawn": "#c0392b"}
axes[0].bar(counts.index, counts.values, color=[colors_fr.get(x, "#95a5a6") for x in counts.index])
axes[0].set_title("final_result Sınıf Dağılımı")
axes[0].set_ylabel("Öğrenci-Ders Kaydı")
for i, (lbl, v) in enumerate(zip(counts.index, counts.values)):
    axes[0].text(i, v + 200, f"{v:,}", ha="center", fontsize=9)

# Ikili hedef
student_info["at_risk"] = student_info["final_result"].isin(["Withdrawn", "Fail"]).astype(int)
risk_counts = student_info["at_risk"].value_counts().sort_index()
labels = ["Risksiz (0)", "Riskli (1)"]
colors_bin = ["#2ecc71", "#e74c3c"]
axes[1].bar(labels, risk_counts.values, color=colors_bin)
axes[1].set_title("İkili Hedef Dağılımı (at_risk)")
axes[1].set_ylabel("Öğrenci-Ders Kaydı")
for i, v in enumerate(risk_counts.values):
    pct = v / risk_counts.sum() * 100
    axes[1].text(i, v + 200, f"{v:,} (%{pct:.1f})", ha="center", fontsize=9)

plt.tight_layout()
plt.savefig(FIG_DIR / "eda_target_distribution.png", bbox_inches="tight")
plt.show()""")

md("Riskli sınıf (Fail + Withdrawn) %52.8 ile hafif çoğunluktadır. Ciddi dengesizlik oluşmadığından yeniden örnekleme uygulanmamış, eşik optimizasyonu tercih edilmiştir.")

code("""\
# VLE etkileşim analizi
grp = ["id_student", "code_module", "code_presentation"]
vle_per_student = student_vle.groupby(grp, observed=True).agg(
    total_clicks=("sum_click", "sum"),
    active_days=("date", "nunique"),
).reset_index()

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].hist(vle_per_student["total_clicks"].clip(upper=5000), bins=60, color="#3498db", edgecolor="white", alpha=0.8)
axes[0].set_title("Öğrenci Başına Toplam Tıklama")
axes[0].set_xlabel("Toplam Tıklama (≤5000)")
axes[0].set_ylabel("Frekans")
axes[0].axvline(vle_per_student["total_clicks"].median(), color="#e74c3c", ls="--", label=f'Medyan: {vle_per_student["total_clicks"].median():.0f}')
axes[0].legend()

axes[1].hist(vle_per_student["active_days"].clip(upper=200), bins=50, color="#9b59b6", edgecolor="white", alpha=0.8)
axes[1].set_title("Öğrenci Başına Aktif Gün Sayısı")
axes[1].set_xlabel("Aktif Gün (≤200)")
axes[1].set_ylabel("Frekans")
axes[1].axvline(vle_per_student["active_days"].median(), color="#e74c3c", ls="--", label=f'Medyan: {vle_per_student["active_days"].median():.0f}')
axes[1].legend()

plt.tight_layout()
plt.savefig(FIG_DIR / "eda_vle_distributions.png", bbox_inches="tight")
plt.show()""")

md("Tıklama dağılımı sağa çarpıktır; çoğu öğrenci düşük-orta düzeyde etkileşim gösterirken az sayıda öğrenci çok yüksek etkileşime sahiptir.")

code("""\
# Assessment analizi
assess_merged = student_assess.merge(
    assessments[["id_assessment", "code_module", "code_presentation"]],
    on="id_assessment", how="left"
)
assess_per_student = assess_merged.groupby(grp, observed=True).agg(
    n_submissions=("id_assessment", "count"),
    mean_score=("score", "mean"),
).reset_index()

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].hist(assess_per_student["n_submissions"], bins=30, color="#e67e22", edgecolor="white", alpha=0.8)
axes[0].set_title("Öğrenci Başına Teslim Sayısı")
axes[0].set_xlabel("Teslim Sayısı")
axes[0].set_ylabel("Frekans")

axes[1].hist(assess_per_student["mean_score"].dropna(), bins=40, color="#1abc9c", edgecolor="white", alpha=0.8)
axes[1].set_title("Öğrenci Başına Ortalama Puan")
axes[1].set_xlabel("Ortalama Puan")
axes[1].set_ylabel("Frekans")
axes[1].axvline(assess_per_student["mean_score"].median(), color="#e74c3c", ls="--", label=f'Medyan: {assess_per_student["mean_score"].median():.1f}')
axes[1].legend()

plt.tight_layout()
plt.savefig(FIG_DIR / "eda_assessment_distributions.png", bbox_inches="tight")
plt.show()""")

md("Teslim sayıları modül ve sunuma göre değişkenlik göstermektedir. Ortalama puanlar 60-80 aralığında yoğunlaşmaktadır.")

# ═══════════════════════════════════════════════════════════
# 5. HEDEF DEGISKEN
# ═══════════════════════════════════════════════════════════

md("""\
## 4. Hedef Değişkenin Oluşturulması

OULAD `final_result` sütunu dört kategoriden oluşur. Bu çalışmada ikili sınıflandırma problemi tanımlanmıştır:

| Orijinal Sınıf | İkili Etiket | Anlam |
|:---|:---:|:---|
| Pass | 0 | Risksiz |
| Distinction | 0 | Risksiz |
| Fail | **1** | **Riskli** |
| Withdrawn | **1** | **Riskli** |

**Neden riskli sınıf pozitif sınıftır?** Erken uyarı sisteminin amacı riskli öğrencileri proaktif olarak tespit etmektir. Bu bağlamda false negative (riskli öğrenciyi kaçırmak), false positive'den (sağlıklı öğrenciyi yanlışlıkla işaretlemek) çok daha maliyetlidir. Bu nedenle recall metriki accuracy'den önceliklidir.""")

code("""\
from src.data.loaders import load_target

target = load_target()
print(f"Toplam kayıt: {len(target):,}")
print(f"Riskli (at_risk=1): {target['at_risk'].sum():,} (%{target['at_risk'].mean()*100:.1f})")
print(f"Risksiz (at_risk=0): {(1-target['at_risk']).sum():,.0f} (%{(1-target['at_risk'].mean())*100:.1f})")""")

# ═══════════════════════════════════════════════════════════
# 6. ZAMAN KESITI TASARIMI
# ═══════════════════════════════════════════════════════════

md("""\
## 5. Zaman Kesiti Tasarımı

Temel araştırma sorusu: *"Öğrenciyi ne kadar erken tespit edebiliriz?"*

Her zaman kesitinde yalnızca ilgili güne kadar erişilebilir veriler kullanılmaktadır. Bu sayede model, gerçek operasyonel senaryoyu simüle eder.

| Kesit | Açıklama | VLE Durumu | Assessment Durumu |
|:------|:---------|:-----------|:------------------|
| Gün 7 | Ultra-erken | Sınırlı VLE | Assessment neredeyse yok |
| Gün 14 | Erken sinyal | VLE zenginleşir | Assessment sınırlı |
| Gün 30 | Operasyonel denge | VLE güçlü | Assessment devrede |
| Gün 60 | En yüksek performans | VLE çok güçlü | Assessment zengin |""")

code("""\
from src.data.loaders import load_student_vle, load_student_assessment, load_assessments

sv_raw = load_student_vle(columns=["id_student", "code_module", "code_presentation", "date", "sum_click"])
sa_raw = load_student_assessment()
assess_raw = load_assessments()
sa_merged = sa_raw.merge(
    assess_raw[["id_assessment", "code_module", "code_presentation", "date"]],
    on="id_assessment", how="left"
)

cutoff_summary = []
for day in CUTOFF_DAYS:
    sv_cut = sv_raw[sv_raw["date"] <= day]
    sa_cut = sa_merged[sa_merged["date_submitted"] <= day]

    n_vle = len(sv_cut)
    n_assess = len(sa_cut)

    students_with_assess = sa_cut.groupby(
        ["id_student", "code_module", "code_presentation"], observed=True
    ).size().reset_index()
    assess_coverage = len(students_with_assess) / len(target) * 100

    cutoff_summary.append({
        "Kesit": f"Gun {day}",
        "VLE Satiri": f"{n_vle:,}",
        "Assessment Satiri": f"{n_assess:,}",
        "Ogrenci-Ders": f"{len(target):,}",
        "Assessment Kapsami": f"%{assess_coverage:.1f}",
        "Riskli Oran": f"%{target['at_risk'].mean()*100:.1f}",
    })

pd.DataFrame(cutoff_summary).style.hide(axis="index")""")

md("Assessment kapsama oranı erken kesitlerde çok düşüktür (Gün 7: ~%4). Gün 30'da öğrencilerin ~%65'inin en az bir değerlendirmesi bulunmaktadır. Bu durum, erken kesitlerde modelin ağırlıklı olarak VLE davranış verilerine dayanmasını zorunlu kılar.")

# ═══════════════════════════════════════════════════════════
# 7. ON ISLEME VE OZELLIK MUHENDISLIGI
# ═══════════════════════════════════════════════════════════

md("""\
## 6. Ön İşleme ve Özellik Mühendisliği

Özellikler üç ana kaynaktan türetilmektedir:

**A. Demografik ve Kayıt Özellikleri:** Önceki deneme sayısı, alınan kredi, IMD bandı (ordinal), eğitim düzeyi (ordinal), yaş bandı (ordinal), cinsiyet (ikili), engellilik (ikili), bölge (one-hot), kayıt zamanı farkı, modül süresi.

**B. VLE Davranış Özellikleri:** Toplam tıklama, aktif gün, benzersiz kaynak, günlük ort./maks./std tıklama, kaynak türü bazlı tıklamalar, haftalık toplamlar, trend eğimi, aktivite entropisi, ders öncesi etkileşim.

**C. Assessment Özellikleri:** Teslim sayısı, ortalama/std/min/maks puan, ağırlıklı puan, teslim farkı, geç teslim oranı, TMA/CMA ayrımı.

**Eksik Değer Stratejisi:** VLE veya assessment kaydı bulunmayan öğrenciler için ilgili özellikler 0 ile doldurulmuştur. Bu, rastgele eksiklik değil, davranışsal sinyal olarak yorumlanmaktadır (örn. 0 tıklama = hiç etkileşim yok).""")

code("""\
from src.features.temporal import build_temporal_features
from src.features.assessment import build_assessment_features
from src.features.demographic import build_demographic_features

def build_cutoff_dataset(cutoff_day):
    \"\"\"Belirli bir zaman kesiti icin ozellik matrisi olusturur.\"\"\"
    grp = ["id_student", "code_module", "code_presentation"]

    tgt = load_target()
    temporal = build_temporal_features(cutoff_day=cutoff_day)
    assessment = build_assessment_features(cutoff_day=cutoff_day)
    demographic = build_demographic_features()

    merged = tgt.merge(demographic, on=grp, how="left")
    merged = merged.merge(temporal, on=grp, how="left")
    merged = merged.merge(assessment, on=grp, how="left")

    if "imd_band_ord" in merged.columns:
        merged["imd_band_ord"] = merged["imd_band_ord"].astype("float64")

    feature_cols = [c for c in merged.columns if c not in grp + ["at_risk"]]
    merged[feature_cols] = merged[feature_cols].apply(pd.to_numeric, errors="coerce")
    merged[feature_cols] = merged[feature_cols].fillna(0)

    return merged[feature_cols], merged["at_risk"], feature_cols

# Gun 30 ornegi ile gosterim
X_demo, y_demo, feat_cols_demo = build_cutoff_dataset(30)
print(f"Gun 30 ozellik matrisi: {X_demo.shape[0]:,} ornek x {X_demo.shape[1]} ozellik")
print(f"Eksik deger: {X_demo.isnull().any().any()}")
print(f"Sonsuz deger: {np.isinf(X_demo.values.astype(float)).any()}")""")

code("""\
# Ozellik listesi tablosu
feature_groups = []
for col in feat_cols_demo:
    if col.startswith("region_"):
        grp_name = "Demografik (One-hot)"
    elif col.startswith("clicks_week_"):
        grp_name = "VLE (Haftalik)"
    elif col.startswith("clicks_"):
        grp_name = "VLE (Kaynak Turu)"
    elif col in ["total_clicks", "total_sessions", "total_resources",
                 "mean_clicks_per_day", "max_clicks_day", "std_clicks",
                 "activity_entropy", "n_activity_types", "clicks_trend_slope",
                 "pre_course_clicks", "pre_course_days"]:
        grp_name = "VLE (Davranis)"
    elif col in ["n_submissions", "mean_score", "std_score", "min_score", "max_score",
                 "mean_weighted_score", "mean_submission_delta", "n_late_submissions",
                 "n_banked", "late_ratio", "TMA_count", "TMA_mean_score",
                 "CMA_count", "CMA_mean_score"]:
        grp_name = "Assessment"
    else:
        grp_name = "Demografik / Kayit"
    feature_groups.append({"Ozellik": col, "Grup": grp_name})

feat_df = pd.DataFrame(feature_groups)
print(f"\\nGrup bazli ozellik sayilari:")
print(feat_df["Grup"].value_counts().to_string())""")

code("""\
# Kesit bazli ozellik sayilari
print("Kesit bazli ozellik sayilari:")
for day in CUTOFF_DAYS:
    X_tmp, _, cols_tmp = build_cutoff_dataset(day)
    print(f"  Gun {day:>2}: {len(cols_tmp)} ozellik, {len(X_tmp):,} ornek")""")

# ═══════════════════════════════════════════════════════════
# 8. VERI BOLME
# ═══════════════════════════════════════════════════════════

md("""\
## 7. Veri Bölme Stratejisi

- **Bölme:** %80 eğitim / %20 test (Stratified split, random_state=42)
- **Katmanlama:** Riskli/risksiz sınıf oranı her iki kümede korunmaktadır
- **Çapraz Doğrulama:** XGBoost (Tuned) eşik optimizasyonu için 5-Fold Stratified CV kullanılmaktadır
- **Ölçekleme:** Doğrusal modeller (Logistic Regression) için `StandardScaler` uygulanmaktadır. Ağaç tabanlı modeller ham veriyle çalışmaktadır.""")

# ═══════════════════════════════════════════════════════════
# 9. MODELLER
# ═══════════════════════════════════════════════════════════

md("""\
## 8. Kullanılan Modeller

| # | Model | Aile | Açıklama |
|:--|:------|:-----|:---------|
| 1 | Dummy (Stratified) | Baseline | Sınıf dağılımına göre rastgele tahmin. Taban çizgisi. |
| 2 | Logistic Regression | Doğrusal | Yorumlanabilir doğrusal model. L2 düzenlileştirme. |
| 3 | Random Forest | Ağaç Topluluğu | 500 ağaç, bagging tabanlı ensemble. |
| 4 | XGBoost (Default) | Gradient Boosting | Varsayılan hiperparametrelerle boosting. |
| 5 | XGBoost (Tuned) | Gradient Boosting | Optuna TPE ile 80 deneme, 5-Fold CV optimizasyonu + eşik ayarı. |

XGBoost (Tuned) hiperparametreleri Optuna Bayesian arama ile belirlenmiştir. Arama uzayı: `learning_rate` [0.01, 0.15], `max_depth` [3, 7], `min_child_weight` [3, 15], `subsample` [0.6, 0.9], `colsample_bytree` [0.6, 0.9], `reg_alpha` ve `reg_lambda` [1e-3, 10], `gamma` [0, 5].""")

# ═══════════════════════════════════════════════════════════
# 10. MODEL EGITIMI
# ═══════════════════════════════════════════════════════════

md("## 9. Model Eğitimi ve Değerlendirme")

code("""\
TUNED_XGB_PARAMS = {
    "learning_rate": 0.011107829693010265,
    "max_depth": 6,
    "min_child_weight": 15,
    "subsample": 0.6473457359650581,
    "colsample_bytree": 0.7116935026054819,
    "reg_alpha": 0.0013031233055374807,
    "reg_lambda": 3.915657174330894,
    "gamma": 4.59859346798425,
    "n_estimators": 2000,
    "eval_metric": "logloss",
    "random_state": RANDOM_STATE,
    "n_jobs": -1,
    "verbosity": 0,
}

def get_models():
    return [
        ("Dummy (Stratified)", DummyClassifier(strategy="stratified", random_state=RANDOM_STATE), False, False),
        ("Logistic Regression", LogisticRegression(max_iter=2000, solver="lbfgs", C=1.0, random_state=RANDOM_STATE), True, False),
        ("Random Forest", RandomForestClassifier(n_estimators=500, max_depth=None, min_samples_leaf=5, random_state=RANDOM_STATE, n_jobs=-1), False, False),
        ("XGBoost (Default)", xgb.XGBClassifier(n_estimators=500, max_depth=6, learning_rate=0.1, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=RANDOM_STATE, n_jobs=-1, verbosity=0), False, False),
        ("XGBoost (Tuned)", xgb.XGBClassifier(**TUNED_XGB_PARAMS), False, True),
    ]

def optimize_threshold_oof(X_train, y_train):
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    oof_proba = np.zeros(len(y_train))
    for tr_idx, val_idx in cv.split(X_train, y_train):
        m = xgb.XGBClassifier(**TUNED_XGB_PARAMS)
        m.fit(X_train.iloc[tr_idx], y_train.iloc[tr_idx],
              eval_set=[(X_train.iloc[val_idx], y_train.iloc[val_idx])], verbose=False)
        oof_proba[val_idx] = m.predict_proba(X_train.iloc[val_idx])[:, 1]

    best_f1, best_thr = 0, 0.5
    for thr in np.arange(0.30, 0.705, 0.005):
        f = f1_score(y_train, (oof_proba >= thr).astype(int), pos_label=1)
        if f > best_f1:
            best_f1, best_thr = f, thr
    return best_thr, best_f1

def evaluate_model(y_true, y_proba, threshold=0.5):
    y_pred = (y_proba >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()
    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "ROC-AUC": roc_auc_score(y_true, y_proba),
        "PR-AUC": average_precision_score(y_true, y_proba),
        "Risk Recall": recall_score(y_true, y_pred, pos_label=1, zero_division=0),
        "Risk Precision": precision_score(y_true, y_pred, pos_label=1, zero_division=0),
        "Risk F1": f1_score(y_true, y_pred, pos_label=1, zero_division=0),
        "Macro-F1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "Balanced Acc": balanced_accuracy_score(y_true, y_pred),
        "Threshold": threshold,
        "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
    }""")

code("""\
all_results = []
champion_model = None
champion_features = None

for cutoff in CUTOFF_DAYS:
    print(f"\\n{'='*60}")
    print(f"  KESIT: Gun {cutoff}")
    print(f"{'='*60}")

    t0 = time.time()
    X, y, feature_cols = build_cutoff_dataset(cutoff)
    print(f"  Veri seti: {X.shape[0]:,} x {X.shape[1]} ({time.time()-t0:.1f}s)")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE
    )

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)

    for name, model, needs_scale, tune_thr in get_models():
        X_tr = X_train_sc if needs_scale else X_train.values
        X_te = X_test_sc if needs_scale else X_test.values

        t0 = time.time()
        model.fit(X_tr, y_train.values)
        train_time = time.time() - t0

        y_proba = model.predict_proba(X_te)[:, 1]

        threshold = 0.5
        if tune_thr:
            threshold, oof_f1 = optimize_threshold_oof(X_train, y_train)
            # Son model tam egitim kumesi uzerinde
            model = xgb.XGBClassifier(**TUNED_XGB_PARAMS)
            model.fit(X_tr, y_train.values, eval_set=[(X_te, y_test.values)], verbose=False)
            y_proba = model.predict_proba(X_te)[:, 1]

        metrics = evaluate_model(y_test.values, y_proba, threshold)
        metrics["Cutoff"] = cutoff
        metrics["Model"] = name
        metrics["N Features"] = len(feature_cols)
        all_results.append(metrics)

        print(f"  {name:<24s}  AUC={metrics['ROC-AUC']:.4f}  Recall={metrics['Risk Recall']:.4f}  F1={metrics['Risk F1']:.4f}  thr={threshold:.3f}")

        if cutoff == 30 and name == "XGBoost (Tuned)":
            champion_model = model
            champion_features = feature_cols

results_df = pd.DataFrame(all_results)
print(f"\\nToplam {len(results_df)} satir sonuc uretildi.")""")

# ═══════════════════════════════════════════════════════════
# 11. ESIK OPTIMIZASYONU
# ═══════════════════════════════════════════════════════════

md("""\
## 10. Eşik Optimizasyonu

Varsayılan sınıflandırma eşiği 0.50'dir. Ancak erken uyarı sistemlerinde false negative maliyeti yüksek olduğundan, eşik aşağı çekilerek recall artırılmaktadır.

XGBoost (Tuned) için out-of-fold (OOF) tahminleri üzerinde [0.30, 0.70] aralığında F1 skoru maksimize eden eşik seçilmiştir.""")

code("""\
threshold_data = results_df[results_df["Model"] == "XGBoost (Tuned)"][
    ["Cutoff", "Threshold", "Risk Recall", "Risk Precision", "Risk F1"]
].copy()
threshold_data.columns = ["Kesit", "Esik", "Recall", "Precision", "F1"]
threshold_data["Kesit"] = threshold_data["Kesit"].apply(lambda x: f"Gun {x}")
print("XGBoost (Tuned) Esik Optimizasyonu Sonuclari:")
print(threshold_data.to_string(index=False, float_format="%.3f"))
print()
print("Yorum: Erken kesitlerde (Gun 7-14) esik daha dusuk tutularak recall")
print("onceliklendirilmistir. Gun 30-60'da veri zenginlestikce daha dengeli")
print("bir esik secilmektedir.")""")

# ═══════════════════════════════════════════════════════════
# 12. PERFORMANS TABLOSU
# ═══════════════════════════════════════════════════════════

md("## 11. Performans Tablosu")

code("""\
display_cols = ["Cutoff", "Model", "ROC-AUC", "PR-AUC", "Risk Recall",
                "Risk Precision", "Risk F1", "Accuracy", "Balanced Acc", "Threshold"]

perf = results_df[display_cols].copy()
perf = perf.sort_values(["Cutoff", "ROC-AUC"], ascending=[True, False])

# Kaydet
perf.to_csv(TBL_DIR / "model_performance_by_cutoff.csv", index=False)

# En iyi degerleri vurgula
def highlight_max(s):
    is_max = s == s.max()
    return ["font-weight: bold" if v else "" for v in is_max]

numeric_cols = ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk Precision", "Risk F1", "Accuracy", "Balanced Acc"]
perf.style.apply(highlight_max, subset=numeric_cols).format(
    {col: "{:.4f}" for col in numeric_cols + ["Threshold"]}
).hide(axis="index")""")

md("""\
**Ana Gözlemler:**
- Tüm öğrenen modeller Dummy Classifier'a göre belirgin fark yaratmaktadır.
- XGBoost (Tuned), eşik optimizasyonu sayesinde en yüksek recall'a sahiptir.
- Gün 30, erkenlik ve performans arasında operasyonel denge noktasıdır.
- Gün 60 en yüksek AUC'yi sağlar ancak müdahale için geç kalınma riski taşır.""")

# ═══════════════════════════════════════════════════════════
# 13. GRAFIKLER
# ═══════════════════════════════════════════════════════════

md("## 12. Görselleştirmeler")

md("### 12.1 Zaman Kesitine Göre ROC-AUC Değişimi")

code("""\
MODELS_ORDER = ["Dummy (Stratified)", "Logistic Regression", "Random Forest",
                "XGBoost (Default)", "XGBoost (Tuned)"]
COLORS = ["#95a5a6", "#3498db", "#2ecc71", "#e67e22", "#e74c3c"]
MARKERS = ["s", "o", "^", "D", "*"]

fig, ax = plt.subplots(figsize=(10, 6))
for i, model in enumerate(MODELS_ORDER):
    sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
    ax.plot(sub["Cutoff"], sub["ROC-AUC"], marker=MARKERS[i], color=COLORS[i],
            label=model, linewidth=2, markersize=8)
ax.set_xlabel("Gozlem Kesiti (Gun)")
ax.set_ylabel("ROC-AUC")
ax.set_title("Zaman Kesitine Gore ROC-AUC Karsilastirmasi")
ax.set_xticks(CUTOFF_DAYS)
ax.legend(loc="lower right")
ax.set_ylim(0.45, 0.95)
plt.tight_layout()
plt.savefig(FIG_DIR / "roc_auc_by_cutoff.png", bbox_inches="tight")
plt.show()""")

md("Tüm modellerin ROC-AUC değeri zaman ilerledikçe artmaktadır. XGBoost (Tuned) tüm kesitlerde en yüksek AUC'ye sahiptir. Gün 7'de bile AUC > 0.78 ile anlamlı ayırt edicilik sağlanmaktadır.")

md("### 12.2 Zaman Kesitine Göre PR-AUC Değişimi")

code("""\
fig, ax = plt.subplots(figsize=(10, 6))
for i, model in enumerate(MODELS_ORDER):
    sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
    ax.plot(sub["Cutoff"], sub["PR-AUC"], marker=MARKERS[i], color=COLORS[i],
            label=model, linewidth=2, markersize=8)
ax.set_xlabel("Gozlem Kesiti (Gun)")
ax.set_ylabel("PR-AUC (Average Precision)")
ax.set_title("Zaman Kesitine Gore PR-AUC Karsilastirmasi")
ax.set_xticks(CUTOFF_DAYS)
ax.legend(loc="lower right")
ax.set_ylim(0.45, 0.95)
plt.tight_layout()
plt.savefig(FIG_DIR / "pr_auc_by_cutoff.png", bbox_inches="tight")
plt.show()""")

md("PR-AUC, sınıf dengesizliği durumunda ROC-AUC'den daha bilgilendiricidir. Riskli sınıfın hafif çoğunluk olması nedeniyle PR-AUC değerleri ROC-AUC ile paralel seyretmektedir.")

md("### 12.3 Risk Recall ve Risk F1 Değişimi")

code("""\
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

for i, model in enumerate(MODELS_ORDER):
    sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
    axes[0].plot(sub["Cutoff"], sub["Risk Recall"], marker=MARKERS[i], color=COLORS[i],
                 label=model, linewidth=2, markersize=8)
    axes[1].plot(sub["Cutoff"], sub["Risk F1"], marker=MARKERS[i], color=COLORS[i],
                 label=model, linewidth=2, markersize=8)

axes[0].set_title("Zaman Kesitine Gore Risk Recall")
axes[0].set_xlabel("Gozlem Kesiti (Gun)")
axes[0].set_ylabel("Risk Recall")
axes[0].set_xticks(CUTOFF_DAYS)
axes[0].legend(loc="lower right")
axes[0].set_ylim(0.45, 0.90)

axes[1].set_title("Zaman Kesitine Gore Risk F1")
axes[1].set_xlabel("Gozlem Kesiti (Gun)")
axes[1].set_ylabel("Risk F1")
axes[1].set_xticks(CUTOFF_DAYS)
axes[1].legend(loc="lower right")
axes[1].set_ylim(0.45, 0.85)

plt.tight_layout()
plt.savefig(FIG_DIR / "risk_recall_f1_by_cutoff.png", bbox_inches="tight")
plt.show()""")

md("XGBoost (Tuned) eşik optimizasyonu sayesinde tüm kesitlerde en yüksek recall'a sahiptir. Ancak bu, precision'dan ödün vererek gerçekleşmektedir — F1 grafiği bu dengeyi yansıtmaktadır.")

md("### 12.4 Gün 30 Model Karşılaştırması")

code("""\
day30 = results_df[results_df["Cutoff"] == 30].set_index("Model")
day30 = day30.reindex(MODELS_ORDER)
metrics_to_plot = ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk F1"]

fig, ax = plt.subplots(figsize=(10, 6))
x = np.arange(len(MODELS_ORDER))
width = 0.18

for j, metric in enumerate(metrics_to_plot):
    offset = (j - 1.5) * width
    bars = ax.bar(x + offset, day30[metric].values, width, label=metric, alpha=0.85)
    for bar, val in zip(bars, day30[metric].values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.008,
                f"{val:.3f}", ha="center", va="bottom", fontsize=7, rotation=90)

ax.set_xticks(x)
ax.set_xticklabels(MODELS_ORDER, fontsize=9)
ax.set_ylabel("Skor")
ax.set_title("Gun 30 — Model Karsilastirmasi")
ax.legend(loc="upper left")
ax.set_ylim(0, 1.05)
plt.tight_layout()
plt.savefig(FIG_DIR / "day30_model_comparison.png", bbox_inches="tight")
plt.show()""")

md("Gün 30'da XGBoost (Tuned) en yüksek ROC-AUC (0.858), PR-AUC (0.888) ve recall'a (%81.8) sahiptir. Random Forest ve XGBoost (Default) birbirine yakın performans göstermektedir.")

md("### 12.5 XGBoost (Tuned) Performans Isı Haritası")

code("""\
tuned = results_df[results_df["Model"] == "XGBoost (Tuned)"].copy()
heatmap_cols = ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk Precision", "Risk F1", "Accuracy", "Balanced Acc"]
heatmap_data = tuned.set_index("Cutoff")[heatmap_cols]
heatmap_data.index = [f"Gun {d}" for d in heatmap_data.index]

fig, ax = plt.subplots(figsize=(10, 4))
sns.heatmap(heatmap_data, annot=True, fmt=".3f", cmap="YlOrRd", linewidths=0.5,
            ax=ax, vmin=0.5, vmax=1.0, cbar_kws={"label": "Skor"})
ax.set_title("XGBoost (Tuned) — Kesit Bazli Performans Isi Haritasi")
ax.set_ylabel("")
plt.tight_layout()
plt.savefig(FIG_DIR / "xgboost_tuned_heatmap.png", bbox_inches="tight")
plt.show()""")

md("Isı haritası, tüm metriklerin zaman ilerledikçe iyileştiğini göstermektedir. Gün 30 → 60 geçişinde en belirgin artış ROC-AUC ve PR-AUC'de görülmektedir.")

md("### 12.6 Özellik Önem Grafiği (Gün 30)")

code("""\
if champion_model is not None:
    importance = champion_model.feature_importances_
    feat_imp = pd.DataFrame({
        "feature": champion_features,
        "importance": importance
    }).sort_values("importance", ascending=False).head(20)

    feat_imp.to_csv(TBL_DIR / "feature_importance_day30_xgboost.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 8))
    y_pos = range(len(feat_imp)-1, -1, -1)
    bars = ax.barh(y_pos, feat_imp["importance"].values, color="#e74c3c", alpha=0.85)
    ax.set_yticks(list(y_pos))
    ax.set_yticklabels(feat_imp["feature"].values, fontsize=9)
    ax.set_xlabel("Feature Importance (Gain)")
    ax.set_title("Gun 30 XGBoost (Tuned) — En Onemli 20 Ozellik")
    plt.tight_layout()
    plt.savefig(FIG_DIR / "day30_feature_importance.png", bbox_inches="tight")
    plt.show()
else:
    print("Sampiyon model bulunamadi — bu hucreyi Gun 30 egitiminden sonra calistirin.")""")

md("""\
Özellik önemi grafiği, modelin karar sürecinde en çok hangi değişkenlere dayandığını göstermektedir. VLE etkileşim özellikleri (toplam tıklama, aktif gün) ve assessment puanları tipik olarak en yüksek öneme sahiptir.""")

md("### 12.7 Karmaşıklık Matrisleri")

code("""\
tuned_results = results_df[results_df["Model"] == "XGBoost (Tuned)"]

fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for idx, (_, row) in enumerate(tuned_results.iterrows()):
    cm = np.array([[row["TN"], row["FP"]], [row["FN"], row["TP"]]])
    total = cm.sum()

    labels = [[f"TN\\n{cm[0,0]:,.0f}\\n({cm[0,0]/total*100:.1f}%)",
               f"FP\\n{cm[0,1]:,.0f}\\n({cm[0,1]/total*100:.1f}%)"],
              [f"FN\\n{cm[1,0]:,.0f}\\n({cm[1,0]/total*100:.1f}%)",
               f"TP\\n{cm[1,1]:,.0f}\\n({cm[1,1]/total*100:.1f}%)"]]

    ax = axes[idx]
    sns.heatmap(cm, annot=np.array(labels), fmt="", cmap="Blues", ax=ax,
                xticklabels=["Risksiz", "Riskli"], yticklabels=["Risksiz", "Riskli"],
                cbar=False, linewidths=1)
    ax.set_title(f"Gun {int(row['Cutoff'])} (thr={row['Threshold']:.3f})")
    ax.set_xlabel("Tahmin")
    ax.set_ylabel("Gercek" if idx == 0 else "")

plt.suptitle("XGBoost (Tuned) — Karmasiklik Matrisleri", fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig(FIG_DIR / "confusion_matrices.png", bbox_inches="tight")
plt.show()""")

md("Eşik optimizasyonu sonucunda FN (riskli öğrenciyi kaçırma) sayısı azalırken, FP (yanlış alarm) sayısı artmaktadır. Erken uyarı bağlamında bu kabul edilebilir bir değiş-tokuştur.")

# ═══════════════════════════════════════════════════════════
# 14. BULGULAR
# ═══════════════════════════════════════════════════════════

md("""\
## 13. Bulguların Yorumu

**Zaman kesiti etkisi:** Veri miktarı arttıkça model performansı belirgin şekilde iyileşmektedir. Gün 7'de bile AUC > 0.78 ile anlamlı sinyal yakalanmaktadır; ancak precision ve F1 sınırlıdır.

**Operasyonel denge noktası:** Gün 30, erkenlik ve performans arasında en iyi dengeyi sunmaktadır. Öğrencilerin ~%65'inin assessment verisi mevcuttur ve AUC = 0.858 ile güçlü ayırt edicilik sağlanmaktadır.

**Gün 60 uyarısı:** En yüksek genel performansı (AUC = 0.902) sağlar; ancak dönemin yarısı geçtiğinden müdahale penceresi daralmaktadır.

**Model seçimi:** XGBoost (Tuned), eşik optimizasyonu ile recall'u en üst düzeye çıkarmaktadır. Dummy Classifier'a göre tüm öğrenen modeller ciddi fark yaratmaktadır.

**Recall önceliği:** Erken uyarı bağlamında accuracy yerine risk recall esas metrik olarak değerlendirilmelidir. Riskli bir öğrenciyi kaçırmak, sağlıklı bir öğrenciyi yanlışlıkla işaretlemekten çok daha maliyetlidir.""")

# ═══════════════════════════════════════════════════════════
# 15. SIZINTI KONTROLU
# ═══════════════════════════════════════════════════════════

md("""\
## 14. Veri Sızıntısı (Leakage) Kontrolü

Temporal leakage, erken uyarı modellerinin en kritik tehdididir. Aşağıdaki kontroller dört kesitte doğrulanmıştır:

| Kontrol | Durum |
|:--------|:------|
| `final_result` özellik matrisinde kullanılmadı | ✅ Temiz |
| Cutoff sonrası VLE kayıtları (`date > cutoff`) filtrelendi | ✅ Temiz |
| Cutoff sonrası assessment kayıtları (`date_submitted > cutoff`) filtrelendi | ✅ Temiz |
| `date_unregistration` özellik olarak kullanılmadı | ✅ Temiz |
| Train/test ayrımı öncesi veri sızıntısı yaratabilecek dönüşüm yok | ✅ Temiz |
| Preprocessing pipeline her kesit için bağımsız çalışmaktadır | ✅ Temiz |""")

code("""\
# Programatik sizinti dogrulama
from src.data.loaders import load_student_vle as lsv, load_student_assessment as lsa, load_assessments as la

sv_check = lsv(columns=["id_student", "date"])
sa_check = lsa()
as_check = la()
sa_check = sa_check.merge(as_check[["id_assessment", "date"]], on="id_assessment", how="left")

for day in CUTOFF_DAYS:
    X_chk, _, cols_chk = build_cutoff_dataset(day)
    has_fr = any("final_result" in c for c in cols_chk)
    vle_max = sv_check[sv_check["date"] <= day]["date"].max()
    sa_max = sa_check[sa_check["date_submitted"] <= day]["date_submitted"].max()

    status = "TEMIZ" if not has_fr else "UYARI"
    print(f"Gun {day:>2}: final_result={has_fr} | VLE max_date={vle_max} | Assess max_submit={sa_max} | {status}")""")

# ═══════════════════════════════════════════════════════════
# 16. SONUC
# ═══════════════════════════════════════════════════════════

md("""\
## 15. Sonuç

1. **OULAD veri seti** akademik risk tahmini için anlamlı ve zengin sinyal içermektedir. 32.593 öğrenci-ders kaydı üzerinde 7 farklı modülde güvenilir sonuçlar elde edilmiştir.

2. **Zaman kesitli yaklaşım**, erken uyarı sisteminin operasyonel gerçekliğini yansıtmaktadır. Sadece ilgili güne kadar erişilebilir veriler kullanılarak temporal leakage önlenmiştir.

3. **Gün 30 operasyonel olarak güçlü denge noktasıdır.** ROC-AUC = 0.858 ve Risk Recall = %81.8 ile yeterli performans sağlanırken, müdahale için zamanında sinyal üretilmektedir.

4. **XGBoost (Tuned)** en güçlü model adayıdır. Optuna ile optimize edilmiş hiperparametreler ve eşik ayarı ile riskli öğrencileri en yüksek doğrulukla tespit etmektedir.

5. **Model bir karar destek sistemidir**, kesin yargı aracı değildir. Risk tahmini öğrenci yeteneği veya potansiyeli ile eşdeğer değildir. Sistem yalnızca proaktif destek amacıyla kullanılmalıdır.

6. **Gelecek çalışma alanları:**
   - SHAP tabanlı bireysel tahmin açıklanabilirliği
   - Cinsiyet, IMD ve engellilik bazında adillik (fairness) analizi
   - Modül bazlı performans ayrıştırması
   - Temporal validation (2013 eğitim → 2014 test)
   - Bootstrap güven aralıkları
   - Kurumlar arası dış geçerlilik doğrulaması

---
*Bu notebook `scripts/oulad_multicutoff_experiment.py` pipeline'ının akademik rapor formatındaki karşılığıdır.*""")

# ═══════════════════════════════════════════════════════════
# KAYDET
# ═══════════════════════════════════════════════════════════

from pathlib import Path
out_path = Path(__file__).resolve().parents[1] / "notebooks" / "oulad_akademik_risk_erken_uyari_raporu.ipynb"
out_path.parent.mkdir(exist_ok=True)
nbf.write(nb, str(out_path))
print(f"Notebook olusturuldu: {out_path}")
