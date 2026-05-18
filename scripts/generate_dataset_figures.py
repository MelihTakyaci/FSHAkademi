"""
OULAD Veri Seti Yapısı — Makale Kalitesinde Görsel ve Tablo Üretici
Çıktılar: outputs/paper_figures/
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "paper_figures"
DATA = ROOT / "data" / "source1_kmi"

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

# ── Load tables ──
si = pd.read_csv(DATA / "studentInfo.csv")
sa = pd.read_csv(DATA / "studentAssessment.csv")
sv = pd.read_csv(DATA / "studentVle.csv")
sr = pd.read_csv(DATA / "studentRegistration.csv")
courses = pd.read_csv(DATA / "courses.csv")
assessments = pd.read_csv(DATA / "assessments.csv")
vle = pd.read_csv(DATA / "vle.csv")


# ══════════════════════════════════════════════════════════════════
# FIG DS-1: ER Diyagramı (Entity-Relationship)
# ══════════════════════════════════════════════════════════════════
def fig_ds1_er_diagram():
    fig, ax = plt.subplots(figsize=(14, 9))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.axis("off")

    table_style = dict(boxstyle="round,pad=0.4", linewidth=2)
    colors = {
        "courses": "#3B82F6",
        "assessments": "#8B5CF6",
        "vle": "#06B6D4",
        "studentInfo": "#EF4444",
        "studentRegistration": "#F59E0B",
        "studentAssessment": "#10B981",
        "studentVle": "#EC4899",
    }

    tables = {
        "courses": {
            "pos": (1.2, 7.5), "rows": "22", "cols": "3",
            "fields": "code_module  PK\ncode_presentation  PK\nmodule_presentation_length",
        },
        "assessments": {
            "pos": (5.5, 7.5), "rows": "206", "cols": "6",
            "fields": "id_assessment  PK\ncode_module  FK\ncode_presentation  FK\nassessment_type\ndate\nweight",
        },
        "vle": {
            "pos": (10.2, 7.5), "rows": "6.364", "cols": "6",
            "fields": "id_site  PK\ncode_module  FK\ncode_presentation  FK\nactivity_type\nweek_from\nweek_to",
        },
        "studentInfo": {
            "pos": (1.2, 3.5), "rows": "32.593", "cols": "12",
            "fields": "code_module  PK\ncode_presentation  PK\nid_student  PK\ngender\nregion\nhighest_education\nimd_band\nage_band\nnum_of_prev_attempts\nstudied_credits\ndisability\nfinal_result  TARGET",
        },
        "studentRegistration": {
            "pos": (5.5, 3.2), "rows": "32.593", "cols": "5",
            "fields": "code_module  PK/FK\ncode_presentation  PK/FK\nid_student  PK/FK\ndate_registration\ndate_unregistration",
        },
        "studentAssessment": {
            "pos": (9.5, 3.2), "rows": "173.912", "cols": "5",
            "fields": "id_assessment  PK/FK\nid_student  PK/FK\ndate_submitted\nis_banked\nscore",
        },
        "studentVle": {
            "pos": (12.0, 3.2), "rows": "10.655.280", "cols": "6",
            "fields": "code_module  PK/FK\ncode_presentation  PK/FK\nid_student  PK/FK\nid_site  FK\ndate\nsum_click",
        },
    }

    for name, info in tables.items():
        x, y = info["pos"]
        color = colors[name]

        header_box = FancyBboxPatch((x - 1.1, y + 0.05), 2.2, 0.55,
                                     boxstyle="round,pad=0.08", facecolor=color,
                                     edgecolor=color, linewidth=2)
        ax.add_patch(header_box)

        n_lines = len(info["fields"].split("\n"))
        body_h = n_lines * 0.22 + 0.15
        body_box = FancyBboxPatch((x - 1.1, y - body_h), 2.2, body_h,
                                   boxstyle="round,pad=0.08", facecolor="white",
                                   edgecolor=color, linewidth=1.5)
        ax.add_patch(body_box)

        ax.text(x, y + 0.32, name, ha="center", va="center",
                fontsize=10, fontweight="bold", color="white", family="monospace")
        ax.text(x, y + 0.12, f"{info['rows']} satır × {info['cols']} sütun",
                ha="center", va="center", fontsize=7, color="white", alpha=0.9)

        for i, line in enumerate(info["fields"].split("\n")):
            yy = y - 0.18 - i * 0.22
            parts = line.split("  ")
            fname = parts[0]
            ftype = parts[1] if len(parts) > 1 else ""

            if "TARGET" in ftype:
                ax.text(x - 0.95, yy, fname, fontsize=7.5, va="center",
                        fontweight="bold", color="#EF4444", family="monospace")
                ax.text(x + 0.95, yy, "TARGET", fontsize=6, va="center",
                        ha="right", color="#EF4444", fontweight="bold")
            elif "PK" in ftype:
                ax.text(x - 0.95, yy, fname, fontsize=7.5, va="center",
                        fontweight="bold", color="#1F2937", family="monospace")
                ax.text(x + 0.95, yy, ftype, fontsize=6, va="center",
                        ha="right", color="#6B7280", style="italic")
            else:
                ax.text(x - 0.95, yy, fname, fontsize=7.5, va="center",
                        color="#374151", family="monospace")

    def draw_arrow(start, end, label="", color="#9CA3AF"):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5,
                                   connectionstyle="arc3,rad=0.1"))
        mid_x = (start[0] + end[0]) / 2
        mid_y = (start[1] + end[1]) / 2
        if label:
            ax.text(mid_x, mid_y + 0.15, label, ha="center", fontsize=7,
                    color=color, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="white",
                              edgecolor=color, alpha=0.9))

    draw_arrow((1.2, 7.0), (1.2, 6.2), "1:N", colors["courses"])
    draw_arrow((2.3, 7.3), (4.4, 7.3), "1:N", colors["assessments"])
    draw_arrow((2.3, 7.6), (9.1, 7.6), "1:N", colors["vle"])

    draw_arrow((2.3, 3.5), (4.4, 3.5), "1:1", colors["studentRegistration"])
    draw_arrow((5.5, 6.8), (5.5, 5.5), "", colors["assessments"])

    draw_arrow((2.3, 3.2), (8.4, 3.2), "1:N", colors["studentAssessment"])
    draw_arrow((2.3, 2.9), (10.9, 2.9), "1:N", colors["studentVle"])

    draw_arrow((9.5, 5.0), (9.5, 5.5), "", colors["studentAssessment"])
    draw_arrow((12.0, 5.0), (12.0, 5.5), "", colors["studentVle"])

    ax.text(7, 8.7, "Şekil DS-1. OULAD Veri Seti — Varlık-İlişki (ER) Diyagramı",
            ha="center", fontsize=13, fontweight="bold")
    ax.text(7, 8.35, "7 tablo  |  32.593 öğrenci-ders kaydı  |  10,6M+ VLE etkileşimi  |  173K+ değerlendirme",
            ha="center", fontsize=9, color="#6B7280")

    legend_items = [mpatches.Patch(facecolor=c, label=n, edgecolor=c)
                    for n, c in colors.items()]
    ax.legend(handles=legend_items, loc="lower center", ncol=4, fontsize=8,
              framealpha=0.9, bbox_to_anchor=(0.5, -0.02))

    fig.savefig(OUT / "fig_ds1_er_diagram.png")
    fig.savefig(OUT / "fig_ds1_er_diagram.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-1: ER Diagram")


# ══════════════════════════════════════════════════════════════════
# FIG DS-2: Hedef Değişken Dağılımı (final_result)
# ══════════════════════════════════════════════════════════════════
def fig_ds2_target_distribution():
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # (a) 4-sınıf
    ax = axes[0]
    counts = si["final_result"].value_counts()
    order = ["Pass", "Distinction", "Withdrawn", "Fail"]
    vals = [counts[k] for k in order]
    labels_tr = ["Geçti", "Onur Derecesi", "Çekildi", "Kaldı"]
    clrs = ["#10B981", "#3B82F6", "#F59E0B", "#EF4444"]
    bars = ax.bar(labels_tr, vals, color=clrs, edgecolor="white", linewidth=0.5)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 200,
                f"{v:,}\n(%{v/sum(vals)*100:.1f})", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("Öğrenci-Ders Kaydı")
    ax.set_title("(a) Orijinal 4 Sınıf", fontweight="bold")
    ax.set_ylim(0, max(vals) * 1.2)

    # (b) İkili hedef
    ax = axes[1]
    safe = counts["Pass"] + counts["Distinction"]
    risk = counts["Withdrawn"] + counts["Fail"]
    vals2 = [safe, risk]
    labels2 = ["Safe\n(Pass + Distinction)", "At-Risk\n(Withdrawn + Fail)"]
    clrs2 = ["#10B981", "#EF4444"]
    bars = ax.bar(labels2, vals2, color=clrs2, edgecolor="white", linewidth=0.5, width=0.5)
    for bar, v in zip(bars, vals2):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 300,
                f"{v:,}\n(%{v/sum(vals2)*100:.1f})", ha="center", fontsize=10, fontweight="bold")
    ax.set_ylabel("Öğrenci-Ders Kaydı")
    ax.set_title("(b) İkili Hedef Değişken", fontweight="bold")
    ax.set_ylim(0, max(vals2) * 1.25)

    # (c) Pasta
    ax = axes[2]
    wedges, texts, autotexts = ax.pie(vals2, labels=["Safe\n(47.2%)", "At-Risk\n(52.8%)"],
                                       colors=clrs2, autopct="%1.1f%%", startangle=90,
                                       textprops=dict(fontsize=11, fontweight="bold"),
                                       wedgeprops=dict(edgecolor="white", linewidth=2))
    for at in autotexts:
        at.set_color("white")
        at.set_fontweight("bold")
    ax.set_title("(c) Sınıf Dengesi", fontweight="bold")

    fig.suptitle("Şekil DS-2. Hedef Değişken Dağılımı (final_result → at_risk)",
                 fontweight="bold", fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds2_target_distribution.png")
    fig.savefig(OUT / "fig_ds2_target_distribution.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-2: Target Distribution")


# ══════════════════════════════════════════════════════════════════
# FIG DS-3: Demografik Dağılımlar (4 subplot)
# ══════════════════════════════════════════════════════════════════
def fig_ds3_demographics():
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    # (a) Cinsiyet
    ax = axes[0, 0]
    gc = si.groupby(["gender", "final_result"]).size().unstack(fill_value=0)
    gc = gc[["Pass", "Distinction", "Withdrawn", "Fail"]]
    gc.index = ["Kadın", "Erkek"]
    gc.columns = ["Geçti", "Onur", "Çekildi", "Kaldı"]
    gc.plot(kind="bar", stacked=True, ax=ax, color=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
            edgecolor="white", linewidth=0.5)
    ax.set_title("(a) Cinsiyet × Sonuç", fontweight="bold")
    ax.set_ylabel("Kayıt Sayısı")
    ax.legend(fontsize=8, loc="upper right")
    ax.tick_params(axis="x", rotation=0)

    # (b) Yaş bandı
    ax = axes[0, 1]
    ac = si.groupby(["age_band", "final_result"]).size().unstack(fill_value=0)
    ac = ac.loc[["0-35", "35-55", "55<="], ["Pass", "Distinction", "Withdrawn", "Fail"]]
    ac.index = ["0–35", "35–55", "55+"]
    ac.columns = ["Geçti", "Onur", "Çekildi", "Kaldı"]
    ac.plot(kind="bar", stacked=True, ax=ax, color=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
            edgecolor="white", linewidth=0.5)
    ax.set_title("(b) Yaş Bandı × Sonuç", fontweight="bold")
    ax.set_ylabel("Kayıt Sayısı")
    ax.legend(fontsize=8, loc="upper right")
    ax.tick_params(axis="x", rotation=0)

    # (c) Eğitim düzeyi
    ax = axes[1, 0]
    ed_order = ["Post Graduate Qualification", "HE Qualification", "A Level or Equivalent",
                "Lower Than A Level", "No Formal quals"]
    ed_labels = ["Lisansüstü", "Yükseköğretim", "A-Level / Denk", "A-Level Altı", "Belgesiz"]
    ec = si.groupby(["highest_education", "final_result"]).size().unstack(fill_value=0)
    ec = ec.loc[ed_order, ["Pass", "Distinction", "Withdrawn", "Fail"]]
    ec.index = ed_labels
    ec.columns = ["Geçti", "Onur", "Çekildi", "Kaldı"]
    ec.plot(kind="barh", stacked=True, ax=ax, color=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
            edgecolor="white", linewidth=0.5)
    ax.set_title("(c) Eğitim Düzeyi × Sonuç", fontweight="bold")
    ax.set_xlabel("Kayıt Sayısı")
    ax.legend(fontsize=8, loc="lower right")

    # (d) Modül dağılımı
    ax = axes[1, 1]
    mc = si.groupby(["code_module", "final_result"]).size().unstack(fill_value=0)
    mc = mc[["Pass", "Distinction", "Withdrawn", "Fail"]]
    mc.columns = ["Geçti", "Onur", "Çekildi", "Kaldı"]
    mc.plot(kind="bar", stacked=True, ax=ax, color=["#10B981", "#3B82F6", "#F59E0B", "#EF4444"],
            edgecolor="white", linewidth=0.5)
    ax.set_title("(d) Modül × Sonuç", fontweight="bold")
    ax.set_ylabel("Kayıt Sayısı")
    ax.legend(fontsize=8, loc="upper right")
    ax.tick_params(axis="x", rotation=0)

    fig.suptitle("Şekil DS-3. Demografik Değişkenlerin Sonuç Bazlı Dağılımı",
                 fontweight="bold", fontsize=13, y=1.01)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds3_demographics.png")
    fig.savefig(OUT / "fig_ds3_demographics.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-3: Demographics")


# ══════════════════════════════════════════════════════════════════
# FIG DS-4: VLE Etkileşim Dağılımları
# ══════════════════════════════════════════════════════════════════
def fig_ds4_vle_distributions():
    student_clicks = sv.groupby(["code_module", "code_presentation", "id_student"]).agg(
        total_clicks=("sum_click", "sum"),
        total_days=("date", "nunique"),
        total_resources=("id_site", "nunique"),
    ).reset_index()

    merged = student_clicks.merge(si[["code_module", "code_presentation", "id_student", "final_result"]],
                                   on=["code_module", "code_presentation", "id_student"])
    merged["at_risk"] = merged["final_result"].isin(["Withdrawn", "Fail"])

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, (col, title, xlabel) in zip(axes, [
        ("total_clicks", "(a) Toplam Tıklama", "Toplam Tıklama Sayısı"),
        ("total_days", "(b) Aktif Gün Sayısı", "Farklı Gün Sayısı"),
        ("total_resources", "(c) Erişilen Kaynak", "Benzersiz Kaynak Sayısı"),
    ]):
        safe = merged[~merged["at_risk"]][col]
        risk = merged[merged["at_risk"]][col]

        upper = min(safe.quantile(0.98), risk.quantile(0.98))
        bins = np.linspace(0, upper, 50)

        ax.hist(safe, bins=bins, alpha=0.65, color="#10B981", label="Safe", density=True, edgecolor="white", linewidth=0.3)
        ax.hist(risk, bins=bins, alpha=0.65, color="#EF4444", label="At-Risk", density=True, edgecolor="white", linewidth=0.3)

        ax.axvline(safe.median(), color="#10B981", linestyle="--", linewidth=1.5, alpha=0.8)
        ax.axvline(risk.median(), color="#EF4444", linestyle="--", linewidth=1.5, alpha=0.8)

        ax.text(safe.median(), ax.get_ylim()[1] * 0.95, f"med={safe.median():.0f}",
                ha="left", fontsize=8, color="#10B981", fontweight="bold")
        ax.text(risk.median(), ax.get_ylim()[1] * 0.85, f"med={risk.median():.0f}",
                ha="left", fontsize=8, color="#EF4444", fontweight="bold")

        ax.set_title(title, fontweight="bold")
        ax.set_xlabel(xlabel)
        ax.set_ylabel("Yoğunluk")
        ax.legend(fontsize=9)

    fig.suptitle("Şekil DS-4. VLE Etkileşim Dağılımları — Safe vs At-Risk",
                 fontweight="bold", fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds4_vle_distributions.png")
    fig.savefig(OUT / "fig_ds4_vle_distributions.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-4: VLE Distributions")


# ══════════════════════════════════════════════════════════════════
# FIG DS-5: Assessment Puan Dağılımı (boxplot)
# ══════════════════════════════════════════════════════════════════
def fig_ds5_assessment_scores():
    merged_sa = sa.merge(assessments[["id_assessment", "code_module", "code_presentation", "assessment_type"]],
                          on="id_assessment")
    merged_sa = merged_sa.merge(si[["code_module", "code_presentation", "id_student", "final_result"]],
                                 on=["code_module", "code_presentation", "id_student"], how="left")
    merged_sa = merged_sa.dropna(subset=["score", "final_result"])
    merged_sa["risk_label"] = merged_sa["final_result"].map({
        "Pass": "Safe", "Distinction": "Safe", "Withdrawn": "At-Risk", "Fail": "At-Risk"
    })

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # (a) Genel skor dağılımı
    ax = axes[0]
    safe_scores = merged_sa[merged_sa["risk_label"] == "Safe"]["score"]
    risk_scores = merged_sa[merged_sa["risk_label"] == "At-Risk"]["score"]
    bp = ax.boxplot([safe_scores, risk_scores], labels=["Safe", "At-Risk"],
                    patch_artist=True, widths=0.5,
                    medianprops=dict(color="black", linewidth=2))
    bp["boxes"][0].set_facecolor("#10B981")
    bp["boxes"][0].set_alpha(0.6)
    bp["boxes"][1].set_facecolor("#EF4444")
    bp["boxes"][1].set_alpha(0.6)
    ax.set_ylabel("Puan")
    ax.set_title("(a) Genel Puan Dağılımı", fontweight="bold")
    ax.text(1, safe_scores.median() + 2, f"med={safe_scores.median():.0f}", ha="center", fontsize=9, fontweight="bold")
    ax.text(2, risk_scores.median() + 2, f"med={risk_scores.median():.0f}", ha="center", fontsize=9, fontweight="bold")

    # (b) Assessment türüne göre
    ax = axes[1]
    types = ["TMA", "CMA"]
    data_safe = [merged_sa[(merged_sa["risk_label"] == "Safe") & (merged_sa["assessment_type"] == t)]["score"] for t in types]
    data_risk = [merged_sa[(merged_sa["risk_label"] == "At-Risk") & (merged_sa["assessment_type"] == t)]["score"] for t in types]

    positions_s = [1, 3]
    positions_r = [1.6, 3.6]
    bp1 = ax.boxplot(data_safe, positions=positions_s, widths=0.4, patch_artist=True,
                     medianprops=dict(color="black", linewidth=2))
    bp2 = ax.boxplot(data_risk, positions=positions_r, widths=0.4, patch_artist=True,
                     medianprops=dict(color="black", linewidth=2))
    for box in bp1["boxes"]:
        box.set_facecolor("#10B981")
        box.set_alpha(0.6)
    for box in bp2["boxes"]:
        box.set_facecolor("#EF4444")
        box.set_alpha(0.6)
    ax.set_xticks([1.3, 3.3])
    ax.set_xticklabels(["TMA", "CMA"])
    ax.set_ylabel("Puan")
    ax.set_title("(b) TMA vs CMA Puanları", fontweight="bold")
    ax.legend([bp1["boxes"][0], bp2["boxes"][0]], ["Safe", "At-Risk"], fontsize=9, loc="lower left")

    # (c) Geç teslim analizi
    ax = axes[2]
    merged_sa2 = sa.merge(assessments[["id_assessment", "code_module", "code_presentation", "date"]],
                           on="id_assessment", suffixes=("", "_due"))
    merged_sa2 = merged_sa2.merge(si[["code_module", "code_presentation", "id_student", "final_result"]],
                                    on=["code_module", "code_presentation", "id_student"], how="left")
    merged_sa2 = merged_sa2.dropna(subset=["date", "final_result"])
    merged_sa2["delta"] = merged_sa2["date"] - merged_sa2["date_submitted"]
    merged_sa2["risk_label"] = merged_sa2["final_result"].map({
        "Pass": "Safe", "Distinction": "Safe", "Withdrawn": "At-Risk", "Fail": "At-Risk"
    })

    safe_delta = merged_sa2[merged_sa2["risk_label"] == "Safe"]["delta"].clip(-30, 60)
    risk_delta = merged_sa2[merged_sa2["risk_label"] == "At-Risk"]["delta"].clip(-30, 60)

    bins = np.linspace(-30, 60, 50)
    ax.hist(safe_delta, bins=bins, alpha=0.6, color="#10B981", label="Safe", density=True, edgecolor="white", linewidth=0.3)
    ax.hist(risk_delta, bins=bins, alpha=0.6, color="#EF4444", label="At-Risk", density=True, edgecolor="white", linewidth=0.3)
    ax.axvline(0, color="black", linestyle="--", linewidth=1.5, alpha=0.5)
    ax.text(0.5, ax.get_ylim()[1] * 0.9, "Son tarih →", fontsize=8, color="#666")
    ax.set_xlabel("Teslim Farkı (gün, pozitif = erken)")
    ax.set_ylabel("Yoğunluk")
    ax.set_title("(c) Teslim Zamanlaması", fontweight="bold")
    ax.legend(fontsize=9)

    fig.suptitle("Şekil DS-5. Değerlendirme Puanı ve Teslim Dağılımları — Safe vs At-Risk",
                 fontweight="bold", fontsize=13, y=1.02)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds5_assessment_scores.png")
    fig.savefig(OUT / "fig_ds5_assessment_scores.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-5: Assessment Scores")


# ══════════════════════════════════════════════════════════════════
# FIG DS-6: VLE Aktivite Türü Dağılımı
# ══════════════════════════════════════════════════════════════════
def fig_ds6_activity_types():
    act = sv.merge(vle[["id_site", "activity_type"]], on="id_site")
    act_counts = act.groupby("activity_type")["sum_click"].sum().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(9, 7))
    colors = plt.cm.viridis(np.linspace(0.2, 0.9, len(act_counts)))
    bars = ax.barh(act_counts.index, act_counts.values, color=colors, edgecolor="white", linewidth=0.3)

    for bar, val in zip(bars, act_counts.values):
        if val > act_counts.max() * 0.05:
            ax.text(bar.get_width() + act_counts.max() * 0.01, bar.get_y() + bar.get_height()/2,
                    f"{val:,.0f}", va="center", fontsize=8, color="#374151")

    ax.set_xlabel("Toplam Tıklama Sayısı")
    ax.set_title("Şekil DS-6. VLE Aktivite Türüne Göre Toplam Etkileşim",
                 fontweight="bold", fontsize=12, pad=12)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if x >= 1e6 else f"{x/1e3:.0f}K"))
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds6_activity_types.png")
    fig.savefig(OUT / "fig_ds6_activity_types.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-6: Activity Types")


import matplotlib.ticker as mticker


# ══════════════════════════════════════════════════════════════════
# FIG DS-7: Zaman Kesiti ve Veri Erişilebilirliği
# ══════════════════════════════════════════════════════════════════
def fig_ds7_cutoff_data_availability():
    fig, ax = plt.subplots(figsize=(12, 5))

    cutoffs = [7, 14, 30, 60]
    cutoff_colors = ["#EF4444", "#F59E0B", "#10B981", "#3B82F6"]

    # VLE erişilebilirlik
    total_students = len(si)
    vle_students = sv.groupby(["code_module", "code_presentation", "id_student"])["date"].max().reset_index()
    vle_merged = vle_students.merge(si[["code_module", "code_presentation", "id_student"]])

    # Assessment erişilebilirlik
    sa_dates = sa.merge(assessments[["id_assessment", "code_module", "code_presentation"]],
                         on="id_assessment")

    vle_pcts = []
    sa_pcts = []
    for c in cutoffs:
        vle_before = sv[sv["date"] <= c].groupby(["code_module", "code_presentation", "id_student"]).size().reset_index()
        vle_pct = len(vle_before) / total_students * 100
        vle_pcts.append(vle_pct)

        sa_before = sa[sa["date_submitted"] <= c]
        sa_students = sa_before.merge(assessments[["id_assessment", "code_module", "code_presentation"]],
                                       on="id_assessment")
        sa_unique = sa_students.groupby(["code_module", "code_presentation", "id_student"]).size().reset_index()
        sa_pct = len(sa_unique) / total_students * 100
        sa_pcts.append(sa_pct)

    x = np.arange(len(cutoffs))
    width = 0.3

    bars1 = ax.bar(x - width/2, vle_pcts, width, label="VLE Erişimi Olan", color="#3B82F6",
                   edgecolor="white", linewidth=0.5)
    bars2 = ax.bar(x + width/2, sa_pcts, width, label="Assessment Teslimi Olan", color="#F59E0B",
                   edgecolor="white", linewidth=0.5)

    for bar, val in zip(bars1, vle_pcts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"%{val:.1f}", ha="center", fontsize=9, fontweight="bold", color="#3B82F6")
    for bar, val in zip(bars2, sa_pcts):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"%{val:.1f}", ha="center", fontsize=9, fontweight="bold", color="#F59E0B")

    ax.set_xticks(x)
    ax.set_xticklabels([f"Gün {c}" for c in cutoffs], fontsize=12, fontweight="bold")
    ax.set_ylabel("Öğrenci Yüzdesi (%)")
    ax.set_ylim(0, 105)
    ax.legend(fontsize=10, loc="upper left")
    ax.set_title("Şekil DS-7. Zaman Kesitine Göre Veri Erişilebilirliği",
                 fontweight="bold", fontsize=12, pad=12)
    fig.tight_layout()
    fig.savefig(OUT / "fig_ds7_cutoff_data_availability.png")
    fig.savefig(OUT / "fig_ds7_cutoff_data_availability.pdf")
    plt.close(fig)
    print("  ✓ Fig DS-7: Cutoff Data Availability")


# ══════════════════════════════════════════════════════════════════
# TABLE DS-1: Tablo Yapıları Özet Tablosu
# ══════════════════════════════════════════════════════════════════
def table_ds1_table_structures():
    rows = [
        ("courses", 22, 3, "code_module, code_presentation", "—",
         "Modül ve sunum bilgileri (7 modül × 4 dönem). module_presentation_length: ders süresi (gün)."),
        ("assessments", 206, 6, "id_assessment", "code_module, code_presentation",
         "Değerlendirme tanımları. assessment_type ∈ {TMA, CMA, Exam}. weight: ağırlık yüzdesi. date: gün."),
        ("vle", "6.364", 6, "id_site", "code_module, code_presentation",
         "VLE kaynakları. activity_type: 20 farklı kaynak türü (oucontent, forumng, vb.). week_from/to: hafta aralığı."),
        ("studentInfo", "32.593", 12, "code_module, code_presentation, id_student", "—",
         "Öğrenci demografik bilgileri. gender, region (13), highest_education (5), imd_band (10), age_band (3), disability. final_result: HEDEF."),
        ("studentRegistration", "32.593", 5, "code_module, code_presentation, id_student", "—",
         "Kayıt/çekilme tarihleri. date_registration: ders başlangıcına göre gün. date_unregistration: çekilme günü (%69 null)."),
        ("studentAssessment", "173.912", 5, "id_assessment, id_student", "id_assessment",
         "Öğrenci değerlendirme sonuçları. score [0–100] (173 null). date_submitted: teslim günü. is_banked: aktarma."),
        ("studentVle", "10.655.280", 6, "code_module, code_presentation, id_student, id_site, date", "id_site",
         "VLE tıklama günlüğü. sum_click: günlük tıklama. date: ders başlangıcına göre gün (negatif = ders öncesi)."),
    ]

    df = pd.DataFrame(rows, columns=["Tablo", "Satır", "Sütun", "Birincil Anahtar (PK)", "Yabancı Anahtar (FK)", "Açıklama"])
    df.to_csv(OUT / "table_ds1_table_structures.csv", index=False, encoding="utf-8-sig")

    latex = df.to_latex(index=False, escape=True, column_format="lrrllp{7cm}",
                        caption="OULAD Veri Seti Tablo Yapıları",
                        label="tab:oulad_tables")
    with open(OUT / "table_ds1_table_structures.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table DS-1: Table Structures (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# TABLE DS-2: Sütun Detayları (Her sütun için)
# ══════════════════════════════════════════════════════════════════
def table_ds2_column_details():
    all_cols = []

    def add(table, col, dtype, nunique, nulls, desc, sample=""):
        all_cols.append((table, col, dtype, nunique, nulls, desc, sample))

    # courses
    add("courses", "code_module", "Kategorik", 7, 0, "Modül kodu", "AAA, BBB, CCC, …")
    add("courses", "code_presentation", "Kategorik", 4, 0, "Sunum dönemi", "2013B, 2013J, 2014B, 2014J")
    add("courses", "module_presentation_length", "Sayısal", 7, 0, "Ders süresi (gün)", "234–269")

    # assessments
    add("assessments", "id_assessment", "Sayısal (PK)", 206, 0, "Değerlendirme kimliği", "1752–32580")
    add("assessments", "assessment_type", "Kategorik", 3, 0, "Değerlendirme türü", "TMA, CMA, Exam")
    add("assessments", "date", "Sayısal", 74, 11, "Son teslim günü (0 = ders başlangıcı)", "19–261 (Exam=null)")
    add("assessments", "weight", "Sayısal", 24, 0, "Puan ağırlığı (%)", "5–100")

    # vle
    add("vle", "id_site", "Sayısal (PK)", "6.364", 0, "VLE kaynak kimliği", "—")
    add("vle", "activity_type", "Kategorik", 20, 0, "Kaynak türü", "oucontent, forumng, homepage, …")
    add("vle", "week_from / week_to", "Sayısal", 30, "5.243", "Kaynak erişim hafta aralığı", "—")

    # studentInfo
    add("studentInfo", "id_student", "Sayısal", "28.785", 0, "Öğrenci kimliği", "—")
    add("studentInfo", "gender", "Kategorik", 2, 0, "Cinsiyet", "M (%54,8), F (%45,2)")
    add("studentInfo", "region", "Kategorik", 13, 0, "Coğrafi bölge", "Scotland, London Region, …")
    add("studentInfo", "highest_education", "Kategorik", 5, 0, "En yüksek eğitim", "A Level (%43), Lower (%40), …")
    add("studentInfo", "imd_band", "Kategorik", 10, "1.111", "Yoksunluk endeksi bandı", "0–10% … 90–100%")
    add("studentInfo", "age_band", "Kategorik", 3, 0, "Yaş bandı", "0–35 (%70,4), 35–55 (%28,9), 55+ (%0,7)")
    add("studentInfo", "num_of_prev_attempts", "Sayısal", 7, 0, "Önceki deneme sayısı", "0–6")
    add("studentInfo", "studied_credits", "Sayısal", 61, 0, "Alınan kredi", "30–720")
    add("studentInfo", "disability", "Kategorik", 2, 0, "Engellilik", "N (%90,3), Y (%9,7)")
    add("studentInfo", "final_result", "Kategorik", 4, 0, "HEDEF — Ders sonucu", "Pass, Distinction, Withdrawn, Fail")

    # studentRegistration
    add("studentRegistration", "date_registration", "Sayısal", 332, 45, "Kayıt günü (0 = ders başlangıcı)", "–334 … +124")
    add("studentRegistration", "date_unregistration", "Sayısal", 416, "22.521", "Çekilme günü", "null = çekilmedi")

    # studentAssessment
    add("studentAssessment", "date_submitted", "Sayısal", 312, 0, "Teslim günü", "–18 … 274")
    add("studentAssessment", "is_banked", "İkili", 2, 0, "Önceki dönemden aktarıldı mı", "0 (%96,7), 1 (%3,3)")
    add("studentAssessment", "score", "Sayısal", 101, 173, "Puan [0–100]", "0–100")

    # studentVle
    add("studentVle", "date", "Sayısal", 295, 0, "Etkileşim günü", "–25 … 269")
    add("studentVle", "sum_click", "Sayısal", 498, 0, "Günlük tıklama sayısı", "1–3436")

    df = pd.DataFrame(all_cols, columns=["Tablo", "Sütun", "Veri Tipi", "Benzersiz Değer", "Null Sayısı", "Açıklama", "Örnek Değerler"])
    df.to_csv(OUT / "table_ds2_column_details.csv", index=False, encoding="utf-8-sig")

    latex = df.to_latex(index=False, escape=True, column_format="llllrlp{4cm}",
                        caption="OULAD Veri Seti — Sütun Detayları",
                        label="tab:oulad_columns",
                        longtable=True)
    with open(OUT / "table_ds2_column_details.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table DS-2: Column Details (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# TABLE DS-3: Tanımlayıcı İstatistikler
# ══════════════════════════════════════════════════════════════════
def table_ds3_descriptive_stats():
    student_agg = sv.groupby(["code_module", "code_presentation", "id_student"]).agg(
        total_clicks=("sum_click", "sum"),
        active_days=("date", "nunique"),
        resources=("id_site", "nunique"),
    ).reset_index()

    sa_agg = sa.groupby("id_student").agg(
        n_submissions=("id_assessment", "count"),
        mean_score=("score", "mean"),
    ).reset_index()

    rows = [
        ("Öğrenci-Ders Kaydı", f"{len(si):,}", "", "", "", ""),
        ("Benzersiz Öğrenci", f"{si['id_student'].nunique():,}", "", "", "", ""),
        ("Modül", f"{si['code_module'].nunique()}", "", "", "", ""),
        ("Dönem", f"{si['code_presentation'].nunique()}", "", "", "", ""),
        ("VLE Etkileşim Satırı", f"{len(sv):,}", "", "", "", ""),
        ("Değerlendirme Satırı", f"{len(sa):,}", "", "", "", ""),
        ("—", "—", "—", "—", "—", "—"),
        ("Toplam Tıklama / öğrenci", f"{student_agg['total_clicks'].mean():.0f}",
         f"{student_agg['total_clicks'].median():.0f}",
         f"{student_agg['total_clicks'].std():.0f}",
         f"{student_agg['total_clicks'].min()}", f"{student_agg['total_clicks'].max():,}"),
        ("Aktif Gün / öğrenci", f"{student_agg['active_days'].mean():.1f}",
         f"{student_agg['active_days'].median():.0f}",
         f"{student_agg['active_days'].std():.1f}",
         f"{student_agg['active_days'].min()}", f"{student_agg['active_days'].max()}"),
        ("Kaynak / öğrenci", f"{student_agg['resources'].mean():.1f}",
         f"{student_agg['resources'].median():.0f}",
         f"{student_agg['resources'].std():.1f}",
         f"{student_agg['resources'].min()}", f"{student_agg['resources'].max()}"),
        ("Teslim / öğrenci", f"{sa_agg['n_submissions'].mean():.1f}",
         f"{sa_agg['n_submissions'].median():.0f}",
         f"{sa_agg['n_submissions'].std():.1f}",
         f"{sa_agg['n_submissions'].min()}", f"{sa_agg['n_submissions'].max()}"),
        ("Ort. Puan / öğrenci", f"{sa_agg['mean_score'].mean():.1f}",
         f"{sa_agg['mean_score'].median():.1f}",
         f"{sa_agg['mean_score'].std():.1f}",
         f"{sa_agg['mean_score'].min():.0f}", f"{sa_agg['mean_score'].max():.0f}"),
    ]

    df = pd.DataFrame(rows, columns=["Değişken", "Ortalama / Değer", "Medyan", "Std.", "Min", "Maks"])
    df.to_csv(OUT / "table_ds3_descriptive_stats.csv", index=False, encoding="utf-8-sig")

    latex = df.to_latex(index=False, escape=True, column_format="lrrrrr",
                        caption="OULAD Veri Seti — Tanımlayıcı İstatistikler",
                        label="tab:descriptive")
    with open(OUT / "table_ds3_descriptive_stats.tex", "w", encoding="utf-8") as f:
        f.write(latex)

    print("  ✓ Table DS-3: Descriptive Statistics (CSV + LaTeX)")


# ══════════════════════════════════════════════════════════════════
# RUN ALL
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n📊 Veri seti yapısı görselleri üretiliyor...\n")

    print("─── GÖRSELLER ───")
    fig_ds1_er_diagram()
    fig_ds2_target_distribution()
    fig_ds3_demographics()
    fig_ds4_vle_distributions()
    fig_ds5_assessment_scores()
    fig_ds6_activity_types()
    fig_ds7_cutoff_data_availability()

    print("\n─── TABLOLAR ───")
    table_ds1_table_structures()
    table_ds2_column_details()
    table_ds3_descriptive_stats()

    print(f"\n✅ Tamamlandı! Çıktılar: {OUT}/")
    print(f"   PNG/PDF: 7 figür (DS-1 ~ DS-7)")
    print(f"   CSV/LaTeX: 3 tablo (DS-1 ~ DS-3)")
