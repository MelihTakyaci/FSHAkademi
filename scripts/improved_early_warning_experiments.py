"""
Improved Early Warning System Experiments
==========================================
Corrects the positive class to Kaldı/at-risk (y=1 means G3<10).
Implements proper preprocessing, class balancing, threshold tuning,
cross-validation, and fairness checks.
"""
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import json
from pathlib import Path

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import (
    train_test_split, StratifiedKFold, cross_val_predict, cross_validate
)
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier, GradientBoostingClassifier,
    HistGradientBoostingClassifier
)
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, f1_score,
    precision_score, recall_score, roc_auc_score,
    average_precision_score, confusion_matrix,
    classification_report, precision_recall_curve
)
from sklearn.inspection import permutation_importance

import xgboost as xgb
import lightgbm as lgb
from imblearn.over_sampling import SMOTE, BorderlineSMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

OUT = Path("/Users/melihtakyaci/FSHAkademi/outputs")
DATA = Path("/Users/melihtakyaci/Documents/student+performance/student")
RANDOM_STATE = 42

# ============================================================
# PHASE 2: DATA LOADING AND TARGET DEFINITION
# ============================================================

mat = pd.read_csv(DATA / "student-mat.csv", sep=";")
por = pd.read_csv(DATA / "student-por.csv", sep=";")

print("=" * 70)
print("PHASE 2: TARGET DEFINITION")
print("=" * 70)

# Variant A: G3=0 excluded
mat_a = mat[mat['G3'] > 0].copy()
# Variant B: G3=0 included
mat_b = mat.copy()

# CORRECTED TARGET: 1 = Kaldı/at-risk (G3 < 10), 0 = Geçti/not-at-risk
for label, df in [("Variant A (G3=0 excluded)", mat_a), ("Variant B (G3=0 included)", mat_b)]:
    y = (df['G3'] < 10).astype(int)
    print(f"\n{label}:")
    print(f"  Total: {len(df)}")
    print(f"  At-risk (Kaldı, y=1): {y.sum()} ({y.mean()*100:.1f}%)")
    print(f"  Not-at-risk (Geçti, y=0): {(1-y).sum()} ({(1-y).mean()*100:.1f}%)")

# ============================================================
# PHASE 3: TIME SCENARIOS
# ============================================================

print("\n" + "=" * 70)
print("PHASE 3: TIME SCENARIOS")
print("=" * 70)

NOMINAL_CATS = ['school', 'sex', 'address', 'famsize', 'Pstatus',
                'Mjob', 'Fjob', 'reason', 'guardian',
                'schoolsup', 'famsup', 'paid', 'activities',
                'nursery', 'higher', 'internet', 'romantic']

NUMERIC_COLS = ['age', 'Medu', 'Fedu', 'traveltime', 'studytime',
                'failures', 'famrel', 'freetime', 'goout',
                'Dalc', 'Walc', 'health', 'absences']

def get_scenario_features(scenario):
    """Return feature lists based on time scenario."""
    if scenario == 'T0':
        return NOMINAL_CATS + NUMERIC_COLS
    elif scenario == 'T1':
        return NOMINAL_CATS + NUMERIC_COLS + ['G1']
    elif scenario == 'T2':
        return NOMINAL_CATS + NUMERIC_COLS + ['G1', 'G2']
    else:
        raise ValueError(f"Unknown scenario: {scenario}")

for sc in ['T0', 'T1', 'T2']:
    feats = get_scenario_features(sc)
    print(f"  {sc}: {len(feats)} features", end="")
    if 'G1' in feats:
        print(f" (includes G1)", end="")
    if 'G2' in feats:
        print(f" (includes G2)", end="")
    print()

# ============================================================
# PHASE 4: PREPROCESSING PIPELINE
# ============================================================

def build_preprocessor(scenario):
    """Build ColumnTransformer for given scenario."""
    features = get_scenario_features(scenario)
    nom_cols = [c for c in features if c in NOMINAL_CATS]
    num_cols = [c for c in features if c not in NOMINAL_CATS]

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), nom_cols)
        ],
        remainder='drop'
    )
    return preprocessor, features

# ============================================================
# PHASE 5-9: MAIN EXPERIMENT LOOP
# ============================================================

print("\n" + "=" * 70)
print("PHASE 5-9: MODEL TRAINING AND EVALUATION")
print("=" * 70)

all_results = []

