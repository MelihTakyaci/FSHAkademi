"""
OULAD Multi-Cutoff Early Warning Experiment
============================================
Evaluates at-risk prediction at Day 7, 14, 30, 60 using leakage-safe
feature engineering. Compares Dummy, LogReg, RF, XGBoost (default),
and XGBoost (Tuned) across all cutoffs.

Outputs:
  - outputs/oulad_metrics/multicutoff_metrics.csv
  - outputs/oulad_metrics/confusion_matrices.csv
  - outputs/oulad_figures/cutoff_auc_comparison.png
  - outputs/oulad_figures/cutoff_atrisk_recall_comparison.png
  - outputs/oulad_figures/cutoff_pr_auc_comparison.png
  - models/oulad_xgboost_day30.pkl
  - models/oulad_xgboost_day30_metadata.json

Usage:
    python3 scripts/oulad_multicutoff_experiment.py
"""
import sys
import time
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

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

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

CUTOFF_DAYS = [7, 14, 30, 60]
RANDOM_STATE = 42
TEST_SIZE = 0.20
N_CV_FOLDS = 5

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

OUT_METRICS = PROJECT_ROOT / "outputs" / "oulad_metrics"
OUT_FIGURES = PROJECT_ROOT / "outputs" / "oulad_figures"
OUT_MODELS = PROJECT_ROOT / "models"


# ──────────────────────────────────────────────────────────
# 1. Dataset Builder (generalized cutoff)
# ──────────────────────────────────────────────────────────

def build_cutoff_dataset(cutoff_day: int):
    from src.features.temporal import build_temporal_features
    from src.features.assessment import build_assessment_features
    from src.features.demographic import build_demographic_features
    from src.data.loaders import load_target

    grp = ["id_student", "code_module", "code_presentation"]

    target = load_target()
    temporal = build_temporal_features(cutoff_day=cutoff_day)
    assessment = build_assessment_features(cutoff_day=cutoff_day)
    demographic = build_demographic_features()

    merged = target.merge(demographic, on=grp, how="left")
    merged = merged.merge(temporal, on=grp, how="left")
    merged = merged.merge(assessment, on=grp, how="left")

    if "imd_band_ord" in merged.columns:
        merged["imd_band_ord"] = merged["imd_band_ord"].astype("float64")

    feature_cols = [c for c in merged.columns if c not in grp + ["at_risk"]]
    merged[feature_cols] = merged[feature_cols].apply(pd.to_numeric, errors="coerce")
    merged[feature_cols] = merged[feature_cols].fillna(0)

    X = merged[feature_cols]
    y = merged["at_risk"]

    return X, y, feature_cols


# ──────────────────────────────────────────────────────────
# 2. Leakage Audit
# ──────────────────────────────────────────────────────────

def leakage_audit(cutoff_day: int) -> dict:
    from src.data.loaders import load_student_vle, load_student_assessment, load_assessments

    sv = load_student_vle(columns=["id_student", "code_module", "code_presentation", "date"])
    sa = load_student_assessment()
    assess = load_assessments()

    sa_m = sa.merge(
        assess[["id_assessment", "code_module", "code_presentation", "date"]],
        on="id_assessment", how="left",
    )

    vle_max = sv[sv["date"] <= cutoff_day]["date"].max()
    vle_post = sv[sv["date"] > cutoff_day].shape[0]

    assess_max = sa_m[sa_m["date_submitted"] <= cutoff_day]["date_submitted"].max()
    assess_post = sa_m[sa_m["date_submitted"] > cutoff_day].shape[0]

    X, y, feature_cols = build_cutoff_dataset(cutoff_day)
    has_final_result = any("final_result" in c for c in feature_cols)

    return {
        "cutoff_day": cutoff_day,
        "vle_max_date_used": int(vle_max) if pd.notna(vle_max) else None,
        "vle_post_cutoff_rows_excluded": int(vle_post),
        "assess_max_submit_date_used": int(assess_max) if pd.notna(assess_max) else None,
        "assess_post_cutoff_rows_excluded": int(assess_post),
        "final_result_in_features": has_final_result,
        "n_features": len(feature_cols),
        "n_samples": len(y),
        "at_risk_ratio": float(y.mean()),
        "leakage_detected": has_final_result,
    }


# ──────────────────────────────────────────────────────────
# 3. OOF Threshold Optimization
# ──────────────────────────────────────────────────────────

