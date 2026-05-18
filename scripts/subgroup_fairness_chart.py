"""
Subgroup Fairness Analysis — Age & Gender
==========================================
Loads the Day-30 XGBoost model and evaluates performance
across age groups and genders on the test set.
Outputs: outputs/figures/subgroup_fairness_analysis.png
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, recall_score, precision_score, f1_score, roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.loaders import load_student_info, load_target
from src.features.temporal import build_temporal_features
from src.features.assessment import build_assessment_features
from src.features.demographic import build_demographic_features

CUTOFF_DAY = 30
RANDOM_STATE = 42
THRESHOLD = 0.41

# ── 1. Build dataset with demographic labels preserved ──

grp = ["id_student", "code_module", "code_presentation"]

target = load_target()
si = load_student_info()
temporal = build_temporal_features(cutoff_day=CUTOFF_DAY)
assessment = build_assessment_features(cutoff_day=CUTOFF_DAY)
demographic = build_demographic_features()

merged = target.merge(demographic, on=grp, how="left")
merged = merged.merge(temporal, on=grp, how="left")
merged = merged.merge(assessment, on=grp, how="left")

# Attach raw demographic labels for grouping
labels = si[grp + ["gender", "age_band"]].copy()
merged = merged.merge(labels, on=grp, how="left")

if "imd_band_ord" in merged.columns:
    merged["imd_band_ord"] = merged["imd_band_ord"].astype("float64")

feature_cols = [c for c in merged.columns if c not in grp + ["at_risk", "gender", "age_band"]]
merged[feature_cols] = merged[feature_cols].apply(pd.to_numeric, errors="coerce").fillna(0)

X = merged[feature_cols]
y = merged["at_risk"]
meta = merged[["gender", "age_band"]].copy()

# ── 2. Train/test split (same seed as experiment) ──

X_train, X_test, y_train, y_test, meta_train, meta_test = train_test_split(
    X, y, meta, test_size=0.20, random_state=RANDOM_STATE, stratify=y,
)

# ── 3. Load saved model ──

model = joblib.load(PROJECT_ROOT / "models" / "oulad_xgboost_day30.pkl")
y_proba = model.predict_proba(X_test)[:, 1]
y_pred = (y_proba >= THRESHOLD).astype(int)

# ── 4. Compute subgroup metrics ──

def subgroup_metrics(mask, y_true, y_p, y_prob):
    yt = y_true.values[mask]
    yp = y_p[mask]
    yprob = y_prob[mask]
    n = mask.sum()
    if n < 20:
        return None
    return {
        "n": int(n),
        "accuracy": accuracy_score(yt, yp),
        "recall": recall_score(yt, yp, zero_division=0),
        "precision": precision_score(yt, yp, zero_division=0),
        "f1": f1_score(yt, yp, zero_division=0),
        "roc_auc": roc_auc_score(yt, yprob) if len(np.unique(yt)) > 1 else np.nan,
    }


gender_map = {"M": "Erkek", "F": "Kadın"}
age_map = {"0-35": "0-35 Yaş", "35-55": "35-55 Yaş", "55<=": "55+ Yaş"}

results = []

# Gender subgroups
for raw, label in gender_map.items():
    mask = (meta_test["gender"] == raw).values
    m = subgroup_metrics(mask, y_test, y_pred, y_proba)
    if m:
        m["group"] = label
        m["category"] = "Cinsiyet"
        results.append(m)

# Age subgroups
for raw, label in age_map.items():
    mask = (meta_test["age_band"] == raw).values
    m = subgroup_metrics(mask, y_test, y_pred, y_proba)
    if m:
        m["group"] = label
        m["category"] = "Yaş Grubu"
        results.append(m)

# Gender × Age cross
for g_raw, g_label in gender_map.items():
    for a_raw, a_label in age_map.items():
        mask = ((meta_test["gender"] == g_raw) & (meta_test["age_band"] == a_raw)).values
        m = subgroup_metrics(mask, y_test, y_pred, y_proba)
        if m:
            m["group"] = f"{g_label}\n{a_label}"
            m["category"] = "Cinsiyet × Yaş"
            results.append(m)

# Overall
m_all = subgroup_metrics(np.ones(len(y_test), dtype=bool), y_test, y_pred, y_proba)
m_all["group"] = "Genel"
m_all["category"] = "Genel"
results.append(m_all)

df = pd.DataFrame(results)
print(df[["category", "group", "n", "accuracy", "recall", "f1", "roc_auc"]].to_string(index=False))

# ── 5. Visualization ──

fig, axes = plt.subplots(2, 2, figsize=(20, 14),
                         gridspec_kw={"hspace": 0.35, "wspace": 0.25})
fig.suptitle(
    "Yaş Grubu ve Cinsiyet Bazında Model Performansı\nXGBoost Tuned — Gün 30 Kesiti (θ = 0.41)",
    fontsize=16, fontweight="bold", y=0.97, color="white",
)
fig.patch.set_facecolor("#0f0f14")

metrics_to_plot = [
    ("accuracy", "Accuracy (Doğruluk)", "#60a5fa"),
    ("recall", "At-Risk Recall", "#f87171"),
    ("f1", "At-Risk F1", "#a78bfa"),
    ("roc_auc", "ROC-AUC", "#34d399"),
]

# Clean cross-group labels (no newlines)
df["group_clean"] = df["group"].str.replace("\n", " / ")

for ax, (metric_key, metric_label, base_color) in zip(axes.flat, metrics_to_plot):
    ax.set_facecolor("#1a1a24")
    ax.tick_params(colors="#a0a0b0", labelsize=7.5)
    ax.spines["bottom"].set_color("#333")
    ax.spines["left"].set_color("#333")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    df_gender = df[df["category"] == "Cinsiyet"]
    df_age = df[df["category"] == "Yaş Grubu"]
    df_cross = df[df["category"] == "Cinsiyet × Yaş"]
    df_overall = df[df["category"] == "Genel"]

    all_groups = (
        list(df_gender["group_clean"]) + [""] +
        list(df_age["group_clean"]) + [""] +
        list(df_cross["group_clean"]) + [""] +
        list(df_overall["group_clean"])
    )
    all_vals = (
        list(df_gender[metric_key]) + [np.nan] +
        list(df_age[metric_key]) + [np.nan] +
        list(df_cross[metric_key]) + [np.nan] +
        list(df_overall[metric_key])
    )
    all_n = (
        list(df_gender["n"]) + [0] +
        list(df_age["n"]) + [0] +
        list(df_cross["n"]) + [0] +
        list(df_overall["n"])
    )

    x = np.arange(len(all_groups))
    colors = []
    for g in all_groups:
        if g == "":
            colors.append("none")
        elif g == "Genel":
            colors.append("#fbbf24")
        else:
            colors.append(base_color)

    bars = ax.bar(x, [v if not np.isnan(v) else 0 for v in all_vals],
                  color=colors, width=0.6, edgecolor="none", alpha=0.85)

    overall_val = df_overall[metric_key].values[0]
    ax.axhline(y=overall_val, color="#fbbf24", linewidth=1, linestyle="--", alpha=0.4,
               label=f"Genel: {overall_val:.1%}")

    for i, (bar, v, n) in enumerate(zip(bars, all_vals, all_n)):
        if np.isnan(v) or all_groups[i] == "":
            continue
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.006,
                f"{v:.1%}", ha="center", va="bottom", fontsize=7.5, fontweight="bold",
                color="white")
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() - 0.03,
                f"n={n:,}", ha="center", va="top", fontsize=6, color="#999")

    ax.set_xticks(x)
    ax.set_xticklabels(all_groups, fontsize=7, color="#c0c0d0", rotation=30, ha="right")
    ax.set_ylabel("")
    ax.set_title(metric_label, fontsize=12, fontweight="bold", color="white", pad=12)

    valid_vals = [v for v in all_vals if not np.isnan(v)]
    y_min = max(0, min(valid_vals) - 0.06)
    ax.set_ylim(y_min, max(valid_vals) + 0.06)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(1.0, decimals=0))
    ax.grid(axis="y", alpha=0.12, color="#555")

    sep_positions = [i for i, g in enumerate(all_groups) if g == ""]
    for sp in sep_positions:
        ax.axvline(x=sp, color="#444", linewidth=0.7, linestyle=":")

    # Category bracket labels
    segments = []
    idx = 0
    for cat_df, cat_name in [(df_gender, "Cinsiyet"), (df_age, "Yaş"), (df_cross, "Cinsiyet × Yaş"), (df_overall, "")]:
        if len(cat_df) > 0:
            segments.append((idx, idx + len(cat_df) - 1, cat_name))
        idx += len(cat_df) + 1
    for s, e, name in segments:
        if name:
            mid = (s + e) / 2
            ax.text(mid, y_min + 0.003, name, ha="center", va="bottom",
                    fontsize=6.5, color="#666", fontstyle="italic")

    ax.legend(loc="upper right", fontsize=7, facecolor="#1a1a24", edgecolor="#333",
              labelcolor="white")

out_dir = PROJECT_ROOT / "outputs" / "figures"
out_dir.mkdir(parents=True, exist_ok=True)
out_path = out_dir / "subgroup_fairness_analysis.png"
fig.savefig(out_path, dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
plt.close()

print(f"\nSaved → {out_path}")