def evaluate_model(y_true, y_pred, y_proba=None):
    """Compute all metrics for at-risk (positive=1) class."""
    metrics = {}
    metrics['accuracy'] = accuracy_score(y_true, y_pred)
    metrics['balanced_accuracy'] = balanced_accuracy_score(y_true, y_pred)
    metrics['at_risk_recall'] = recall_score(y_true, y_pred, pos_label=1)
    metrics['at_risk_precision'] = precision_score(y_true, y_pred, pos_label=1, zero_division=0)
    metrics['at_risk_f1'] = f1_score(y_true, y_pred, pos_label=1)
    metrics['macro_f1'] = f1_score(y_true, y_pred, average='macro')
    if y_proba is not None:
        try:
            metrics['roc_auc'] = roc_auc_score(y_true, y_proba)
        except:
            metrics['roc_auc'] = np.nan
        try:
            metrics['pr_auc'] = average_precision_score(y_true, y_proba)
        except:
            metrics['pr_auc'] = np.nan
    else:
        metrics['roc_auc'] = np.nan
        metrics['pr_auc'] = np.nan

    cm = confusion_matrix(y_true, y_pred)
    metrics['TN'] = int(cm[0, 0])
    metrics['FP'] = int(cm[0, 1])
    metrics['FN'] = int(cm[1, 0])
    metrics['TP'] = int(cm[1, 1])
    return metrics

# We'll use Variant A (G3=0 excluded) as primary and Variant B as secondary
VARIANTS = [
    ("A_G3excluded", mat_a),
    ("B_G3included", mat_b),
]

SCENARIOS = ['T0', 'T1', 'T2']

# Define models
def get_models():
    models = {}
    models['Dummy_majority'] = DummyClassifier(strategy='most_frequent', random_state=RANDOM_STATE)
    models['Dummy_stratified'] = DummyClassifier(strategy='stratified', random_state=RANDOM_STATE)
    models['LogReg'] = LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)
    models['LogReg_balanced'] = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=RANDOM_STATE)
    models['DT_d3'] = DecisionTreeClassifier(max_depth=3, random_state=RANDOM_STATE)
    models['DT_d5_balanced'] = DecisionTreeClassifier(max_depth=5, class_weight='balanced', random_state=RANDOM_STATE)
    models['RF_300'] = RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE)
    models['RF_300_balanced'] = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE)
    models['GBM'] = GradientBoostingClassifier(n_estimators=200, max_depth=3, random_state=RANDOM_STATE)
    models['HistGBM'] = HistGradientBoostingClassifier(max_iter=200, random_state=RANDOM_STATE)
    models['XGBoost'] = xgb.XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        scale_pos_weight=1, use_label_encoder=False,
        eval_metric='logloss', random_state=RANDOM_STATE, verbosity=0
    )
    models['XGBoost_weighted'] = xgb.XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        scale_pos_weight=3, use_label_encoder=False,
        eval_metric='logloss', random_state=RANDOM_STATE, verbosity=0
    )
    models['LightGBM'] = lgb.LGBMClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        random_state=RANDOM_STATE, verbosity=-1
    )
    models['LightGBM_balanced'] = lgb.LGBMClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        is_unbalance=True, random_state=RANDOM_STATE, verbosity=-1
    )
    return models

# Run experiments for Variant A, all scenarios
print("\n--- Running Variant A (G3=0 excluded) ---")
cv_results_all = []

for scenario in SCENARIOS:
    print(f"\n  Scenario {scenario}:")
    preprocessor, feat_cols = build_preprocessor(scenario)

    df = mat_a.copy()
    X = df[feat_cols]
    y = (df['G3'] < 10).astype(int)

    # Stratified train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
    )

    models = get_models()
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

    for model_name, model in models.items():
        pipe = Pipeline([
            ('preprocess', preprocessor),
            ('clf', model)
        ])

        # Cross-validation with multiple scorers
        try:
            cv_preds = cross_val_predict(pipe, X_train, y_train, cv=skf, method='predict')
            try:
                cv_proba = cross_val_predict(pipe, X_train, y_train, cv=skf, method='predict_proba')[:, 1]
            except:
                cv_proba = None

            cv_metrics = evaluate_model(y_train, cv_preds, cv_proba)
            cv_metrics['variant'] = 'A_G3excluded'
            cv_metrics['scenario'] = scenario
            cv_metrics['model'] = model_name
            cv_metrics['eval_type'] = 'CV_5fold'
            cv_results_all.append(cv_metrics)

        except Exception as e:
            print(f"    {model_name}: FAILED ({e})")
            continue

        # Holdout test
        pipe.fit(X_train, y_train)
        y_pred = pipe.predict(X_test)
        try:
            y_proba = pipe.predict_proba(X_test)[:, 1]
        except:
            y_proba = None

        test_metrics = evaluate_model(y_test, y_pred, y_proba)
        test_metrics['variant'] = 'A_G3excluded'
        test_metrics['scenario'] = scenario
        test_metrics['model'] = model_name
        test_metrics['eval_type'] = 'holdout_test'
        cv_results_all.append(test_metrics)

    print(f"    Done: {len(models)} models evaluated")

