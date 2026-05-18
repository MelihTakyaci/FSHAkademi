"""
OULAD Erken Uyarı Sistemi — Makale Kalitesinde Görsel ve Tablo Üretici
Çıktılar: outputs/paper_figures/
"""

import pickle
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.colors import LinearSegmentedColormap
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

# ── Paths ──
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "paper_figures"
OUT.mkdir(parents=True, exist_ok=True)

# ── Style ──
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.15,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "grid.linewidth": 0.5,
})

COLORS = {
    "primary": "#2563EB",
    "secondary": "#10B981",
    "accent": "#F59E0B",
    "danger": "#EF4444",
    "purple": "#8B5CF6",
    "gray": "#6B7280",
    "dark": "#1F2937",
}
MODEL_COLORS = {
    "Dummy (Stratified)": "#9CA3AF",
    "Logistic Regression": "#3B82F6",
    "Random Forest": "#10B981",
    "XGBoost (Default)": "#F59E0B",
    "XGBoost (Tuned)": "#EF4444",
}

# ── Load Data ──
metrics_df = pd.read_csv(ROOT / "outputs" / "oulad_metrics" / "multicutoff_metrics.csv")
cm_df = pd.read_csv(ROOT / "outputs" / "oulad_metrics" / "confusion_matrices.csv")

with open(ROOT / "models" / "oulad_xgboost_day30_metadata.json") as f:
    meta = json.load(f)

model = pickle.load(open(ROOT / "models" / "oulad_xgboost_day30.pkl", "rb"))
feature_cols = meta["feature_cols"]
importances = model.feature_importances_

# ══════════════════════════════════════════════════════════════════
# FIG 1: Feature Importance — Top 20 (Horizontal Bar)
# ══════════════════════════════════════════════════════════════════
def fig1_feature_importance():
    fi = pd.DataFrame({"feature": feature_cols, "importance": importances})
    fi = fi.sort_values("importance", ascending=True).tail(20)

    NICE_NAMES = {
        "total_clicks": "Toplam Tıklama",
        "total_sessions": "Toplam Oturum Sayısı",
        "total_resources": "Erişilen Kaynak Sayısı",
        "mean_clicks_per_day": "Günlük Ort. Tıklama",
        "max_clicks_day": "Maks. Günlük Tıklama",
        "std_clicks": "Tıklama Std. Sapması",
        "activity_entropy": "Aktivite Entropisi",
        "n_activity_types": "Aktivite Türü Sayısı",
        "clicks_trend_slope": "Tıklama Trend Eğimi",
        "pre_course_clicks": "Ders Öncesi Tıklama",
        "pre_course_days": "Ders Öncesi Aktif Gün",
        "n_submissions": "Teslim Edilen Ödev Sayısı",
        "mean_score": "Ortalama Puan",
        "std_score": "Puan Std. Sapması",
        "min_score": "Minimum Puan",
        "max_score": "Maksimum Puan",
        "mean_weighted_score": "Ağırlıklı Ort. Puan",
        "mean_submission_delta": "Ort. Teslim Farkı (gün)",
        "n_late_submissions": "Geç Teslim Sayısı",
        "late_ratio": "Geç Teslim Oranı",
        "n_banked": "Banked Değerlendirme",
        "TMA_count": "TMA Sayısı",
        "TMA_mean_score": "TMA Ortalama Puanı",
        "CMA_count": "CMA Sayısı",
        "CMA_mean_score": "CMA Ortalama Puanı",
        "num_of_prev_attempts": "Önceki Deneme Sayısı",
        "studied_credits": "Alınan Kredi",
        "imd_band_ord": "IMD Bandı (Yoksunluk)",
        "education_ord": "Eğitim Düzeyi",
        "age_ord": "Yaş Bandı",
        "is_female": "Cinsiyet (Kadın)",
        "has_disability": "Engellilik Durumu",
        "reg_days_before_start": "Kayıt-Başlangıç Farkı",
        "module_presentation_length": "Modül Süresi",
        "clicks_homepage": "Ana Sayfa Tıklamaları",
        "clicks_oucontent": "OUContent Tıklamaları",
        "clicks_forumng": "Forum Tıklamaları",
        "clicks_subpage": "Alt Sayfa Tıklamaları",
        "clicks_resource": "Kaynak Tıklamaları",
        "clicks_quiz": "Quiz Tıklamaları",
        "clicks_url": "URL Tıklamaları",
        "clicks_page": "Sayfa Tıklamaları",
        "clicks_ouwiki": "Wiki Tıklamaları",
        "clicks_glossary": "Sözlük Tıklamaları",
        "clicks_oucollaborate": "İşbirliği Tıklamaları",
        "clicks_externalquiz": "Dış Quiz Tıklamaları",
        "clicks_dualpane": "DualPane Tıklamaları",
        "clicks_dataplus": "DataPlus Tıklamaları",
        "clicks_htmlactivity": "HTML Aktivite Tıklamaları",
        "clicks_questionnaire": "Anket Tıklamaları",
        "clicks_sharedsubpage": "Paylaşılan Sayfa Tıklamaları",
        "clicks_ouelluminate": "Elluminate Tıklamaları",
    }
    for i in range(10):
        NICE_NAMES[f"clicks_week_{i}"] = f"Hafta {i} Tıklaması"

    fi["label"] = fi["feature"].map(lambda x: NICE_NAMES.get(x, x))

    fig, ax = plt.subplots(figsize=(8, 7))
    colors = [COLORS["danger"] if v >= fi["importance"].quantile(0.75)
              else COLORS["accent"] if v >= fi["importance"].quantile(0.5)
              else COLORS["primary"] for v in fi["importance"]]
    bars = ax.barh(fi["label"], fi["importance"], color=colors, edgecolor="white", linewidth=0.3, height=0.7)

    for bar, val in zip(bars, fi["importance"]):
        ax.text(bar.get_width() + 0.001, bar.get_y() + bar.get_height()/2,
                f"{val:.3f}", va="center", fontsize=8, color="#374151")

    ax.set_xlabel("Özellik Önem Skoru (Gain)")
    ax.set_title("Şekil 1. XGBoost (Tuned) — En Önemli 20 Özellik (Gün 30)", fontweight="bold", pad=12)
    ax.set_xlim(0, fi["importance"].max() * 1.18)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(OUT / "fig1_feature_importance_top20.png")
    fig.savefig(OUT / "fig1_feature_importance_top20.pdf")
    plt.close(fig)
    print("  ✓ Fig 1: Feature Importance")


