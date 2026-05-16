# Hyperparameter Tuning & Threshold Optimization Results

**Observation Window:** Day 0 → Day 30
**Optimization:** Optuna TPE, 80 trials, 5-Fold Stratified CV
**Objective:** Maximize ROC-AUC (CV), then optimize threshold for F1

| Model | Threshold | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|:------|:---------:|:--------:|:---------:|:------:|:--------:|:-------:|
| XGBoost (Baseline)        | 0.500     | 0.7662   | 0.7965    | 0.7484 | 0.7717   | 0.8523  |
| LightGBM (Baseline)       | 0.500     | 0.7656   | 0.7983    | 0.7440 | 0.7702   | 0.8477  |
| XGBoost (Tuned)           | 0.410     | 0.7628   | 0.7540    | 0.8175 | 0.7845   | 0.8583  |
| LightGBM (Tuned)          | 0.385     | 0.7563   | 0.7379    | 0.8350 | 0.7834   | 0.8580  |

## Optimized XGBoost Hyperparameters

- `learning_rate`: 0.011107829693010265
- `max_depth`: 6
- `min_child_weight`: 15
- `subsample`: 0.6473457359650581
- `colsample_bytree`: 0.7116935026054819
- `reg_alpha`: 0.0013031233055374807
- `reg_lambda`: 3.915657174330894
- `gamma`: 4.59859346798425
- Optimal threshold: **0.410**

## Optimized LightGBM Hyperparameters

- `learning_rate`: 0.013168082064333663
- `max_depth`: 6
- `num_leaves`: 45
- `min_child_samples`: 14
- `subsample`: 0.738994372430632
- `colsample_bytree`: 0.6557084885160184
- `reg_alpha`: 0.006911465125725509
- `reg_lambda`: 8.255210748085167
- Optimal threshold: **0.385**