# Also run Variant B for T0 only (to compare G3=0 inclusion effect)
print("\n--- Running Variant B (G3=0 included), T0 only ---")
scenario = 'T0'
preprocessor, feat_cols = build_preprocessor(scenario)
df = mat_b.copy()
X = df[feat_cols]
y = (df['G3'] < 10).astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
)

key_models = {
    'RF_300_balanced': RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE),
    'XGBoost_weighted': xgb.XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        scale_pos_weight=3, use_label_encoder=False,
        eval_metric='logloss', random_state=RANDOM_STATE, verbosity=0
    ),
    'LightGBM_balanced': lgb.LGBMClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        is_unbalance=True, random_state=RANDOM_STATE, verbosity=-1
    ),
}

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
for model_name, model in key_models.items():
    pipe = Pipeline([('preprocess', preprocessor), ('clf', model)])
    try:
        cv_preds = cross_val_predict(pipe, X_train, y_train, cv=skf, method='predict')
        try:
            cv_proba = cross_val_predict(pipe, X_train, y_train, cv=skf, method='predict_proba')[:, 1]
        except:
            cv_proba = None
        cv_metrics = evaluate_model(y_train, cv_preds, cv_proba)
        cv_metrics['variant'] = 'B_G3included'
        cv_metrics['scenario'] = 'T0'
        cv_metrics['model'] = model_name
        cv_metrics['eval_type'] = 'CV_5fold'
        cv_results_all.append(cv_metrics)
    except Exception as e:
        print(f"  {model_name}: FAILED ({e})")

print("  Done")

# ============================================================
# PHASE 7: THRESHOLD TUNING (Best models on T0)
# ============================================================

print("\n" + "=" * 70)
print("PHASE 7: THRESHOLD TUNING")
print("=" * 70)

threshold_results = []

# Use Variant A, T0 for threshold analysis
scenario = 'T0'
preprocessor, feat_cols = build_preprocessor(scenario)
df = mat_a.copy()
X = df[feat_cols]
y = (df['G3'] < 10).astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y
)

threshold_models = {
    'LogReg_balanced': LogisticRegression(max_iter=1000, class_weight='balanced', random_state=RANDOM_STATE),
    'RF_300_balanced': RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE),
    'XGBoost_weighted': xgb.XGBClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        scale_pos_weight=3, use_label_encoder=False,
        eval_metric='logloss', random_state=RANDOM_STATE, verbosity=0
    ),
    'LightGBM_balanced': lgb.LGBMClassifier(
        n_estimators=200, max_depth=4, learning_rate=0.1,
        is_unbalance=True, random_state=RANDOM_STATE, verbosity=-1
    ),
}

thresholds = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50]

for model_name, model in threshold_models.items():
    pipe = Pipeline([('preprocess', preprocessor), ('clf', model)])
    pipe.fit(X_train, y_train)
    y_proba = pipe.predict_proba(X_test)[:, 1]

    for thresh in thresholds:
        y_pred_t = (y_proba >= thresh).astype(int)
        met = evaluate_model(y_test, y_pred_t, y_proba)
        met['model'] = model_name
        met['threshold'] = thresh
        met['scenario'] = scenario
        met['variant'] = 'A_G3excluded'
        threshold_results.append(met)

    print(f"  {model_name}: thresholds evaluated")

# ============================================================
# PHASE 10: FEATURE ENGINEERING
# ============================================================

print("\n" + "=" * 70)
print("PHASE 10: FEATURE ENGINEERING")
print("=" * 70)