def optimize_threshold_oof(model_class, params, X_train, y_train):
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    oof_proba = np.zeros(len(y_train))

    for train_idx, val_idx in cv.split(X_train, y_train):
        X_tr = X_train.iloc[train_idx]
        y_tr = y_train.iloc[train_idx]
        X_val = X_train.iloc[val_idx]
        y_val = y_train.iloc[val_idx]

        model = model_class(**params)
        model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], verbose=False)
        oof_proba[val_idx] = model.predict_proba(X_val)[:, 1]

    thresholds = np.arange(0.30, 0.705, 0.005)
    best_f1, best_thr = 0, 0.5
    for thr in thresholds:
        y_pred = (oof_proba >= thr).astype(int)
        f = f1_score(y_train, y_pred, pos_label=1)
        if f > best_f1:
            best_f1 = f
            best_thr = thr

    return best_thr, best_f1


# ──────────────────────────────────────────────────────────
# 4. Model Definitions
# ──────────────────────────────────────────────────────────

def get_models():
    return [
        {
            "name": "Dummy (Stratified)",
            "needs_scaling": False,
            "model": DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
            "tune_threshold": False,
        },
        {
            "name": "Logistic Regression",
            "needs_scaling": True,
            "model": LogisticRegression(
                max_iter=2000, solver="lbfgs", C=1.0, random_state=RANDOM_STATE,
            ),
            "tune_threshold": False,
        },
        {
            "name": "Random Forest",
            "needs_scaling": False,
            "model": RandomForestClassifier(
                n_estimators=500, max_depth=None, min_samples_leaf=5,
                random_state=RANDOM_STATE, n_jobs=-1,
            ),
            "tune_threshold": False,
        },
        {
            "name": "XGBoost (Default)",
            "needs_scaling": False,
            "model": xgb.XGBClassifier(
                n_estimators=500, max_depth=6, learning_rate=0.1,
                subsample=0.8, colsample_bytree=0.8,
                eval_metric="logloss", random_state=RANDOM_STATE,
                n_jobs=-1, verbosity=0,
            ),
            "tune_threshold": False,
        },
        {
            "name": "XGBoost (Tuned)",
            "needs_scaling": False,
            "model": xgb.XGBClassifier(**TUNED_XGB_PARAMS),
            "tune_threshold": True,
        },
    ]


# ──────────────────────────────────────────────────────────
# 5. Evaluation
# ──────────────────────────────────────────────────────────

def evaluate(y_true, y_proba, threshold=0.5):
    y_pred = (y_proba >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    tn, fp, fn, tp = cm.ravel()

    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "At-risk Recall": recall_score(y_true, y_pred, pos_label=1, zero_division=0),
        "At-risk Precision": precision_score(y_true, y_pred, pos_label=1, zero_division=0),
        "At-risk F1": f1_score(y_true, y_pred, pos_label=1, zero_division=0),
        "Macro-F1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "Balanced Accuracy": balanced_accuracy_score(y_true, y_pred),
        "ROC-AUC": roc_auc_score(y_true, y_proba),
        "PR-AUC": average_precision_score(y_true, y_proba),
        "Threshold": threshold,
        "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
    }


# ──────────────────────────────────────────────────────────
# 6. Main Experiment Loop
# ──────────────────────────────────────────────────────────