# ══════════════════════════════════════════════════════════════════
# FIG 2: Feature Importance HeatMap — Kategorik Gruplama
# ══════════════════════════════════════════════════════════════════
def fig2_feature_heatmap():
    fi = pd.DataFrame({"feature": feature_cols, "importance": importances})

    GROUPS = {
        "Demografik": ["num_of_prev_attempts", "studied_credits", "imd_band_ord",
                       "education_ord", "age_ord", "is_female", "has_disability"],
        "Kayıt": ["reg_days_before_start", "module_presentation_length"],
        "VLE Toplam": ["total_clicks", "total_sessions", "total_resources",
                       "mean_clicks_per_day", "max_clicks_day", "std_clicks"],
        "VLE Kaynak Türü": [f for f in feature_cols if f.startswith("clicks_") and
                            not f.startswith("clicks_week")],
        "VLE Haftalık": [f for f in feature_cols if f.startswith("clicks_week")],
        "VLE İleri": ["activity_entropy", "n_activity_types", "clicks_trend_slope",
                       "pre_course_clicks", "pre_course_days"],
        "Assessment": ["n_submissions", "mean_score", "std_score", "min_score",
                       "max_score", "mean_weighted_score", "mean_submission_delta",
                       "n_late_submissions", "n_banked", "late_ratio",
                       "TMA_count", "TMA_mean_score", "CMA_count", "CMA_mean_score"],
        "Bölge": [f for f in feature_cols if f.startswith("region_")],
    }

    group_importances = {}
    for gname, feats in GROUPS.items():
        valid = [f for f in feats if f in fi["feature"].values]
        vals = fi[fi["feature"].isin(valid)]["importance"]
        group_importances[gname] = {
            "sum": vals.sum(),
            "mean": vals.mean() if len(vals) > 0 else 0,
            "max": vals.max() if len(vals) > 0 else 0,
            "count": len(valid),
        }

    gdf = pd.DataFrame(group_importances).T
    gdf = gdf.sort_values("sum", ascending=False)

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))

    for ax, (col, title, cmap) in zip(axes, [
        ("sum", "Toplam Önem", "YlOrRd"),
        ("mean", "Ortalama Önem", "Blues"),
        ("max", "Maksimum Önem", "Greens"),
    ]):
        vals = gdf[col].values.reshape(-1, 1)
        im = ax.imshow(vals, cmap=cmap, aspect=0.4)
        ax.set_yticks(range(len(gdf)))
        ax.set_yticklabels([f"{n} (n={int(gdf.loc[n,'count'])})" for n in gdf.index], fontsize=9)
        ax.set_xticks([])
        ax.set_title(title, fontweight="bold", fontsize=11)
        for i, v in enumerate(gdf[col]):
            ax.text(0, i, f"{v:.4f}", ha="center", va="center", fontsize=9,
                    color="white" if v > gdf[col].median() else "black", fontweight="bold")

    fig.suptitle("Şekil 2. Özellik Grubu Bazlı Önem Dağılımı — XGBoost (Tuned, Gün 30)",
                 fontweight="bold", fontsize=12, y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig2_feature_group_heatmap.png")
    fig.savefig(OUT / "fig2_feature_group_heatmap.pdf")
    plt.close(fig)
    print("  ✓ Fig 2: Feature Group Heatmap")


# ══════════════════════════════════════════════════════════════════
# FIG 3: Correlation-style HeatMap — Cutoff × Metric
# ══════════════════════════════════════════════════════════════════
def fig3_cutoff_metric_heatmap():
    tuned = metrics_df[metrics_df["Model"] == "XGBoost (Tuned)"].copy()
    tuned = tuned.sort_values("Cutoff")

    metric_cols = {
        "ROC-AUC": "ROC-AUC",
        "PR-AUC": "PR-AUC",
        "At-risk Recall": "Risk Recall",
        "At-risk Precision": "Risk Precision",
        "At-risk F1": "Risk F1",
        "Macro-F1": "Macro-F1",
        "Balanced Accuracy": "Balanced Acc.",
        "Accuracy": "Accuracy",
    }

    data = tuned.set_index("Cutoff")[list(metric_cols.keys())].rename(columns=metric_cols)
    data.index = [f"Gün {d}" for d in data.index]

    fig, ax = plt.subplots(figsize=(10, 4))
    cmap = LinearSegmentedColormap.from_list("custom", ["#FEE2E2", "#FBBF24", "#059669"])
    im = ax.imshow(data.values, cmap=cmap, aspect="auto", vmin=0.5, vmax=1.0)

    ax.set_xticks(range(len(data.columns)))
    ax.set_xticklabels(data.columns, rotation=30, ha="right", fontsize=10)
    ax.set_yticks(range(len(data.index)))
    ax.set_yticklabels(data.index, fontsize=11, fontweight="bold")

    for i in range(len(data.index)):
        for j in range(len(data.columns)):
            val = data.values[i, j]
            color = "white" if val > 0.82 else "black"
            ax.text(j, i, f"{val:.3f}", ha="center", va="center",
                    fontsize=10, fontweight="bold", color=color)

    cbar = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cbar.set_label("Metrik Değeri", fontsize=10)

    ax.set_title("Şekil 3. Zaman Kesiti × Metrik Isı Haritası — XGBoost (Tuned)",
                 fontweight="bold", fontsize=12, pad=12)
    fig.tight_layout()
    fig.savefig(OUT / "fig3_cutoff_metric_heatmap.png")
    fig.savefig(OUT / "fig3_cutoff_metric_heatmap.pdf")
    plt.close(fig)
    print("  ✓ Fig 3: Cutoff × Metric Heatmap")


# ══════════════════════════════════════════════════════════════════
# FIG 4: Model Karşılaştırması — Grouped Bar (Gün 30)
# ══════════════════════════════════════════════════════════════════
def fig4_model_comparison_grouped_bar():
    d30 = metrics_df[metrics_df["Cutoff"] == 30].copy()
    d30 = d30[d30["Model"] != "Dummy (Stratified)"]

    metric_show = ["ROC-AUC", "PR-AUC", "At-risk Recall", "At-risk F1"]
    labels_tr = ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk F1"]
    models = d30["Model"].values

    x = np.arange(len(labels_tr))
    width = 0.18
    offsets = np.arange(len(models)) - (len(models) - 1) / 2

    fig, ax = plt.subplots(figsize=(10, 5.5))
    for i, mdl in enumerate(models):
        row = d30[d30["Model"] == mdl].iloc[0]
        vals = [row[m] for m in metric_show]
        bars = ax.bar(x + offsets[i] * width, vals, width * 0.9,
                      label=mdl, color=MODEL_COLORS.get(mdl, "#888"),
                      edgecolor="white", linewidth=0.5)
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005,
                    f"{val:.3f}", ha="center", va="bottom", fontsize=7, rotation=45)

    ax.set_xticks(x)
    ax.set_xticklabels(labels_tr, fontsize=11, fontweight="bold")
    ax.set_ylabel("Skor")
    ax.set_ylim(0.6, 1.0)
    ax.legend(loc="lower right", framealpha=0.9, fontsize=9)
    ax.set_title("Şekil 4. Gün 30 — Model Karşılaştırması", fontweight="bold", fontsize=12, pad=12)
    fig.tight_layout()
    fig.savefig(OUT / "fig4_model_comparison_day30.png")
    fig.savefig(OUT / "fig4_model_comparison_day30.pdf")
    plt.close(fig)
    print("  ✓ Fig 4: Model Comparison (Day 30)")