def add_engineered_features(df):
    """Add engineered features to dataframe."""
    df = df.copy()
    df['family_edu_mean'] = (df['Medu'] + df['Fedu']) / 2
    df['alcohol_total'] = df['Dalc'] + df['Walc']
    df['social_risk'] = df['goout'] + df['freetime'] + df['alcohol_total']
    # support_count: need to encode yes/no first
    support_cols = ['schoolsup', 'famsup', 'paid']
    for col in support_cols:
        df[f'{col}_num'] = (df[col] == 'yes').astype(int)
    df['support_count'] = df['schoolsup_num'] + df['famsup_num'] + df['paid_num']
    df['study_social_balance'] = df['studytime'] - df['goout']
    df['absence_level'] = pd.cut(df['absences'], bins=[-1, 3, 10, 100], labels=[0, 1, 2]).astype(int)
    # aspiration: higher + internet encoded
    df['higher_num'] = (df['higher'] == 'yes').astype(int)
    df['internet_num'] = (df['internet'] == 'yes').astype(int)
    df['aspiration_access'] = df['higher_num'] + df['internet_num']
    return df

ENGINEERED_NUM = ['family_edu_mean', 'alcohol_total', 'social_risk',
                  'support_count', 'study_social_balance', 'absence_level',
                  'aspiration_access']

def build_engineered_preprocessor(scenario):
    """Build preprocessor with engineered features."""
    features = get_scenario_features(scenario)
    nom_cols = [c for c in features if c in NOMINAL_CATS]
    num_cols = [c for c in features if c not in NOMINAL_CATS] + ENGINEERED_NUM

    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), num_cols),
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), nom_cols)
        ],
        remainder='drop'
    )
    return preprocessor, features + ENGINEERED_NUM

# Compare with and without feature engineering on T0
scenario = 'T0'
df_eng = add_engineered_features(mat_a)
_, feat_cols_eng = build_engineered_preprocessor(scenario)
preprocessor_eng, _ = build_engineered_preprocessor(scenario)

X_eng = df_eng[[c for c in feat_cols_eng if c in df_eng.columns]]
y_eng = (df_eng['G3'] < 10).astype(int)

X_train_eng, X_test_eng, y_train_eng, y_test_eng = train_test_split(
    X_eng, y_eng, test_size=0.2, random_state=RANDOM_STATE, stratify=y_eng
)

fe_model = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE)
pipe_eng = Pipeline([('preprocess', preprocessor_eng), ('clf', fe_model)])

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
cv_preds_eng = cross_val_predict(pipe_eng, X_train_eng, y_train_eng, cv=skf, method='predict')
cv_proba_eng = cross_val_predict(pipe_eng, X_train_eng, y_train_eng, cv=skf, method='predict_proba')[:, 1]

fe_cv_metrics = evaluate_model(y_train_eng, cv_preds_eng, cv_proba_eng)
print(f"  With FE (RF_balanced, T0 CV): At-risk Recall={fe_cv_metrics['at_risk_recall']:.3f}, "
      f"F1={fe_cv_metrics['at_risk_f1']:.3f}, PR-AUC={fe_cv_metrics['pr_auc']:.3f}")

# Compare to without FE
preprocessor_no_fe, feat_cols_no_fe = build_preprocessor('T0')
X_no_fe = mat_a[feat_cols_no_fe]
y_no_fe = (mat_a['G3'] < 10).astype(int)
X_tr_nf, X_te_nf, y_tr_nf, y_te_nf = train_test_split(
    X_no_fe, y_no_fe, test_size=0.2, random_state=RANDOM_STATE, stratify=y_no_fe
)
pipe_no_fe = Pipeline([('preprocess', preprocessor_no_fe), ('clf',
    RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE))])
cv_preds_nf = cross_val_predict(pipe_no_fe, X_tr_nf, y_tr_nf, cv=skf, method='predict')
cv_proba_nf = cross_val_predict(pipe_no_fe, X_tr_nf, y_tr_nf, cv=skf, method='predict_proba')[:, 1]
nf_cv_metrics = evaluate_model(y_tr_nf, cv_preds_nf, cv_proba_nf)
print(f"  Without FE (RF_balanced, T0 CV): At-risk Recall={nf_cv_metrics['at_risk_recall']:.3f}, "
      f"F1={nf_cv_metrics['at_risk_f1']:.3f}, PR-AUC={nf_cv_metrics['pr_auc']:.3f}")

# ============================================================
# PHASE 6: SMOTE TEST
# ============================================================

print("\n" + "=" * 70)
print("PHASE 6: SMOTE COMPARISON")
print("=" * 70)

# SMOTE inside pipeline
smote_pipe = ImbPipeline([
    ('preprocess', preprocessor_no_fe),
    ('smote', SMOTE(random_state=RANDOM_STATE)),
    ('clf', RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE))
])