def run_experiments():
    all_results = []
    all_cm = []
    leakage_reports = []
    feature_info = {}
    champion_model = None
    champion_meta = None

    for cutoff in CUTOFF_DAYS:
        print(f"\n{'='*70}")
        print(f"  CUTOFF: Day {cutoff}")
        print(f"{'='*70}")

        # Leakage audit
        audit = leakage_audit(cutoff)
        leakage_reports.append(audit)
        print(f"  Leakage audit: {'CLEAN' if not audit['leakage_detected'] else 'WARNING'}")
        print(f"  Samples: {audit['n_samples']} | Features: {audit['n_features']} | At-risk: {audit['at_risk_ratio']:.3f}")

        # Build dataset
        t0 = time.time()
        X, y, feature_cols = build_cutoff_dataset(cutoff)
        build_time = time.time() - t0
        feature_info[cutoff] = feature_cols
        print(f"  Dataset built in {build_time:.1f}s: {X.shape[0]} x {X.shape[1]}")

        # Split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE,
        )

        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        models = get_models()

        for entry in models:
            name = entry["name"]
            model = entry["model"]
            needs_scaling = entry["needs_scaling"]
            tune_threshold = entry["tune_threshold"]

            X_tr = X_train_scaled if needs_scaling else X_train.values
            X_te = X_test_scaled if needs_scaling else X_test.values

            t0 = time.time()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                if hasattr(model, "eval_metric") or "XGBoost" in name:
                    if "Dummy" not in name:
                        model.fit(X_tr, y_train.values)
                    else:
                        model.fit(X_tr, y_train.values)
                else:
                    model.fit(X_tr, y_train.values)
            train_time = time.time() - t0

            y_proba = model.predict_proba(X_te)[:, 1]

            threshold = 0.5
            if tune_threshold:
                print(f"  Optimizing threshold for {name} at Day {cutoff}...")
                threshold, oof_f1 = optimize_threshold_oof(
                    xgb.XGBClassifier, TUNED_XGB_PARAMS,
                    X_train, y_train,
                )
                print(f"    Optimal threshold: {threshold:.3f} (OOF F1={oof_f1:.4f})")

                # Retrain final model on full training set
                model = xgb.XGBClassifier(**TUNED_XGB_PARAMS)
                model.fit(X_tr, y_train.values, eval_set=[(X_te, y_test.values)], verbose=False)
                y_proba = model.predict_proba(X_te)[:, 1]

            metrics = evaluate(y_test.values, y_proba, threshold)
            metrics["Cutoff"] = cutoff
            metrics["Model"] = name
            metrics["Train Time (s)"] = round(train_time, 2)
            metrics["N Features"] = len(feature_cols)
            all_results.append(metrics)

            all_cm.append({
                "Cutoff": cutoff, "Model": name,
                "TP": metrics["TP"], "FP": metrics["FP"],
                "FN": metrics["FN"], "TN": metrics["TN"],
                "Threshold": threshold,
            })

            roc = metrics["ROC-AUC"]
            rec = metrics["At-risk Recall"]
            print(f"    {name:<24s}  AUC={roc:.4f}  Recall={rec:.4f}  F1={metrics['At-risk F1']:.4f}  t={train_time:.2f}s")

            # Save Day 30 tuned XGBoost as champion
            if cutoff == 30 and name == "XGBoost (Tuned)":
                champion_model = model
                champion_meta = {
                    "cutoff_day": 30,
                    "model_name": "XGBoost (Tuned)",
                    "threshold": threshold,
                    "feature_cols": feature_cols,
                    "metrics": {k: v for k, v in metrics.items()
                                if k not in ["TP", "FP", "FN", "TN", "Cutoff", "Model", "Train Time (s)", "N Features"]},
                    "hyperparameters": TUNED_XGB_PARAMS,
                    "n_train": int(X_train.shape[0]),
                    "n_test": int(X_test.shape[0]),
                    "scaler_used": False,
                }

    return all_results, all_cm, leakage_reports, feature_info, champion_model, champion_meta


# ──────────────────────────────────────────────────────────
# 7. Visualization
# ──────────────────────────────────────────────────────────