# ══════════════════════════════════════════════════════════════════
# FIG 5: Metrik Evrimi — Line Chart (tüm cutoff'lar)
# ══════════════════════════════════════════════════════════════════
def fig5_metric_evolution():
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    cutoffs = [7, 14, 30, 60]

    metric_pairs = [
        ("ROC-AUC", "ROC-AUC"),
        ("PR-AUC", "PR-AUC"),
        ("At-risk Recall", "Risk Recall"),
        ("At-risk F1", "Risk F1"),
    ]

    for ax, (col, title) in zip(axes.flat, metric_pairs):
        for mdl in ["Logistic Regression", "Random Forest", "XGBoost (Default)", "XGBoost (Tuned)"]:
            sub = metrics_df[metrics_df["Model"] == mdl].sort_values("Cutoff")
            ax.plot(sub["Cutoff"], sub[col], "o-", label=mdl,
                    color=MODEL_COLORS[mdl], linewidth=2, markersize=6)

        dummy = metrics_df[metrics_df["Model"] == "Dummy (Stratified)"].iloc[0][col]
        ax.axhline(dummy, color="#9CA3AF", linestyle="--", linewidth=1, alpha=0.7, label="Dummy Baseline")

        ax.set_xticks(cutoffs)
        ax.set_xticklabels([f"Gün {c}" for c in cutoffs])
        ax.set_ylabel(title)
        ax.set_title(title, fontweight="bold")
        ax.set_ylim(0.45, 1.0)

    axes[0, 0].legend(loc="lower right", fontsize=8, framealpha=0.9)
    fig.suptitle("Şekil 5. Zaman Kesitine Göre Metrik Evrimi — 5 Model",
                 fontweight="bold", fontsize=13, y=1.01)
    fig.tight_layout()
    fig.savefig(OUT / "fig5_metric_evolution_lines.png")
    fig.savefig(OUT / "fig5_metric_evolution_lines.pdf")
    plt.close(fig)
    print("  ✓ Fig 5: Metric Evolution Lines")