cv_preds_smote = cross_val_predict(smote_pipe, X_tr_nf, y_tr_nf, cv=skf, method='predict')
smote_metrics = evaluate_model(y_tr_nf, cv_preds_smote)
print(f"  SMOTE + RF (no class_weight): At-risk Recall={smote_metrics['at_risk_recall']:.3f}, "
      f"F1={smote_metrics['at_risk_f1']:.3f}")

# ============================================================
# PHASE 11: FEATURE IMPORTANCE
# ============================================================

print("\n" + "=" * 70)
print("PHASE 11: FEATURE IMPORTANCE")
print("=" * 70)

for sc in ['T0', 'T1', 'T2']:
    preprocessor_fi, feat_cols_fi = build_preprocessor(sc)
    X_fi = mat_a[feat_cols_fi]
    y_fi = (mat_a['G3'] < 10).astype(int)

    pipe_fi = Pipeline([('preprocess', preprocessor_fi),
                        ('clf', RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE))])
    pipe_fi.fit(X_fi, y_fi)

    # Get feature names after OHE
    ohe_names = pipe_fi.named_steps['preprocess'].get_feature_names_out()
    importances = pipe_fi.named_steps['clf'].feature_importances_
    imp_df = pd.DataFrame({'feature': ohe_names, 'importance': importances}).sort_values('importance', ascending=False)

    print(f"\n  Top 10 features ({sc}):")
    for _, row in imp_df.head(10).iterrows():
        print(f"    {row['feature']:35s} {row['importance']:.4f}")

# ============================================================
# PHASE 12: FAIRNESS CHECKS (T0, RF_balanced)
# ============================================================

print("\n" + "=" * 70)
print("PHASE 12: FAIRNESS CHECKS")
print("=" * 70)

scenario = 'T0'
preprocessor_fair, feat_cols_fair = build_preprocessor(scenario)
df_fair = mat_a.copy()
X_fair = df_fair[feat_cols_fair]
y_fair = (df_fair['G3'] < 10).astype(int)

pipe_fair = Pipeline([('preprocess', preprocessor_fair),
                      ('clf', RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE))])

# Use CV predictions for fairness analysis
skf_fair = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
y_pred_fair = cross_val_predict(pipe_fair, X_fair, y_fair, cv=skf_fair, method='predict')

fairness_results = []
for group_col in ['sex', 'address', 'school', 'internet']:
    groups = df_fair[group_col].unique()
    for g in groups:
        mask = df_fair[group_col] == g
        if mask.sum() < 10:
            continue
        y_g = y_fair[mask]
        pred_g = y_pred_fair[mask]
        if y_g.sum() == 0:
            continue
        rec = recall_score(y_g, pred_g, pos_label=1, zero_division=0)
        fnr = 1 - rec
        # FPR: among actual negatives, how many predicted positive
        neg_mask = y_g == 0
        if neg_mask.sum() > 0:
            fpr = (pred_g[neg_mask] == 1).sum() / neg_mask.sum()
        else:
            fpr = np.nan
        fairness_results.append({
            'group_variable': group_col,
            'group_value': g,
            'at_risk_recall': rec,
            'FNR': fnr,
            'FPR': fpr,
            'support_total': int(mask.sum()),
            'support_at_risk': int(y_g.sum())
        })
        print(f"  {group_col}={g}: Recall={rec:.3f}, FNR={fnr:.3f}, FPR={fpr:.3f}, n={mask.sum()}, at-risk={y_g.sum()}")

# ============================================================
# PHASE 13: PORTUGUESE DATASET VALIDATION
# ============================================================

print("\n" + "=" * 70)
print("PHASE 13: PORTUGUESE DATASET VALIDATION")
print("=" * 70)

# Run same T0 pipeline on Portuguese dataset separately
por_clean = por[por['G3'] > 0].copy()
y_por = (por_clean['G3'] < 10).astype(int)
print(f"  Portuguese (G3>0): {len(por_clean)} students")
print(f"  At-risk: {y_por.sum()} ({y_por.mean()*100:.1f}%)")
print(f"  Not-at-risk: {(1-y_por).sum()} ({(1-y_por).mean()*100:.1f}%)")

preprocessor_por, feat_cols_por = build_preprocessor('T0')
X_por = por_clean[feat_cols_por]

