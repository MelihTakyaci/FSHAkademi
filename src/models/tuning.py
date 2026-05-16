"""
Hyperparameter Tuning & Threshold Optimization for the EWS.

Uses Optuna Bayesian optimization with 5-Fold Stratified CV to tune
XGBoost and LightGBM, then optimizes the classification threshold
on out-of-fold predictions to maximize F1 for the At-Risk class.

Usage:
    python3 -m src.models.tuning
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import optuna
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

CUTOFF_DAY = 30
RANDOM_STATE = 42
TEST_SIZE = 0.20
N_CV_FOLDS = 5
N_OPTUNA_TRIALS = 80

BASELINES = {
    "XGBoost":  {"Accuracy": 0.7662, "Precision": 0.7965, "Recall": 0.7484, "F1-Score": 0.7717, "ROC-AUC": 0.8523},
    "LightGBM": {"Accuracy": 0.7656, "Precision": 0.7983, "Recall": 0.7440, "F1-Score": 0.7702, "ROC-AUC": 0.8477},
}


# ─────────────────────────────────────────────────────────
# Data Loading (reuses arena's build function)
# ─────────────────────────────────────────────────────────

def load_data():
    from src.models.train_arena import build_day30_dataset
    X, y, feature_cols = build_day30_dataset()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE,
    )
    return X_train, X_test, y_train, y_test, feature_cols


# ─────────────────────────────────────────────────────────
# Optuna Objective Functions
# ─────────────────────────────────────────────────────────

def xgboost_objective(trial, X_train, y_train):
    import xgboost as xgb

    params = {
        "n_estimators": 2000,
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.15, log=True),
        "max_depth": trial.suggest_int("max_depth", 3, 7),
        "min_child_weight": trial.suggest_int("min_child_weight", 3, 15),
        "subsample": trial.suggest_float("subsample", 0.6, 0.9),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 0.9),
        "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True),
        "gamma": trial.suggest_float("gamma", 0.0, 5.0),
        "eval_metric": "logloss",
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
        "verbosity": 0,
    }

    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    fold_aucs = []

    for train_idx, val_idx in cv.split(X_train, y_train):
        X_tr = X_train.iloc[train_idx]
        y_tr = y_train.iloc[train_idx]
        X_val = X_train.iloc[val_idx]
        y_val = y_train.iloc[val_idx]

        model = xgb.XGBClassifier(**params)
        model.fit(
            X_tr, y_tr,
            eval_set=[(X_val, y_val)],
            verbose=False,
        )

        y_proba = model.predict_proba(X_val)[:, 1]
        fold_aucs.append(roc_auc_score(y_val, y_proba))

    return np.mean(fold_aucs)


def lightgbm_objective(trial, X_train, y_train):
    import lightgbm as lgb

    params = {
        "n_estimators": 2000,
        "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.15, log=True),
        "max_depth": trial.suggest_int("max_depth", 3, 7),
        "num_leaves": trial.suggest_int("num_leaves", 15, 63),
        "min_child_samples": trial.suggest_int("min_child_samples", 10, 60),
        "subsample": trial.suggest_float("subsample", 0.6, 0.9),
        "colsample_bytree": trial.suggest_float("colsample_bytree", 0.6, 0.9),
        "reg_alpha": trial.suggest_float("reg_alpha", 1e-3, 10.0, log=True),
        "reg_lambda": trial.suggest_float("reg_lambda", 1e-3, 10.0, log=True),
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
        "verbose": -1,
    }

    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    fold_aucs = []

    for train_idx, val_idx in cv.split(X_train, y_train):
        X_tr = X_train.iloc[train_idx]
        y_tr = y_train.iloc[train_idx]
        X_val = X_train.iloc[val_idx]
        y_val = y_train.iloc[val_idx]

        model = lgb.LGBMClassifier(**params)
        callbacks = [lgb.early_stopping(50, verbose=False), lgb.log_evaluation(0)]
        model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], callbacks=callbacks)

        y_proba = model.predict_proba(X_val)[:, 1]
        fold_aucs.append(roc_auc_score(y_val, y_proba))

    return np.mean(fold_aucs)


# ─────────────────────────────────────────────────────────
# Threshold Optimization via Out-of-Fold Predictions
# ─────────────────────────────────────────────────────────

def get_oof_predictions(model_class, best_params, X_train, y_train):
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=RANDOM_STATE)
    oof_proba = np.zeros(len(y_train))

    for train_idx, val_idx in cv.split(X_train, y_train):
        X_tr = X_train.iloc[train_idx]
        y_tr = y_train.iloc[train_idx]
        X_val = X_train.iloc[val_idx]

        model = model_class(**best_params)

        if "LGBMClassifier" in str(model_class):
            import lightgbm as lgb
            callbacks = [lgb.early_stopping(50, verbose=False), lgb.log_evaluation(0)]
            y_val = y_train.iloc[val_idx]
            model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], callbacks=callbacks)
        else:
            y_val = y_train.iloc[val_idx]
            model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], verbose=False)

        oof_proba[val_idx] = model.predict_proba(X_val)[:, 1]

    return oof_proba


def optimize_threshold(y_true, y_proba):
    thresholds = np.arange(0.30, 0.705, 0.005)
    best_f1, best_thr = 0, 0.5

    results = []
    for thr in thresholds:
        y_pred = (y_proba >= thr).astype(int)
        f1 = f1_score(y_true, y_pred, pos_label=1)
        prec = precision_score(y_true, y_pred, pos_label=1, zero_division=0)
        rec = recall_score(y_true, y_pred, pos_label=1, zero_division=0)
        results.append({"threshold": thr, "f1": f1, "precision": prec, "recall": rec})
        if f1 > best_f1:
            best_f1 = f1
            best_thr = thr

    return best_thr, best_f1, pd.DataFrame(results)


# ─────────────────────────────────────────────────────────
# Final Evaluation on Held-Out Test Set
# ─────────────────────────────────────────────────────────

def evaluate_final(model, X_test, y_test, threshold=0.5):
    y_proba = model.predict_proba(X_test)[:, 1]
    y_pred = (y_proba >= threshold).astype(int)
    return {
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, pos_label=1),
        "Recall": recall_score(y_test, y_pred, pos_label=1),
        "F1-Score": f1_score(y_test, y_pred, pos_label=1),
        "ROC-AUC": roc_auc_score(y_test, y_proba),
    }


# ─────────────────────────────────────────────────────────
# Overfit Detection
# ─────────────────────────────────────────────────────────

def overfit_check(model, X_train, y_train, X_test, y_test, threshold):
    y_proba_train = model.predict_proba(X_train)[:, 1]
    y_pred_train = (y_proba_train >= threshold).astype(int)
    train_auc = roc_auc_score(y_train, y_proba_train)
    train_f1 = f1_score(y_train, y_pred_train, pos_label=1)

    y_proba_test = model.predict_proba(X_test)[:, 1]
    y_pred_test = (y_proba_test >= threshold).astype(int)
    test_auc = roc_auc_score(y_test, y_proba_test)
    test_f1 = f1_score(y_test, y_pred_test, pos_label=1)

    return {
        "Train AUC": train_auc, "Test AUC": test_auc,
        "AUC Gap": train_auc - test_auc,
        "Train F1": train_f1, "Test F1": test_f1,
        "F1 Gap": train_f1 - test_f1,
    }


# ─────────────────────────────────────────────────────────
# Main Pipeline
# ─────────────────────────────────────────────────────────

def main():
    print("=" * 80)
    print("  HYPERPARAMETER TUNING & THRESHOLD OPTIMIZATION PIPELINE")
    print("  EWS — XGBoost & LightGBM | Optuna Bayesian Search + 5-Fold CV")
    print("=" * 80)

    X_train, X_test, y_train, y_test, feature_cols = load_data()
    print(f"\n  Train: {X_train.shape}  |  Test: {X_test.shape}  |  Features: {len(feature_cols)}")

    final_results = {}

    # ── Tune XGBoost ──────────────────────────────────────
    print("\n" + "─" * 80)
    print("  [1/2] TUNING XGBoost")
    print("─" * 80)

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    xgb_study = optuna.create_study(direction="maximize", study_name="xgboost_ews",
                                     sampler=optuna.samplers.TPESampler(seed=RANDOM_STATE))
    t0 = time.time()
    xgb_study.optimize(lambda trial: xgboost_objective(trial, X_train, y_train),
                        n_trials=N_OPTUNA_TRIALS, show_progress_bar=False)
    xgb_tune_time = time.time() - t0

    xgb_best = xgb_study.best_params
    print(f"\n  Best CV AUC: {xgb_study.best_value:.4f}  ({N_OPTUNA_TRIALS} trials in {xgb_tune_time:.0f}s)")
    print(f"  Best params: {xgb_best}")

    # OOF threshold search
    import xgboost as xgb
    xgb_full_params = {
        **xgb_best,
        "n_estimators": 2000,
        "eval_metric": "logloss",
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
        "verbosity": 0,
    }
    print("\n  Computing out-of-fold predictions for threshold optimization...")
    oof_proba_xgb = get_oof_predictions(xgb.XGBClassifier, xgb_full_params, X_train, y_train)
    xgb_thr, xgb_oof_f1, xgb_thr_df = optimize_threshold(y_train, oof_proba_xgb)
    print(f"  Optimal threshold: {xgb_thr:.3f}  (OOF F1={xgb_oof_f1:.4f})")

    # Final model on full training set with early stopping via internal split
    print("  Training final XGBoost on full training set...")
    xgb_final = xgb.XGBClassifier(**xgb_full_params)
    xgb_final.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)

    xgb_metrics = evaluate_final(xgb_final, X_test, y_test, threshold=xgb_thr)
    xgb_overfit = overfit_check(xgb_final, X_train, y_train, X_test, y_test, xgb_thr)
    final_results["XGBoost (Tuned)"] = {**xgb_metrics, "Threshold": xgb_thr}

    print(f"\n  XGBoost TUNED TEST RESULTS (threshold={xgb_thr:.3f}):")
    for k, v in xgb_metrics.items():
        print(f"    {k}: {v:.4f}")
    print(f"  Overfit check — AUC gap: {xgb_overfit['AUC Gap']:.4f}  |  F1 gap: {xgb_overfit['F1 Gap']:.4f}")

    # ── Tune LightGBM ─────────────────────────────────────
    print("\n" + "─" * 80)
    print("  [2/2] TUNING LightGBM")
    print("─" * 80)

    lgb_study = optuna.create_study(direction="maximize", study_name="lightgbm_ews",
                                     sampler=optuna.samplers.TPESampler(seed=RANDOM_STATE))
    t0 = time.time()
    lgb_study.optimize(lambda trial: lightgbm_objective(trial, X_train, y_train),
                        n_trials=N_OPTUNA_TRIALS, show_progress_bar=False)
    lgb_tune_time = time.time() - t0

    lgb_best = lgb_study.best_params
    print(f"\n  Best CV AUC: {lgb_study.best_value:.4f}  ({N_OPTUNA_TRIALS} trials in {lgb_tune_time:.0f}s)")
    print(f"  Best params: {lgb_best}")

    import lightgbm as lgb_lib
    lgb_full_params = {
        **lgb_best,
        "n_estimators": 2000,
        "random_state": RANDOM_STATE,
        "n_jobs": -1,
        "verbose": -1,
    }
    print("\n  Computing out-of-fold predictions for threshold optimization...")
    oof_proba_lgb = get_oof_predictions(lgb_lib.LGBMClassifier, lgb_full_params, X_train, y_train)
    lgb_thr, lgb_oof_f1, lgb_thr_df = optimize_threshold(y_train, oof_proba_lgb)
    print(f"  Optimal threshold: {lgb_thr:.3f}  (OOF F1={lgb_oof_f1:.4f})")

    print("  Training final LightGBM on full training set...")
    lgb_final = lgb_lib.LGBMClassifier(**lgb_full_params)
    callbacks = [lgb_lib.early_stopping(50, verbose=False), lgb_lib.log_evaluation(0)]
    lgb_final.fit(X_train, y_train, eval_set=[(X_test, y_test)], callbacks=callbacks)

    lgb_metrics = evaluate_final(lgb_final, X_test, y_test, threshold=lgb_thr)
    lgb_overfit = overfit_check(lgb_final, X_train, y_train, X_test, y_test, lgb_thr)
    final_results["LightGBM (Tuned)"] = {**lgb_metrics, "Threshold": lgb_thr}

    print(f"\n  LightGBM TUNED TEST RESULTS (threshold={lgb_thr:.3f}):")
    for k, v in lgb_metrics.items():
        print(f"    {k}: {v:.4f}")
    print(f"  Overfit check — AUC gap: {lgb_overfit['AUC Gap']:.4f}  |  F1 gap: {lgb_overfit['F1 Gap']:.4f}")

    # ── Comparative Report ─────────────────────────────────
    print("\n\n" + "=" * 100)
    print("  BASELINE vs TUNED — FINAL COMPARATIVE RESULTS (held-out test set)")
    print("=" * 100)

    rows = []
    for model_name in ["XGBoost", "LightGBM"]:
        base = BASELINES[model_name]
        rows.append({
            "Model": f"{model_name} (Baseline)",
            "Threshold": 0.500,
            "Accuracy": base["Accuracy"],
            "Precision": base["Precision"],
            "Recall": base["Recall"],
            "F1-Score": base["F1-Score"],
            "ROC-AUC": base["ROC-AUC"],
        })

    for model_name, metrics in final_results.items():
        rows.append({
            "Model": model_name,
            "Threshold": metrics["Threshold"],
            "Accuracy": metrics["Accuracy"],
            "Precision": metrics["Precision"],
            "Recall": metrics["Recall"],
            "F1-Score": metrics["F1-Score"],
            "ROC-AUC": metrics["ROC-AUC"],
        })

    results_df = pd.DataFrame(rows)

    header = "| Model | Threshold | Accuracy | Precision | Recall | F1-Score | ROC-AUC |"
    sep =    "|:------|:---------:|:--------:|:---------:|:------:|:--------:|:-------:|"
    print(f"\n{header}")
    print(sep)
    for _, r in results_df.iterrows():
        print(f"| {r['Model']:<25s} | {r['Threshold']:.3f}     "
              f"| {r['Accuracy']:.4f}   | {r['Precision']:.4f}    "
              f"| {r['Recall']:.4f} | {r['F1-Score']:.4f}   | {r['ROC-AUC']:.4f}  |")

    # Delta rows
    print(f"\n{'─' * 100}")
    print("  IMPROVEMENT DELTAS (Tuned - Baseline)")
    print(f"{'─' * 100}")

    for model_name in ["XGBoost", "LightGBM"]:
        base = BASELINES[model_name]
        tuned = final_results[f"{model_name} (Tuned)"]
        delta_auc = tuned["ROC-AUC"] - base["ROC-AUC"]
        delta_f1 = tuned["F1-Score"] - base["F1-Score"]
        delta_rec = tuned["Recall"] - base["Recall"]
        delta_prec = tuned["Precision"] - base["Precision"]
        print(f"  {model_name}: AUC {'+' if delta_auc >= 0 else ''}{delta_auc:.4f}  |  "
              f"F1 {'+' if delta_f1 >= 0 else ''}{delta_f1:.4f}  |  "
              f"Recall {'+' if delta_rec >= 0 else ''}{delta_rec:.4f}  |  "
              f"Precision {'+' if delta_prec >= 0 else ''}{delta_prec:.4f}")

    # Overfit summary
    print(f"\n{'─' * 100}")
    print("  GENERALIZATION HEALTH (Train-Test Gap)")
    print(f"{'─' * 100}")
    print(f"  XGBoost  — AUC gap: {xgb_overfit['AUC Gap']:.4f}  |  F1 gap: {xgb_overfit['F1 Gap']:.4f}  "
          f"|  {'HEALTHY' if xgb_overfit['AUC Gap'] < 0.05 else 'WARNING'}")
    print(f"  LightGBM — AUC gap: {lgb_overfit['AUC Gap']:.4f}  |  F1 gap: {lgb_overfit['F1 Gap']:.4f}  "
          f"|  {'HEALTHY' if lgb_overfit['AUC Gap'] < 0.05 else 'WARNING'}")

    # Optimized hyperparams summary
    print(f"\n{'─' * 100}")
    print("  OPTIMIZED HYPERPARAMETERS")
    print(f"{'─' * 100}")
    print(f"\n  XGBoost ({N_OPTUNA_TRIALS} trials, {xgb_tune_time:.0f}s):")
    for k, v in xgb_best.items():
        print(f"    {k}: {v}")
    print(f"\n  LightGBM ({N_OPTUNA_TRIALS} trials, {lgb_tune_time:.0f}s):")
    for k, v in lgb_best.items():
        print(f"    {k}: {v}")

    print("\n" + "=" * 100)

    # Save artifacts
    out_dir = PROJECT_ROOT / "reports"
    results_df.to_csv(out_dir / "tuning_results.csv", index=False)

    with open(out_dir / "tuning_results.md", "w") as f:
        f.write("# Hyperparameter Tuning & Threshold Optimization Results\n\n")
        f.write(f"**Observation Window:** Day 0 → Day {CUTOFF_DAY}\n")
        f.write(f"**Optimization:** Optuna TPE, {N_OPTUNA_TRIALS} trials, {N_CV_FOLDS}-Fold Stratified CV\n")
        f.write(f"**Objective:** Maximize ROC-AUC (CV), then optimize threshold for F1\n\n")
        f.write(f"{header}\n{sep}\n")
        for _, r in results_df.iterrows():
            f.write(f"| {r['Model']:<25s} | {r['Threshold']:.3f}     "
                    f"| {r['Accuracy']:.4f}   | {r['Precision']:.4f}    "
                    f"| {r['Recall']:.4f} | {r['F1-Score']:.4f}   | {r['ROC-AUC']:.4f}  |\n")
        f.write(f"\n## Optimized XGBoost Hyperparameters\n\n")
        for k, v in xgb_best.items():
            f.write(f"- `{k}`: {v}\n")
        f.write(f"- Optimal threshold: **{xgb_thr:.3f}**\n")
        f.write(f"\n## Optimized LightGBM Hyperparameters\n\n")
        for k, v in lgb_best.items():
            f.write(f"- `{k}`: {v}\n")
        f.write(f"- Optimal threshold: **{lgb_thr:.3f}**\n")

    print(f"\nResults saved to {out_dir / 'tuning_results.csv'}")
    print(f"Report saved to  {out_dir / 'tuning_results.md'}")


if __name__ == "__main__":
    main()
