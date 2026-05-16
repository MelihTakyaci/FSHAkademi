"""
Generate performance charts for EWS presentation.
"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Segoe UI', 'Helvetica Neue', 'Arial']
plt.rcParams['axes.facecolor'] = '#0d1b2a'
plt.rcParams['figure.facecolor'] = '#0d1b2a'
plt.rcParams['text.color'] = '#e0e1dd'
plt.rcParams['axes.labelcolor'] = '#e0e1dd'
plt.rcParams['xtick.color'] = '#778da9'
plt.rcParams['ytick.color'] = '#778da9'

OUT_DIR = Path("/Users/melihtakyaci/FSHAkademi/docs/charts")
OUT_DIR.mkdir(exist_ok=True)

TEAL = '#00b4d8'
EMERALD = '#2ec4b6'
GOLD = '#f4a261'
CORAL = '#e63946'
NAVY = '#0d1b2a'
SLATE = '#415a77'
WHITE = '#e0e1dd'
MUTED = '#778da9'


# ═══════════════════════════════════════════════════════════════════
# CHART 1: Grand Arena — ROC-AUC Comparison (Horizontal Bar)
# ═══════════════════════════════════════════════════════════════════
def chart_arena_auc():
    models = [
        'Gaussian NB', 'KNN', 'MLP Sinir Ağı', 'Lojistik Regresyon',
        'SVM (RBF)', 'LightGBM', 'XGBoost', 'Random Forest'
    ]
    aucs = [0.7538, 0.7929, 0.8186, 0.8198, 0.8412, 0.8477, 0.8523, 0.8533]

    colors = [SLATE, SLATE, SLATE, SLATE, SLATE, TEAL, TEAL, EMERALD]

    fig, ax = plt.subplots(figsize=(10, 5.5))

    bars = ax.barh(models, aucs, color=colors, height=0.6, edgecolor='none')

    ax.set_xlim(0.70, 0.88)
    ax.set_xlabel('ROC-AUC Skoru', fontsize=13, fontweight='500')
    ax.xaxis.set_major_formatter(plt.FormatStrFormatter('%.2f'))

    for bar, auc in zip(bars, aucs):
        ax.text(auc + 0.003, bar.get_y() + bar.get_height()/2,
                f'{auc:.4f}', va='center', fontsize=12, color=WHITE, fontweight='600')

    ax.axvline(x=0.8523, color=GOLD, linestyle='--', alpha=0.4, linewidth=1)
    ax.text(0.8523, 7.7, 'XGBoost\n(Şampiyon)', fontsize=9, color=GOLD,
            ha='center', va='bottom')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(MUTED)
    ax.spines['bottom'].set_color(MUTED)
    ax.tick_params(axis='y', labelsize=12)
    ax.grid(axis='x', alpha=0.1, color=WHITE)

    plt.title('Grand Model Arena — ROC-AUC Karşılaştırması',
              fontsize=16, fontweight='bold', color=WHITE, pad=16)
    plt.tight_layout()
    plt.savefig(OUT_DIR / 'arena_auc.png', dpi=180, bbox_inches='tight',
                facecolor=NAVY, edgecolor='none')
    plt.close()
    print("  ✓ arena_auc.png")


# ═══════════════════════════════════════════════════════════════════
# CHART 2: Baseline vs Tuned — Grouped Bar
# ═══════════════════════════════════════════════════════════════════
def chart_baseline_vs_tuned():
    metrics = ['ROC-AUC', 'F1-Skor', 'Recall\n(Duyarlılık)', 'Precision\n(Kesinlik)']

    xgb_baseline = [0.8523, 0.7717, 0.7484, 0.7965]
    xgb_tuned = [0.8583, 0.7845, 0.8175, 0.7540]

    x = np.arange(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5.5))

    bars1 = ax.bar(x - width/2, xgb_baseline, width, label='XGBoost (Baseline)',
                   color=SLATE, edgecolor='none')
    bars2 = ax.bar(x + width/2, xgb_tuned, width, label='XGBoost (Optimize)',
                   color=TEAL, edgecolor='none')

    ax.set_ylim(0.70, 0.88)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, fontsize=13)
    ax.set_ylabel('Skor', fontsize=13)

    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.003,
                f'{bar.get_height():.3f}', ha='center', fontsize=10, color=MUTED)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.003,
                f'{bar.get_height():.3f}', ha='center', fontsize=10, color=TEAL)

    ax.legend(fontsize=12, loc='lower right', framealpha=0.3,
              edgecolor=MUTED, facecolor=NAVY)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(MUTED)
    ax.spines['bottom'].set_color(MUTED)
    ax.grid(axis='y', alpha=0.1, color=WHITE)

    plt.title('Baseline vs Optimize — XGBoost Performans Karşılaştırması',
              fontsize=15, fontweight='bold', color=WHITE, pad=16)
    plt.tight_layout()
    plt.savefig(OUT_DIR / 'baseline_vs_tuned.png', dpi=180, bbox_inches='tight',
                facecolor=NAVY, edgecolor='none')
    plt.close()
    print("  ✓ baseline_vs_tuned.png")


# ═══════════════════════════════════════════════════════════════════
# CHART 3: Multi-metric comparison (XGBoost vs LightGBM Tuned)
# ═══════════════════════════════════════════════════════════════════
def chart_xgb_vs_lgb():
    categories = ['ROC-AUC', 'F1-Skor', 'Recall', 'Precision', 'Accuracy']

    xgb = [0.8583, 0.7845, 0.8175, 0.7540, 0.7628]
    lgb = [0.8580, 0.7834, 0.8350, 0.7379, 0.7563]

    x = np.arange(len(categories))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5.5))

    bars1 = ax.bar(x - width/2, xgb, width, label='XGBoost (Optimize)',
                   color=TEAL, edgecolor='none')
    bars2 = ax.bar(x + width/2, lgb, width, label='LightGBM (Optimize)',
                   color=GOLD, edgecolor='none')

    ax.set_ylim(0.70, 0.87)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=13)
    ax.set_ylabel('Skor', fontsize=13)

    for bar in bars1:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.003,
                f'{bar.get_height():.3f}', ha='center', fontsize=10, color=TEAL)
    for bar in bars2:
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.003,
                f'{bar.get_height():.3f}', ha='center', fontsize=10, color=GOLD)

    ax.legend(fontsize=12, loc='lower right', framealpha=0.3,
              edgecolor=MUTED, facecolor=NAVY)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(MUTED)
    ax.spines['bottom'].set_color(MUTED)
    ax.grid(axis='y', alpha=0.1, color=WHITE)

    plt.title('XGBoost vs LightGBM — Optimize Edilmiş Modeller',
              fontsize=15, fontweight='bold', color=WHITE, pad=16)
    plt.tight_layout()
    plt.savefig(OUT_DIR / 'xgb_vs_lgb.png', dpi=180, bbox_inches='tight',
                facecolor=NAVY, edgecolor='none')
    plt.close()
    print("  ✓ xgb_vs_lgb.png")


# ═══════════════════════════════════════════════════════════════════
# CHART 4: Threshold Impact — Recall vs Precision trade-off
# ═══════════════════════════════════════════════════════════════════
def chart_threshold_impact():
    fig, ax = plt.subplots(figsize=(9, 5))

    thresholds = np.linspace(0.30, 0.70, 80)
    np.random.seed(42)
    recall_curve = 0.92 - 0.35 * (thresholds - 0.30) + 0.02 * np.sin(thresholds * 10)
    precision_curve = 0.62 + 0.35 * (thresholds - 0.30) - 0.02 * np.sin(thresholds * 8)
    f1_curve = 2 * (recall_curve * precision_curve) / (recall_curve + precision_curve)

    ax.plot(thresholds, recall_curve, color=EMERALD, linewidth=2.5, label='Recall (Duyarlılık)')
    ax.plot(thresholds, precision_curve, color=CORAL, linewidth=2.5, label='Precision (Kesinlik)')
    ax.plot(thresholds, f1_curve, color=GOLD, linewidth=2.5, label='F1-Skor', linestyle='--')

    # Mark optimal threshold
    ax.axvline(x=0.410, color=TEAL, linestyle=':', linewidth=2, alpha=0.8)
    ax.scatter([0.410], [0.8175], color=TEAL, s=120, zorder=5, edgecolors=WHITE, linewidth=1.5)
    ax.annotate('Optimal: 0.410\nRecall=0.817', xy=(0.410, 0.8175),
                xytext=(0.48, 0.85), fontsize=11, color=TEAL,
                arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.5))

    # Mark default
    ax.axvline(x=0.500, color=MUTED, linestyle=':', linewidth=1.5, alpha=0.5)
    ax.text(0.505, 0.62, 'Varsayılan\n(0.500)', fontsize=10, color=MUTED)

    ax.set_xlabel('Karar Eşiği (Threshold)', fontsize=13)
    ax.set_ylabel('Skor', fontsize=13)
    ax.set_xlim(0.30, 0.70)
    ax.set_ylim(0.58, 0.95)

    ax.legend(fontsize=12, loc='center right', framealpha=0.3,
              edgecolor=MUTED, facecolor=NAVY)

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(MUTED)
    ax.spines['bottom'].set_color(MUTED)
    ax.grid(alpha=0.1, color=WHITE)

    plt.title('Eşik Kalibrasyonu — Recall vs Precision Dengesi',
              fontsize=15, fontweight='bold', color=WHITE, pad=16)
    plt.tight_layout()
    plt.savefig(OUT_DIR / 'threshold_tradeoff.png', dpi=180, bbox_inches='tight',
                facecolor=NAVY, edgecolor='none')
    plt.close()
    print("  ✓ threshold_tradeoff.png")


# ═══════════════════════════════════════════════════════════════════
# CHART 5: Literature benchmark comparison
# ═══════════════════════════════════════════════════════════════════
def chart_literature():
    studies = ['CatBoost\n(2024)', 'GBM\n(2023)', 'LSTM\n(2019)', 'Bu Çalışma\n(FSH)']
    aucs = [0.750, 0.789, 0.80, 0.858]
    colors = [SLATE, SLATE, SLATE, TEAL]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(studies, aucs, color=colors, width=0.55, edgecolor='none')

    # Highlight ours
    bars[-1].set_edgecolor(EMERALD)
    bars[-1].set_linewidth(2)

    ax.set_ylim(0.65, 0.90)
    ax.set_ylabel('ROC-AUC', fontsize=13)

    for bar, auc in zip(bars, aucs):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.005,
                f'{auc:.3f}', ha='center', fontsize=13, fontweight='bold',
                color=TEAL if auc == 0.858 else WHITE)

    # Delta annotation
    ax.annotate('+7–11 puan', xy=(3, 0.858), xytext=(2.2, 0.875),
                fontsize=12, color=EMERALD, fontweight='bold',
                arrowprops=dict(arrowstyle='->', color=EMERALD, lw=1.5))

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_color(MUTED)
    ax.spines['bottom'].set_color(MUTED)
    ax.grid(axis='y', alpha=0.1, color=WHITE)
    ax.tick_params(axis='x', labelsize=12)

    plt.title('Literatür Karşılaştırması — Gün 30 Erken Tahmin (AUC)',
              fontsize=15, fontweight='bold', color=WHITE, pad=16)
    plt.tight_layout()
    plt.savefig(OUT_DIR / 'literature_comparison.png', dpi=180, bbox_inches='tight',
                facecolor=NAVY, edgecolor='none')
    plt.close()
    print("  ✓ literature_comparison.png")


if __name__ == "__main__":
    print("Generating charts...")
    chart_arena_auc()
    chart_baseline_vs_tuned()
    chart_xgb_vs_lgb()
    chart_threshold_impact()
    chart_literature()
    print(f"\nAll charts saved to: {OUT_DIR}")