# ══════════════════════════════════════════════════════════════════
# FIG 6: Confusion Matrices — 2×2 Grid (Gün 7/14/30/60)
# ══════════════════════════════════════════════════════════════════
def fig6_confusion_matrices():
    tuned_cm = cm_df[cm_df["Model"] == "XGBoost (Tuned)"].sort_values("Cutoff")
    fig, axes = plt.subplots(1, 4, figsize=(16, 4))

    for ax, (_, row) in zip(axes, tuned_cm.iterrows()):
        cm = np.array([[row["TN"], row["FP"]], [row["FN"], row["TP"]]])
        total = cm.sum()

        colors_matrix = np.array([
            ["#D1FAE5", "#FEF3C7"],
            ["#FEE2E2", "#DBEAFE"],
        ])

        for i in range(2):
            for j in range(2):
                ax.add_patch(plt.Rectangle((j, 1-i), 1, 1,
                             fill=True, facecolor=colors_matrix[i][j],
                             edgecolor="white", linewidth=2))
                ax.text(j + 0.5, 1.5 - i, f"{int(cm[i][j])}\n({cm[i][j]/total*100:.1f}%)",
                        ha="center", va="center", fontsize=11, fontweight="bold", color="#1F2937")

        ax.set_xlim(0, 2)
        ax.set_ylim(0, 2)
        ax.set_xticks([0.5, 1.5])
        ax.set_xticklabels(["Safe", "At-Risk"], fontsize=9)
        ax.set_yticks([0.5, 1.5])
        ax.set_yticklabels(["At-Risk", "Safe"], fontsize=9)
        ax.set_xlabel("Tahmin", fontsize=10)
        if ax == axes[0]:
            ax.set_ylabel("Gerçek", fontsize=10)
        ax.set_title(f"Gün {int(row['Cutoff'])}", fontweight="bold", fontsize=11)
        ax.set_aspect("equal")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)

    fig.suptitle("Şekil 6. Karmaşıklık Matrisleri — XGBoost (Tuned)",
                 fontweight="bold", fontsize=13, y=1.05)
    fig.tight_layout()
    fig.savefig(OUT / "fig6_confusion_matrices.png")
    fig.savefig(OUT / "fig6_confusion_matrices.pdf")
    plt.close(fig)
    print("  ✓ Fig 6: Confusion Matrices")


# ══════════════════════════════════════════════════════════════════
# FIG 7: Radar Chart — Cutoff Profili
# ══════════════════════════════════════════════════════════════════
def fig7_radar_chart():
    tuned = metrics_df[metrics_df["Model"] == "XGBoost (Tuned)"].sort_values("Cutoff")

    categories = ["ROC-AUC", "PR-AUC", "At-risk Recall", "At-risk Precision", "At-risk F1", "Balanced Accuracy"]
    labels_tr = ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk Precision", "Risk F1", "Balanced Acc."]

    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))

    cutoff_colors = {7: "#EF4444", 14: "#F59E0B", 30: "#10B981", 60: "#2563EB"}

    for _, row in tuned.iterrows():
        values = [row[c] for c in categories]
        values += values[:1]
        day = int(row["Cutoff"])
        ax.plot(angles, values, "o-", linewidth=2, label=f"Gün {day}",
                color=cutoff_colors[day], markersize=5)
        ax.fill(angles, values, alpha=0.08, color=cutoff_colors[day])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels_tr, fontsize=10)
    ax.set_ylim(0.5, 1.0)
    ax.set_yticks([0.6, 0.7, 0.8, 0.9])
    ax.set_yticklabels(["0.6", "0.7", "0.8", "0.9"], fontsize=8, color="#666")
    ax.legend(loc="lower right", bbox_to_anchor=(1.25, 0), fontsize=10, framealpha=0.9)
    ax.set_title("Şekil 7. Zaman Kesiti Performans Profili — XGBoost (Tuned)",
                 fontweight="bold", fontsize=12, pad=20)
    fig.tight_layout()
    fig.savefig(OUT / "fig7_radar_cutoff_profile.png")
    fig.savefig(OUT / "fig7_radar_cutoff_profile.pdf")
    plt.close(fig)
    print("  ✓ Fig 7: Radar Chart")