def create_figures(results_df):
    plt.rcParams.update({
        "figure.dpi": 150,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
    })

    models_order = ["Dummy (Stratified)", "Logistic Regression", "Random Forest",
                    "XGBoost (Default)", "XGBoost (Tuned)"]
    colors = ["#95a5a6", "#3498db", "#2ecc71", "#e67e22", "#e74c3c"]
    markers = ["s", "o", "^", "D", "*"]

    # Figure 1: ROC-AUC comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, model in enumerate(models_order):
        sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
        ax.plot(sub["Cutoff"], sub["ROC-AUC"], marker=markers[i], color=colors[i],
                label=model, linewidth=2, markersize=8)
    ax.set_xlabel("Gözlem Kesiti (Gün)")
    ax.set_ylabel("ROC-AUC")
    ax.set_title("Zaman Kesitine Göre ROC-AUC Karşılaştırması")
    ax.set_xticks(CUTOFF_DAYS)
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.45, 0.95)
    fig.tight_layout()
    fig.savefig(OUT_FIGURES / "cutoff_auc_comparison.png")
    plt.close(fig)

    # Figure 2: At-risk Recall comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, model in enumerate(models_order):
        sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
        ax.plot(sub["Cutoff"], sub["At-risk Recall"], marker=markers[i], color=colors[i],
                label=model, linewidth=2, markersize=8)
    ax.set_xlabel("Gözlem Kesiti (Gün)")
    ax.set_ylabel("At-risk Recall (Duyarlılık)")
    ax.set_title("Zaman Kesitine Göre Risk Altındaki Öğrenci Recall Karşılaştırması")
    ax.set_xticks(CUTOFF_DAYS)
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.3, 1.0)
    fig.tight_layout()
    fig.savefig(OUT_FIGURES / "cutoff_atrisk_recall_comparison.png")
    plt.close(fig)

    # Figure 3: PR-AUC comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    for i, model in enumerate(models_order):
        sub = results_df[results_df["Model"] == model].sort_values("Cutoff")
        ax.plot(sub["Cutoff"], sub["PR-AUC"], marker=markers[i], color=colors[i],
                label=model, linewidth=2, markersize=8)
    ax.set_xlabel("Gözlem Kesiti (Gün)")
    ax.set_ylabel("PR-AUC (Average Precision)")
    ax.set_title("Zaman Kesitine Göre PR-AUC Karşılaştırması")
    ax.set_xticks(CUTOFF_DAYS)
    ax.legend(loc="lower right", fontsize=9)
    ax.grid(True, alpha=0.3)
    ax.set_ylim(0.3, 0.95)
    fig.tight_layout()
    fig.savefig(OUT_FIGURES / "cutoff_pr_auc_comparison.png")
    plt.close(fig)

    print(f"  Figures saved to {OUT_FIGURES}/")


# ──────────────────────────────────────────────────────────
# 8. Main
# ──────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("  OULAD MULTI-CUTOFF EARLY WARNING EXPERIMENT")
    print("  Cutoffs: Day 7, 14, 30, 60")
    print("  Models: Dummy, LogReg, RF, XGBoost (Default), XGBoost (Tuned)")
    print("=" * 70)

    t_start = time.time()
    results, cm_list, leakage, feat_info, champ_model, champ_meta = run_experiments()

    results_df = pd.DataFrame(results)
    cm_df = pd.DataFrame(cm_list)

    # Save metrics
    col_order = ["Cutoff", "Model", "Accuracy", "At-risk Recall", "At-risk Precision",
                 "At-risk F1", "Macro-F1", "Balanced Accuracy", "ROC-AUC", "PR-AUC",
                 "Threshold", "N Features", "Train Time (s)"]
    results_df[col_order].to_csv(OUT_METRICS / "multicutoff_metrics.csv", index=False)
    cm_df.to_csv(OUT_METRICS / "confusion_matrices.csv", index=False)
    print(f"\n  Metrics saved to {OUT_METRICS}/")

    # Save leakage audit
    pd.DataFrame(leakage).to_csv(OUT_METRICS / "leakage_audit.csv", index=False)

    # Save feature lists per cutoff
    for cutoff, cols in feat_info.items():
        pd.Series(cols, name="feature").to_csv(
            OUT_METRICS / f"features_day{cutoff}.csv", index=False,
        )

    # Figures
    print("\n  Generating figures...")
    create_figures(results_df)

    # Save champion model
    if champ_model is not None:
        joblib.dump(champ_model, OUT_MODELS / "oulad_xgboost_day30.pkl")
        with open(OUT_MODELS / "oulad_xgboost_day30_metadata.json", "w") as f:
            meta_save = {k: v for k, v in champ_meta.items()}
            json.dump(meta_save, f, indent=2, default=str)
        print(f"  Champion model saved to {OUT_MODELS}/oulad_xgboost_day30.pkl")

    total_time = time.time() - t_start
    print(f"\n  Total experiment time: {total_time:.0f}s")

    # Print summary table
    print(f"\n{'='*100}")
    print("  SUMMARY: Best model per cutoff (by ROC-AUC)")
    print(f"{'='*100}")
    for cutoff in CUTOFF_DAYS:
        sub = results_df[results_df["Cutoff"] == cutoff]
        best = sub.loc[sub["ROC-AUC"].idxmax()]
        print(f"  Day {cutoff:>2}: {best['Model']:<24s}  AUC={best['ROC-AUC']:.4f}  "
              f"Recall={best['At-risk Recall']:.4f}  PR-AUC={best['PR-AUC']:.4f}")

    return results_df, cm_df, leakage, feat_info, champ_meta


if __name__ == "__main__":
    main()
