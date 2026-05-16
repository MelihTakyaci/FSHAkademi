"""
Grand Model Arena: Exhaustive multi-architecture benchmark for the EWS.

Trains and evaluates 9 classifiers across 4 algorithmic families on the
Day 30 feature set, producing a comparative Markdown results table.

Usage:
    python3 -m src.models.train_arena
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

CUTOFF_DAY = 30
RANDOM_STATE = 42
TEST_SIZE = 0.20

# ─────────────────────────────────────────────────────────
# Phase 1: Feature Engineering
# ─────────────────────────────────────────────────────────

def build_day30_dataset() -> tuple[pd.DataFrame, pd.Series, list[str]]:
    from src.features.temporal import build_temporal_features
    from src.features.assessment import build_assessment_features
    from src.features.demographic import build_demographic_features
    from src.data.loaders import load_target

    print(f"[Phase 1] Building Day {CUTOFF_DAY} feature matrix...")
    grp = ["id_student", "code_module", "code_presentation"]

    t0 = time.time()
    target = load_target()
    temporal = build_temporal_features(cutoff_day=CUTOFF_DAY)
    assessment = build_assessment_features(cutoff_day=CUTOFF_DAY)
    demographic = build_demographic_features()
    print(f"  Feature tables built in {time.time() - t0:.1f}s")

    merged = target.merge(demographic, on=grp, how="left")
    merged = merged.merge(temporal, on=grp, how="left")
    merged = merged.merge(assessment, on=grp, how="left")

    # imd_band_ord comes through as category from the ordinal map; cast to float
    if "imd_band_ord" in merged.columns:
        merged["imd_band_ord"] = merged["imd_band_ord"].astype("float64")

    feature_cols = [c for c in merged.columns if c not in grp + ["at_risk"]]

    # Students with no VLE/assessment activity get 0 (meaningful: zero engagement)
    merged[feature_cols] = merged[feature_cols].apply(pd.to_numeric, errors="coerce")
    merged[feature_cols] = merged[feature_cols].fillna(0)

    X = merged[feature_cols]
    y = merged["at_risk"]

    print(f"  Final matrix: {X.shape[0]} samples x {X.shape[1]} features")
    print(f"  Target: At-Risk={y.sum()} ({y.mean()*100:.1f}%) | Safe={len(y)-y.sum()} ({(1-y.mean())*100:.1f}%)")
    print(f"  NaN remaining: {X.isnull().any().any()} | Inf: {np.isinf(X.values.astype(float)).any()}")

    return X, y, feature_cols


# ─────────────────────────────────────────────────────────
# Phase 2: Model Definitions
# ─────────────────────────────────────────────────────────

def get_arena_models() -> list[dict]:
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.naive_bayes import GaussianNB
    from sklearn.svm import SVC
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neural_network import MLPClassifier
    import xgboost as xgb
    import lightgbm as lgb

    return [
        # --- Linear ---
        {
            "name": "Logistic Regression",
            "family": "Linear",
            "needs_scaling": True,
            "model": LogisticRegression(
                max_iter=2000, solver="lbfgs", C=1.0, random_state=RANDOM_STATE,
            ),
        },
        # --- Distance-based / Probabilistic ---
        {
            "name": "K-Nearest Neighbors",
            "family": "Distance-Based",
            "needs_scaling": True,
            "model": KNeighborsClassifier(n_neighbors=11, metric="minkowski", n_jobs=-1),
        },
        {
            "name": "Gaussian Naive Bayes",
            "family": "Probabilistic",
            "needs_scaling": True,
            "model": GaussianNB(),
        },
        # --- SVM ---
        {
            "name": "SVM (RBF Kernel)",
            "family": "Support Vector Machine",
            "needs_scaling": True,
            "model": SVC(
                kernel="rbf", C=1.0, gamma="scale", probability=True,
                random_state=RANDOM_STATE, cache_size=1000,
            ),
        },
        # --- Tree / Ensemble ---
        {
            "name": "Random Forest",
            "family": "Tree Ensemble",
            "needs_scaling": False,
            "model": RandomForestClassifier(
                n_estimators=500, max_depth=None, min_samples_leaf=5,
                random_state=RANDOM_STATE, n_jobs=-1,
            ),
        },
        {
            "name": "XGBoost",
            "family": "Gradient Boosting",
            "needs_scaling": False,
            "model": xgb.XGBClassifier(
                n_estimators=500, max_depth=6, learning_rate=0.1,
                subsample=0.8, colsample_bytree=0.8,
                eval_metric="logloss", random_state=RANDOM_STATE,
                n_jobs=-1, verbosity=0,
            ),
        },
        {
            "name": "LightGBM",
            "family": "Gradient Boosting",
            "needs_scaling": False,
            "model": lgb.LGBMClassifier(
                n_estimators=500, max_depth=-1, learning_rate=0.1, num_leaves=63,
                subsample=0.8, colsample_bytree=0.8,
                random_state=RANDOM_STATE, n_jobs=-1, verbose=-1,
            ),
        },
        # --- Neural Network ---
        {
            "name": "MLP Neural Network",
            "family": "Neural Network",
            "needs_scaling": True,
            "model": MLPClassifier(
                hidden_layer_sizes=(128, 64, 32), activation="relu",
                solver="adam", max_iter=500, early_stopping=True,
                validation_fraction=0.1, batch_size=256,
                random_state=RANDOM_STATE,
            ),
        },
    ]


# ─────────────────────────────────────────────────────────
# Phase 3: Training & Evaluation
# ─────────────────────────────────────────────────────────

def evaluate_model(model, X_test: np.ndarray, y_test: np.ndarray) -> dict:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    return {
        "Accuracy": accuracy_score(y_test, y_pred),
        "Precision": precision_score(y_test, y_pred, pos_label=1),
        "Recall": recall_score(y_test, y_pred, pos_label=1),
        "F1-Score": f1_score(y_test, y_pred, pos_label=1),
        "ROC-AUC": roc_auc_score(y_test, y_proba),
    }


def run_arena():
    X, y, feature_cols = build_day30_dataset()

    print(f"\n[Phase 2] Stratified {int((1-TEST_SIZE)*100)}/{int(TEST_SIZE*100)} train/test split...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE,
    )
    print(f"  Train: {X_train.shape[0]} | Test: {X_test.shape[0]}")

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    arena = get_arena_models()
    results = []

    print(f"\n[Phase 3] Grand Arena — {len(arena)} models\n")
    print(f"{'#':<3} {'Model':<26} {'Family':<22} {'Status':<12} {'Time':>8}")
    print("─" * 75)

    for i, entry in enumerate(arena, 1):
        name = entry["name"]
        family = entry["family"]
        model = entry["model"]
        needs_scaling = entry["needs_scaling"]

        X_tr = X_train_scaled if needs_scaling else X_train.values
        X_te = X_test_scaled if needs_scaling else X_test.values

        t0 = time.time()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model.fit(X_tr, y_train.values)
        train_time = time.time() - t0

        metrics = evaluate_model(model, X_te, y_test.values)
        metrics["Model"] = name
        metrics["Family"] = family
        metrics["Train Time (s)"] = round(train_time, 2)
        results.append(metrics)

        print(f"{i:<3} {name:<26} {family:<22} {'DONE':<12} {train_time:>7.2f}s")

    return pd.DataFrame(results), feature_cols, X_train, arena


# ─────────────────────────────────────────────────────────
# Phase 4: Results Reporting
# ─────────────────────────────────────────────────────────

def format_results(df: pd.DataFrame) -> str:
    df = df.sort_values("ROC-AUC", ascending=False).reset_index(drop=True)
    df.index += 1
    df.index.name = "Rank"

    col_order = ["Model", "Family", "Accuracy", "Precision", "Recall",
                 "F1-Score", "ROC-AUC", "Train Time (s)"]
    df = df[col_order]

    lines = []
    lines.append("")
    lines.append("=" * 100)
    lines.append("  GRAND MODEL ARENA — Day 30 Early Warning System Benchmark")
    lines.append("=" * 100)
    lines.append("")

    # Markdown table
    header = "| Rank | Model | Family | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Time (s) |"
    sep =    "|-----:|:------|:-------|:--------:|:---------:|:------:|:--------:|:-------:|--------:|"
    lines.append(header)
    lines.append(sep)

    for rank, row in df.iterrows():
        best_auc = df["ROC-AUC"].max()
        marker = " **" if row["ROC-AUC"] == best_auc else ""
        marker_end = "**" if marker else ""
        lines.append(
            f"| {rank} "
            f"| {marker}{row['Model']}{marker_end} "
            f"| {row['Family']} "
            f"| {row['Accuracy']:.4f} "
            f"| {row['Precision']:.4f} "
            f"| {row['Recall']:.4f} "
            f"| {row['F1-Score']:.4f} "
            f"| {marker}{row['ROC-AUC']:.4f}{marker_end} "
            f"| {row['Train Time (s)']:.2f} |"
        )

    lines.append("")

    # Champion summary
    champion = df.loc[df["ROC-AUC"].idxmax()]
    best_recall_model = df.loc[df["Recall"].idxmax()]
    lines.append("─" * 100)
    lines.append(f"  CHAMPION (by ROC-AUC):  {champion['Model']}  "
                 f"[AUC={champion['ROC-AUC']:.4f}  F1={champion['F1-Score']:.4f}  "
                 f"Recall={champion['Recall']:.4f}]")
    lines.append(f"  BEST RECALL:            {best_recall_model['Model']}  "
                 f"[Recall={best_recall_model['Recall']:.4f}  "
                 f"AUC={best_recall_model['ROC-AUC']:.4f}]")
    lines.append("─" * 100)
    lines.append("")

    # Class-wise context
    lines.append("  Positive class: At-Risk (Withdrawn + Fail)")
    lines.append("  Observation window: Day 0 → Day 30  |  Features: 71")
    lines.append("  Split: 80/20 stratified  |  Scaling: StandardScaler for non-tree models")
    lines.append("")

    return "\n".join(lines)


def main():
    print("=" * 60)
    print("  GRAND MODEL ARENA")
    print("  EWS Binary Classification — Day 30 Observation Window")
    print("=" * 60)

    results_df, feature_cols, X_train, arena = run_arena()
    report = format_results(results_df)
    print(report)

    # Save results
    out_dir = PROJECT_ROOT / "reports"
    out_dir.mkdir(exist_ok=True)
    results_df.to_csv(out_dir / "arena_results.csv", index=False)

    with open(out_dir / "arena_results.md", "w") as f:
        f.write("# Grand Model Arena Results\n\n")
        f.write(f"**Observation Window:** Day 0 → Day {CUTOFF_DAY}\n")
        f.write(f"**Features:** {len(feature_cols)}\n")
        f.write(f"**Samples:** {X_train.shape[0]} train / {int(X_train.shape[0] * TEST_SIZE / (1 - TEST_SIZE))} test\n\n")
        f.write(report)

    print(f"Results saved to {out_dir / 'arena_results.csv'}")
    print(f"Report saved to  {out_dir / 'arena_results.md'}")


if __name__ == "__main__":
    main()