# ══════════════════════════════════════════════════════════════════
# FIG 8: Precision-Recall Trade-off (Threshold etkisi)
# ══════════════════════════════════════════════════════════════════
def fig8_precision_recall_tradeoff():
    tuned = metrics_df[metrics_df["Model"] == "XGBoost (Tuned)"].sort_values("Cutoff")

    fig, ax = plt.subplots(figsize=(8, 5))
    cutoffs = tuned["Cutoff"].values
    recall = tuned["At-risk Recall"].values
    precision = tuned["At-risk Precision"].values
    f1 = tuned["At-risk F1"].values

    x = np.arange(len(cutoffs))
    width = 0.22

    ax.bar(x - width, recall, width, label="Risk Recall", color=COLORS["danger"],
           edgecolor="white", linewidth=0.5)
    ax.bar(x, precision, width, label="Risk Precision", color=COLORS["primary"],
           edgecolor="white", linewidth=0.5)
    ax.bar(x + width, f1, width, label="Risk F1", color=COLORS["secondary"],
           edgecolor="white", linewidth=0.5)

    for i, (r, p, f) in enumerate(zip(recall, precision, f1)):
        ax.text(i - width, r + 0.01, f"{r:.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax.text(i, p + 0.01, f"{p:.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax.text(i + width, f + 0.01, f"{f:.3f}", ha="center", va="bottom", fontsize=8, fontweight="bold")

    thresholds = tuned["Threshold"].values
    for i, t in enumerate(thresholds):
        ax.text(i, 0.58, f"θ={t:.2f}", ha="center", fontsize=8, color="#666", style="italic")

    ax.set_xticks(x)
    ax.set_xticklabels([f"Gün {int(c)}" for c in cutoffs], fontsize=11, fontweight="bold")
    ax.set_ylabel("Skor")
    ax.set_ylim(0.55, 0.95)
    ax.legend(loc="upper left", framealpha=0.9)
    ax.set_title("Şekil 8. Precision–Recall–F1 Dengesi ve Eşik (θ) Etkisi",
                 fontweight="bold", fontsize=12, pad=12)
    fig.tight_layout()
    fig.savefig(OUT / "fig8_precision_recall_tradeoff.png")
    fig.savefig(OUT / "fig8_precision_recall_tradeoff.pdf")
    plt.close(fig)
    print("  ✓ Fig 8: Precision-Recall Tradeoff")


# ══════════════════════════════════════════════════════════════════
# FIG 9: Feature Count per Cutoff — Stacked Category
# ══════════════════════════════════════════════════════════════════
def fig9_feature_count_by_cutoff():
    feature_files = {7: "features_day7.csv", 14: "features_day14.csv",
                     30: "features_day30.csv", 60: "features_day60.csv"}

    def categorize(f):
        if f.startswith("region_"): return "Bölge"
        if f.startswith("clicks_week"): return "VLE Haftalık"
        if f.startswith("clicks_"): return "VLE Kaynak"
        if f in ["total_clicks","total_sessions","total_resources","mean_clicks_per_day",
                 "max_clicks_day","std_clicks","activity_entropy","n_activity_types",
                 "clicks_trend_slope","pre_course_clicks","pre_course_days"]: return "VLE Toplam"
        if f in ["n_submissions","mean_score","std_score","min_score","max_score",
                 "mean_weighted_score","mean_submission_delta","n_late_submissions",
                 "n_banked","late_ratio","TMA_count","TMA_mean_score","CMA_count",
                 "CMA_mean_score"]: return "Assessment"
        if f in ["num_of_prev_attempts","studied_credits","imd_band_ord","education_ord",
                 "age_ord","is_female","has_disability"]: return "Demografik"
        if f in ["reg_days_before_start","module_presentation_length"]: return "Kayıt"
        return "Diğer"

    cat_order = ["Demografik", "Kayıt", "Bölge", "VLE Toplam", "VLE Kaynak", "VLE Haftalık", "Assessment"]
    cat_colors = ["#6366F1", "#8B5CF6", "#A78BFA", "#3B82F6", "#06B6D4", "#10B981", "#F59E0B"]

    data = {}
    for day, fname in feature_files.items():
        feats = pd.read_csv(ROOT / "outputs" / "oulad_metrics" / fname)["feature"].tolist()
        counts = {}
        for f in feats:
            cat = categorize(f)
            counts[cat] = counts.get(cat, 0) + 1
        data[f"Gün {day}"] = counts

    df = pd.DataFrame(data).T.fillna(0).astype(int)
    df = df[[c for c in cat_order if c in df.columns]]

    fig, ax = plt.subplots(figsize=(9, 5))
    bottom = np.zeros(len(df))
    for i, col in enumerate(df.columns):
        vals = df[col].values
        ax.bar(df.index, vals, bottom=bottom, label=col,
               color=cat_colors[i], edgecolor="white", linewidth=0.5)
        for j, v in enumerate(vals):
            if v > 0:
                ax.text(j, bottom[j] + v/2, str(v), ha="center", va="center",
                        fontsize=8, fontweight="bold", color="white")
        bottom += vals

    for j, total in enumerate(bottom):
        ax.text(j, total + 0.8, f"Σ={int(total)}", ha="center", fontsize=10, fontweight="bold")

    ax.set_ylabel("Özellik Sayısı")
    ax.legend(loc="upper left", ncol=2, fontsize=9, framealpha=0.9)
    ax.set_title("Şekil 9. Zaman Kesitine Göre Özellik Sayısı ve Kategori Dağılımı",
                 fontweight="bold", fontsize=12, pad=12)
    fig.tight_layout()
    fig.savefig(OUT / "fig9_feature_count_stacked.png")
    fig.savefig(OUT / "fig9_feature_count_stacked.pdf")
    plt.close(fig)
    print("  ✓ Fig 9: Feature Count Stacked")


# ══════════════════════════════════════════════════════════════════
# FIG 10: Model Ranking Heatmap — All Cutoffs × All Models
# ══════════════════════════════════════════════════════════════════
def fig10_model_ranking_heatmap():
    metric_col = "ROC-AUC"
    models_order = ["Dummy (Stratified)", "Logistic Regression", "Random Forest",
                    "XGBoost (Default)", "XGBoost (Tuned)"]
    cutoffs = [7, 14, 30, 60]

    pivot = metrics_df.pivot_table(index="Model", columns="Cutoff", values=metric_col)
    pivot = pivot.loc[models_order, cutoffs]
    pivot.columns = [f"Gün {c}" for c in cutoffs]

    fig, ax = plt.subplots(figsize=(8, 4.5))
    cmap = LinearSegmentedColormap.from_list("roc", ["#FEE2E2", "#FEF3C7", "#D1FAE5", "#059669"])
    im = ax.imshow(pivot.values, cmap=cmap, aspect="auto", vmin=0.45, vmax=0.95)

    ax.set_xticks(range(4))
    ax.set_xticklabels(pivot.columns, fontsize=11, fontweight="bold")
    ax.set_yticks(range(5))
    ax.set_yticklabels(pivot.index, fontsize=10)

    for i in range(5):
        for j in range(4):
            v = pivot.values[i, j]
            rank = 5 - pd.Series(pivot.iloc[:, j]).rank().iloc[i]
            color = "white" if v > 0.82 else "black"
            ax.text(j, i, f"{v:.3f}", ha="center", va="center",
                    fontsize=11, fontweight="bold", color=color)

    cbar = fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
    cbar.set_label("ROC-AUC", fontsize=10)

    ax.set_title("Şekil 10. Model × Zaman Kesiti — ROC-AUC Karşılaştırması",
                 fontweight="bold", fontsize=12, pad=12)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    fig.savefig(OUT / "fig10_model_ranking_heatmap.png")
    fig.savefig(OUT / "fig10_model_ranking_heatmap.pdf")
    plt.close(fig)
    print("  ✓ Fig 10: Model Ranking Heatmap")


# ══════════════════════════════════════════════════════════════════
# TABLE 1: Özellik Açıklamaları Tablosu (LaTeX + CSV)
# ══════════════════════════════════════════════════════════════════
def table1_feature_descriptions():
    features = [
        ("Demografik", "num_of_prev_attempts", "Önceki deneme sayısı", "Sayısal", "student_info"),
        ("Demografik", "studied_credits", "Alınan kredi miktarı", "Sayısal", "student_info"),
        ("Demografik", "imd_band_ord", "IMD yoksunluk bandı (ordinal)", "Ordinal [0–10]", "student_info"),
        ("Demografik", "education_ord", "Eğitim düzeyi (ordinal)", "Ordinal [0–4]", "student_info"),
        ("Demografik", "age_ord", "Yaş bandı (ordinal)", "Ordinal [0–2]", "student_info"),
        ("Demografik", "is_female", "Cinsiyet (kadın = 1)", "İkili", "student_info"),
        ("Demografik", "has_disability", "Engellilik durumu", "İkili", "student_info"),
        ("Bölge", "region_*", "Bölge one-hot kodlaması (13 bölge)", "İkili", "student_info"),
        ("Kayıt", "reg_days_before_start", "Kayıt-ders başlangıç farkı (gün)", "Sayısal", "student_registration"),
        ("Kayıt", "module_presentation_length", "Modül sunum süresi (gün)", "Sayısal", "courses"),
        ("VLE Toplam", "total_clicks", "Toplam VLE tıklama sayısı", "Sayısal", "student_vle"),
        ("VLE Toplam", "total_sessions", "Toplam oturum (farklı gün) sayısı", "Sayısal", "student_vle"),
        ("VLE Toplam", "total_resources", "Erişilen benzersiz kaynak sayısı", "Sayısal", "student_vle"),
        ("VLE Toplam", "mean_clicks_per_day", "Günlük ortalama tıklama", "Sayısal", "student_vle"),
        ("VLE Toplam", "max_clicks_day", "Tek günde maksimum tıklama", "Sayısal", "student_vle"),
        ("VLE Toplam", "std_clicks", "Günlük tıklama standart sapması", "Sayısal", "student_vle"),
        ("VLE Kaynak", "clicks_{resource_type}", "Kaynak türüne göre tıklama (oucontent, forumng, vb.)", "Sayısal", "student_vle + vle"),
        ("VLE Haftalık", "clicks_week_{0–N}", "Haftalık tıklama sayısı (kesit bağımlı)", "Sayısal", "student_vle"),
        ("VLE İleri", "activity_entropy", "Aktivite türü Shannon entropisi", "Sayısal [0–∞)", "student_vle"),
        ("VLE İleri", "n_activity_types", "Kullanılan farklı aktivite türü", "Sayısal", "student_vle"),
        ("VLE İleri", "clicks_trend_slope", "Haftalık tıklama trend eğimi (OLS)", "Sayısal", "student_vle"),
        ("VLE İleri", "pre_course_clicks", "Ders başlamadan önceki tıklamalar", "Sayısal", "student_vle"),
        ("VLE İleri", "pre_course_days", "Ders öncesi aktif gün sayısı", "Sayısal", "student_vle"),
        ("Assessment", "n_submissions", "Teslim edilen değerlendirme sayısı", "Sayısal", "student_assessment"),
        ("Assessment", "mean_score", "Ortalama değerlendirme puanı", "Sayısal [0–100]", "student_assessment"),
        ("Assessment", "std_score", "Puan standart sapması", "Sayısal", "student_assessment"),
        ("Assessment", "min_score / max_score", "Minimum / maksimum puan", "Sayısal", "student_assessment"),
        ("Assessment", "mean_weighted_score", "Ağırlıklı ortalama puan", "Sayısal", "student_assessment + assessments"),
        ("Assessment", "mean_submission_delta", "Ort. teslim farkı (son tarih — teslim)", "Sayısal (gün)", "student_assessment + assessments"),
        ("Assessment", "n_late_submissions", "Geç teslim sayısı", "Sayısal", "student_assessment + assessments"),
        ("Assessment", "late_ratio", "Geç teslim oranı", "Sayısal [0–1]", "student_assessment + assessments"),
        ("Assessment", "n_banked", "Önceki dönemden aktarılan değerlendirme", "Sayısal", "student_assessment"),
        ("Assessment", "TMA_count / TMA_mean_score", "TMA sayısı / TMA ortalama puanı", "Sayısal", "student_assessment + assessments"),
        ("Assessment", "CMA_count / CMA_mean_score", "CMA sayısı / CMA ortalama puanı", "Sayısal", "student_assessment + assessments"),
    ]

    df = pd.DataFrame(features, columns=["Kategori", "Özellik", "Açıklama", "Tür", "Kaynak Tablo"])
    df.to_csv(OUT / "table1_feature_descriptions.csv", index=False, encoding="utf-8-sig")

    # LaTeX
    latex = df.to_latex(index=False, escape=True, column_format="llp{5.5cm}ll",
                        caption="OULAD Veri Setinden Türetilen Özellikler",
                        label="tab:features")
    with open(OUT / "table1_feature_descriptions.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table 1: Feature Descriptions (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# TABLE 2: Model Performans Karşılaştırma Tablosu
# ══════════════════════════════════════════════════════════════════
def table2_model_performance():
    cols = ["Cutoff", "Model", "ROC-AUC", "PR-AUC", "At-risk Recall",
            "At-risk Precision", "At-risk F1", "Macro-F1", "Balanced Accuracy", "Threshold"]

    df = metrics_df[cols].copy()
    df.columns = ["Kesit", "Model", "ROC-AUC", "PR-AUC", "Risk Recall",
                   "Risk Precision", "Risk F1", "Macro-F1", "Balanced Acc.", "Eşik (θ)"]
    df["Kesit"] = df["Kesit"].apply(lambda x: f"Gün {x}")

    for col in ["ROC-AUC", "PR-AUC", "Risk Recall", "Risk Precision", "Risk F1", "Macro-F1", "Balanced Acc."]:
        df[col] = df[col].apply(lambda x: f"{x:.3f}")
    df["Eşik (θ)"] = df["Eşik (θ)"].apply(lambda x: f"{x:.2f}")

    df.to_csv(OUT / "table2_model_performance.csv", index=False, encoding="utf-8-sig")

    latex = df.to_latex(index=False, escape=True,
                        column_format="ll" + "r" * 7 + "r",
                        caption="Dört Zaman Kesiti ve Beş Model İçin Performans Metrikleri",
                        label="tab:performance")
    with open(OUT / "table2_model_performance.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table 2: Model Performance (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# TABLE 3: Confusion Matrix Tablosu
# ══════════════════════════════════════════════════════════════════
def table3_confusion_matrix_table():
    tuned_cm = cm_df[cm_df["Model"] == "XGBoost (Tuned)"].sort_values("Cutoff").copy()
    tuned_cm["Kesit"] = tuned_cm["Cutoff"].apply(lambda x: f"Gün {int(x)}")
    tuned_cm["N"] = tuned_cm["TP"] + tuned_cm["FP"] + tuned_cm["FN"] + tuned_cm["TN"]
    tuned_cm["Accuracy"] = ((tuned_cm["TP"] + tuned_cm["TN"]) / tuned_cm["N"]).apply(lambda x: f"{x:.3f}")
    tuned_cm["FPR"] = (tuned_cm["FP"] / (tuned_cm["FP"] + tuned_cm["TN"])).apply(lambda x: f"{x:.3f}")
    tuned_cm["FNR"] = (tuned_cm["FN"] / (tuned_cm["FN"] + tuned_cm["TP"])).apply(lambda x: f"{x:.3f}")
    tuned_cm["Eşik"] = tuned_cm["Threshold"].apply(lambda x: f"{x:.2f}")

    out_df = tuned_cm[["Kesit", "TP", "FP", "FN", "TN", "Eşik", "Accuracy", "FPR", "FNR"]]
    out_df.to_csv(OUT / "table3_confusion_matrix.csv", index=False, encoding="utf-8-sig")

    latex = out_df.to_latex(index=False, escape=True,
                            column_format="lrrrrrrrr",
                            caption="XGBoost (Tuned) Karmaşıklık Matrisi Değerleri",
                            label="tab:confusion")
    with open(OUT / "table3_confusion_matrix.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table 3: Confusion Matrix (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# TABLE 4: Hiperparametre Tablosu
# ══════════════════════════════════════════════════════════════════
def table4_hyperparameters():
    hp = meta["hyperparameters"]
    descriptions = {
        "learning_rate": ("Öğrenme oranı", f"{hp['learning_rate']:.6f}"),
        "max_depth": ("Maksimum ağaç derinliği", str(hp["max_depth"])),
        "min_child_weight": ("Minimum yaprak ağırlığı", str(hp["min_child_weight"])),
        "subsample": ("Satır alt-örnekleme oranı", f"{hp['subsample']:.4f}"),
        "colsample_bytree": ("Özellik alt-örnekleme oranı", f"{hp['colsample_bytree']:.4f}"),
        "reg_alpha": ("L1 düzenlileştirme (α)", f"{hp['reg_alpha']:.6f}"),
        "reg_lambda": ("L2 düzenlileştirme (λ)", f"{hp['reg_lambda']:.4f}"),
        "gamma": ("Min. kayıp azalması (γ)", f"{hp['gamma']:.4f}"),
        "n_estimators": ("Ağaç sayısı (erken durma ile)", str(hp["n_estimators"])),
    }

    rows = [(k, desc, val) for k, (desc, val) in descriptions.items()]
    df = pd.DataFrame(rows, columns=["Parametre", "Açıklama", "Değer"])
    df.to_csv(OUT / "table4_hyperparameters.csv", index=False, encoding="utf-8-sig")

    latex = df.to_latex(index=False, escape=True, column_format="llr",
                        caption="XGBoost (Tuned) Optuna TPE Hiperparametreleri (80 Deneme, 5-Fold CV)",
                        label="tab:hyperparams")
    with open(OUT / "table4_hyperparameters.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table 4: Hyperparameters (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# RUN ALL
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n📊 Makale görselleri ve tabloları üretiliyor...\n")

    print("─── GÖRSELLER ───")
    fig1_feature_importance()
    fig2_feature_heatmap()
    fig3_cutoff_metric_heatmap()
    fig4_model_comparison_grouped_bar()
    fig5_metric_evolution()
    fig6_confusion_matrices()
    fig7_radar_chart()
    fig8_precision_recall_tradeoff()
    fig9_feature_count_by_cutoff()
    fig10_model_ranking_heatmap()

    print("\n─── TABLOLAR ───")
    table1_feature_descriptions()
    table2_model_performance()
    table3_confusion_matrix_table()
    table4_hyperparameters()

    print(f"\n✅ Tamamlandı! Tüm çıktılar: {OUT}/")
    print(f"   PNG: 10 figür (300 DPI)")
    print(f"   PDF: 10 vektörel figür")
    print(f"   CSV: 4 tablo")
    print(f"   LaTeX: 4 tablo (.tex)")