X_train_por, X_test_por, y_train_por, y_test_por = train_test_split(
    X_por, y_por, test_size=0.2, random_state=RANDOM_STATE, stratify=y_por
)

# Train on Portuguese
pipe_por = Pipeline([('preprocess', preprocessor_por),
                     ('clf', RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE))])

cv_preds_por = cross_val_predict(pipe_por, X_train_por, y_train_por, cv=skf, method='predict')
cv_proba_por = cross_val_predict(pipe_por, X_train_por, y_train_por, cv=skf, method='predict_proba')[:, 1]
por_metrics = evaluate_model(y_train_por, cv_preds_por, cv_proba_por)
print(f"\n  Portuguese T0 CV (RF_balanced):")
print(f"    At-risk Recall: {por_metrics['at_risk_recall']:.3f}")
print(f"    At-risk F1: {por_metrics['at_risk_f1']:.3f}")
print(f"    Balanced Accuracy: {por_metrics['balanced_accuracy']:.3f}")
print(f"    PR-AUC: {por_metrics['pr_auc']:.3f}")

# Cross-dataset validation: Train on Math, test on Portuguese
print("\n  Cross-dataset: Train on Math → Test on Portuguese")
pipe_cross = Pipeline([('preprocess', preprocessor_por),
                       ('clf', RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=RANDOM_STATE))])
X_math_all = mat_a[feat_cols_por]
y_math_all = (mat_a['G3'] < 10).astype(int)
pipe_cross.fit(X_math_all, y_math_all)
y_pred_cross = pipe_cross.predict(X_por)
y_proba_cross = pipe_cross.predict_proba(X_por)[:, 1]
cross_metrics = evaluate_model(y_por, y_pred_cross, y_proba_cross)
print(f"    At-risk Recall: {cross_metrics['at_risk_recall']:.3f}")
print(f"    At-risk F1: {cross_metrics['at_risk_f1']:.3f}")
print(f"    Balanced Accuracy: {cross_metrics['balanced_accuracy']:.3f}")

# ============================================================
# SAVE RESULTS
# ============================================================

print("\n" + "=" * 70)
print("SAVING RESULTS")
print("=" * 70)

# Main results
results_df = pd.DataFrame(cv_results_all)
results_df.to_csv(OUT / "improved_model_metrics.csv", index=False)
print(f"  Saved: {OUT / 'improved_model_metrics.csv'}")

# Threshold results
thresh_df = pd.DataFrame(threshold_results)
thresh_df.to_csv(OUT / "threshold_analysis.csv", index=False)
print(f"  Saved: {OUT / 'threshold_analysis.csv'}")

# Fairness results
fairness_df = pd.DataFrame(fairness_results)
fairness_df.to_csv(OUT / "fairness_analysis.csv", index=False)
print(f"  Saved: {OUT / 'fairness_analysis.csv'}")

# ============================================================
# SUMMARY TABLES
# ============================================================

print("\n" + "=" * 70)
print("FINAL SUMMARY — CV RESULTS (Variant A, T0)")
print("=" * 70)

cv_t0 = results_df[(results_df['variant']=='A_G3excluded') &
                    (results_df['scenario']=='T0') &
                    (results_df['eval_type']=='CV_5fold')]

cols_show = ['model', 'at_risk_recall', 'at_risk_precision', 'at_risk_f1',
             'macro_f1', 'balanced_accuracy', 'roc_auc', 'pr_auc']
if len(cv_t0) > 0:
    print(cv_t0[cols_show].sort_values('at_risk_f1', ascending=False).to_string(index=False))

print("\n" + "=" * 70)
print("FINAL SUMMARY — CV RESULTS (Variant A, T1)")
print("=" * 70)

cv_t1 = results_df[(results_df['variant']=='A_G3excluded') &
                    (results_df['scenario']=='T1') &
                    (results_df['eval_type']=='CV_5fold')]
if len(cv_t1) > 0:
    print(cv_t1[cols_show].sort_values('at_risk_f1', ascending=False).to_string(index=False))

print("\n" + "=" * 70)
print("THRESHOLD ANALYSIS — Best Thresholds (T0)")
print("=" * 70)

for m in ['RF_300_balanced', 'XGBoost_weighted', 'LightGBM_balanced']:
    sub = thresh_df[thresh_df['model']==m][['threshold','at_risk_recall','at_risk_precision','at_risk_f1','balanced_accuracy']]
    print(f"\n  {m}:")
    print(sub.to_string(index=False))

print("\n\nDONE.")
