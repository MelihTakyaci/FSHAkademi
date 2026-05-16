# Grand Model Arena Results

**Observation Window:** Day 0 → Day 30
**Features:** 71
**Samples:** 26074 train / 6518 test


====================================================================================================
  GRAND MODEL ARENA — Day 30 Early Warning System Benchmark
====================================================================================================

| Rank | Model | Family | Accuracy | Precision | Recall | F1-Score | ROC-AUC | Time (s) |
|-----:|:------|:-------|:--------:|:---------:|:------:|:--------:|:-------:|--------:|
| 1 |  **Random Forest** | Tree Ensemble | 0.7665 | 0.8095 | 0.7295 | 0.7674 |  **0.8533** | 2.21 |
| 2 | XGBoost | Gradient Boosting | 0.7662 | 0.7965 | 0.7484 | 0.7717 | 0.8523 | 0.91 |
| 3 | LightGBM | Gradient Boosting | 0.7656 | 0.7983 | 0.7440 | 0.7702 | 0.8477 | 4.27 |
| 4 | SVM (RBF Kernel) | Support Vector Machine | 0.7619 | 0.8072 | 0.7214 | 0.7619 | 0.8412 | 48.32 |
| 5 | Logistic Regression | Linear | 0.7383 | 0.7556 | 0.7455 | 0.7505 | 0.8198 | 0.15 |
| 6 | MLP Neural Network | Neural Network | 0.7432 | 0.7842 | 0.7086 | 0.7445 | 0.8186 | 1.35 |
| 7 | K-Nearest Neighbors | Distance-Based | 0.7204 | 0.7626 | 0.6830 | 0.7206 | 0.7929 | 0.00 |
| 8 | Gaussian Naive Bayes | Probabilistic | 0.6486 | 0.6216 | 0.8544 | 0.7197 | 0.7538 | 0.01 |

────────────────────────────────────────────────────────────────────────────────────────────────────
  CHAMPION (by ROC-AUC):  Random Forest  [AUC=0.8533  F1=0.7674  Recall=0.7295]
  BEST RECALL:            Gaussian Naive Bayes  [Recall=0.8544  AUC=0.7538]
────────────────────────────────────────────────────────────────────────────────────────────────────

  Positive class: At-Risk (Withdrawn + Fail)
  Observation window: Day 0 → Day 30  |  Features: 71
  Split: 80/20 stratified  |  Scaling: StandardScaler for non-tree models
