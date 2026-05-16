# Architecture and Decision Records

**Project:** FSH Akademi — Early Warning System (EWS) for Student Performance Prediction  
**Dataset:** Open University Learning Analytics Dataset (OULAD)  
**Last Updated:** 2026-05-16

---

## Table of Contents

1. [Completed Workflows](#1-completed-workflows)
2. [Architectural Decision Records](#2-architectural-decision-records)
   - [ADR-001: Canonical Data Source Selection](#adr-001-canonical-data-source-selection)
   - [ADR-002: Storage Format Standardization](#adr-002-storage-format-standardization)
   - [ADR-003: Target Variable Definition](#adr-003-target-variable-definition)
   - [ADR-004: Primary Behavioral Signal Identification](#adr-004-primary-behavioral-signal-identification)
3. [Project Infrastructure](#3-project-infrastructure)
4. [Workflow Plan: Next Phases](#4-workflow-plan-next-phases)

---

## 1. Completed Workflows

### 1.1 Multi-Source Data Ingestion and Comparative Analysis

**Status:** Completed  
**Date:** 2026-05-16  
**Artifacts:** `reports/OULAD_Source_Analysis_Report.md`, `data/comparative_analysis.json`

Four candidate data sources for the OULAD dataset were programmatically evaluated:

| Source | Origin | Accessibility | Outcome |
|--------|--------|---------------|---------|
| KMi Official Portal | analyse.kmi.open.ac.uk | Accessible (ZIP) | Selected as canonical |
| UCI ML Repository | archive.ics.uci.edu | Accessible (ZIP) | Redundant; rejected |
| GitHub R Package | github.com/jakubkuzilek/oulad | Accessible (.rda) | Redundant; rejected |
| Mashup RData | kmi-web29.open.ac.uk (internal) | Unreachable | Unavailable; excluded |

**Key Finding:** All three accessible sources contain byte-for-byte identical data across 7 relational tables (32,593 student-module registrations, 10,655,280 VLE interaction rows). The only variation is missing-value encoding: empty strings (KMi), `?` literals (UCI), and native `NaN` (GitHub R package). Cross-source merging yields zero analytical advantage.

### 1.2 Data Cleaning and Parquet Conversion Pipeline

**Status:** Completed  
**Date:** 2026-05-16  
**Artifacts:** `src/data/ingestion_pipeline.py`, `data/ews_clean/*.parquet`

The canonical KMi source was ingested through an automated pipeline:

```
KMi ZIP Download → CSV Extraction → NA Sentinel Normalization → Strict Type Casting → Validation Gate → Parquet Serialization
```

**Output:** 7 validated Parquet files in `data/ews_clean/` totaling 30.1 MB (compressed from ~433 MB raw CSV). All tables passed primary key uniqueness, row count, and null constraint validation checks.

| Table | Rows | Columns | Completeness | Parquet Size |
|-------|------|---------|-------------|-------------|
| courses | 22 | 3 | 100.00% | 2.8 KB |
| assessments | 206 | 6 | 99.11% | 6.2 KB |
| vle | 6,364 | 6 | 72.54% | 45.3 KB |
| student_info | 32,593 | 12 | 99.72% | 274.3 KB |
| student_registration | 32,593 | 5 | 86.15% | 230.8 KB |
| student_assessment | 173,912 | 5 | 99.98% | 695.5 KB |
| student_vle | 10,655,280 | 6 | 100.00% | 28.9 MB |

---

## 2. Architectural Decision Records

### ADR-001: Canonical Data Source Selection

| Field | Value |
|-------|-------|
| **ID** | ADR-001 |
| **Status** | Accepted |
| **Date** | 2026-05-16 |
| **Deciders** | Data Engineering Team |

**Context:**  
The OULAD dataset is distributed across four independent sources, each with different formats (CSV, .rda, .RData) and hosting infrastructure. For a reproducible ML pipeline, a single canonical source must be designated to avoid provenance ambiguity and schema drift across experiments.

**Decision:**  
Adopt **Source 1 (KMi Official Portal, analyse.kmi.open.ac.uk)** as the sole canonical data origin for all downstream processing.

**Rationale:**
- The KMi portal is maintained by the dataset creators (Kuzilek, Hlosta, Zdrahal) at the Knowledge Media Institute, Open University.
- All other sources are derivative mirrors. Comparative hash analysis confirmed identical data content across all three accessible sources.
- The KMi source provides raw CSVs without any pre-applied transformations, preserving maximum fidelity to the original research instrument.
- Licensed under CC-BY 4.0, permitting unrestricted research and commercial use.

**Consequences:**
- The ingestion pipeline is coupled to a single upstream endpoint. If KMi becomes unavailable, UCI serves as a verified fallback (identical data, different NA encoding).
- All data provenance traces originate from a single MD5-verifiable archive.

---

### ADR-002: Storage Format Standardization

| Field | Value |
|-------|-------|
| **ID** | ADR-002 |
| **Status** | Accepted |
| **Date** | 2026-05-16 |
| **Deciders** | Data Engineering Team |

**Context:**  
Raw CSVs from the KMi source total approximately 433 MB on disk with suboptimal type inference (missing values encoded as empty strings cause numeric columns to parse as object dtype). The feature engineering and model training phases require repeated full-table scans over the 10.6M-row `student_vle` table, making I/O performance critical.

**Decision:**  
Convert all 7 tables from raw CSV to **Apache Parquet** format with strict schema enforcement, stored under `data/ews_clean/`.

**Rationale:**
- Parquet provides columnar storage with built-in compression, reducing total size from ~433 MB to 30.1 MB (93% reduction).
- Native support for nullable integer types (`Int16`, `Int32`) and categorical encoding eliminates the need for runtime type coercion during feature engineering.
- Parquet's columnar layout enables predicate pushdown and column pruning, directly benefiting the sliding-window aggregations required for time-series feature extraction over `student_vle`.
- `pyarrow` engine provides zero-copy reads into pandas DataFrames.

**Type Casting Decisions:**

| Column Type | Raw CSV Dtype | Parquet Dtype | Justification |
|-------------|---------------|---------------|---------------|
| Module/presentation codes | object | category | 7 modules × 4 presentations; category reduces memory 95%+ |
| Student/assessment IDs | int64 | int32 | Max ID < 2.1B; halves memory footprint |
| Day-relative dates | object (mixed with `""`) | Int16 (nullable) | Range [-265, 608] fits int16; nullable handles missing exam dates |
| Click counts | int64 | int32 | Max sum_click well within int32 range |
| Assessment scores | object (mixed with `""`) | Float32 (nullable) | 173 missing scores require nullable float |
| Boolean flags | int64 (0/1) | bool | Semantic correctness |

**Consequences:**
- All downstream code must read from `data/ews_clean/*.parquet`, never from raw CSVs.
- The Parquet schema acts as a contract; any future ingestion must pass the validation gate before overwriting.

---

### ADR-003: Target Variable Definition

| Field | Value |
|-------|-------|
| **ID** | ADR-003 |
| **Status** | Accepted |
| **Date** | 2026-05-16 |
| **Deciders** | Data Science Team |

**Context:**  
The `student_info.final_result` field contains four categorical outcomes: `Pass` (37.9%), `Withdrawn` (31.2%), `Fail` (21.6%), and `Distinction` (9.3%). The EWS must identify students who are at risk of negative outcomes early enough for intervention.

**Decision:**  
Define the prediction target as a **binary classification** task:

| Label | Mapping | Count | Proportion |
|-------|---------|-------|-----------|
| **At-Risk** (1) | Withdrawn + Fail | 17,208 | 52.8% |
| **Safe** (0) | Pass + Distinction | 15,385 | 47.2% |

**Rationale:**
- Combining `Withdrawn` and `Fail` into a single "At-Risk" class aligns with the intervention-oriented design of an EWS: both outcomes represent students who did not successfully complete the module and would benefit from proactive support.
- The resulting 52.8% / 47.2% split is near-balanced, eliminating the need for aggressive resampling techniques and simplifying threshold calibration.
- A binary target enables direct use of standard classification metrics (AUROC, F1, precision-recall) without the complexity of ordinal or multi-class evaluation.
- Separating `Withdrawn` from `Fail` in a multi-class setting would introduce label ambiguity: a student who withdraws early may have eventually failed, and the temporal overlap between these outcomes complicates clean multi-class boundaries.

**Consequences:**
- The multi-class signal (Distinction vs Pass vs Fail vs Withdrawn) is discarded at the target level. If fine-grained outcome prediction is later needed, a separate multi-class model should be trained.
- Class weights and threshold tuning remain viable tools despite near-balance, particularly if precision for the At-Risk class is prioritized over recall.

---

### ADR-004: Primary Behavioral Signal Identification

| Field | Value |
|-------|-------|
| **ID** | ADR-004 |
| **Status** | Accepted |
| **Date** | 2026-05-16 |
| **Deciders** | Data Science Team |

**Context:**  
The OULAD dataset contains three temporal data streams with potential predictive value for an EWS: VLE clickstream interactions (`student_vle`, 10.6M rows, daily granularity), assessment submission and scoring trajectories (`student_assessment`, 173K rows), and registration timing (`student_registration`, 32K rows). The EWS must identify at-risk students as early as possible in the module timeline, requiring features that capture behavioral dynamics over time.

**Decision:**  
Designate **`student_vle`** as the primary behavioral signal for time-series feature engineering, supplemented by `student_assessment` as a secondary signal.

**Rationale:**
- `student_vle` provides the highest temporal resolution (daily interactions per student per VLE resource) with 100% completeness (zero null values).
- At 10.6M rows spanning the full module timeline (day -24 to 269+), it supports sliding-window aggregations at arbitrary granularity (daily, weekly, cumulative).
- The clickstream captures continuous engagement patterns, not just discrete events. A student's decline in VLE activity is a well-documented leading indicator of withdrawal in learning analytics literature.
- `student_assessment` (173K rows) provides complementary assessment-trajectory features (score trends, submission latency) but fires only at assessment deadlines, limiting its temporal density.
- The VLE data can be decomposed by `activity_type` (20 categories including `forumng`, `oucontent`, `quiz`, etc.) to generate behavioral profiles distinguishing passive consumption from active participation.

**Feature Engineering Strategy (Planned):**

| Feature Family | Source Table | Granularity | Description |
|----------------|-------------|-------------|-------------|
| Engagement volume | student_vle | Daily/Weekly windows | Total clicks, active days, session counts |
| Activity diversity | student_vle + vle | Weekly windows | Entropy across activity types, resource breadth |
| Engagement trajectory | student_vle | Sliding windows | Week-over-week change rates, acceleration |
| Assessment performance | student_assessment | Per-assessment | Score, submission delta (deadline - submitted), trend |
| Demographic baseline | student_info | Static | Gender, region, prior attempts, IMD band, credits |

**Consequences:**
- Feature engineering must handle the 10.6M-row `student_vle` table efficiently; Parquet columnar storage and chunked processing are prerequisites.
- The sliding-window approach introduces a temporal cutoff parameter (the "observation window") that controls how much of the module timeline the model can see at prediction time. This parameter must be systematically varied during evaluation to measure early detection capability.

---

## 3. Project Infrastructure

### 3.1 Directory Layout

```
FSHAkademi/
├── data/
│   ├── ews_clean/                  # Validated Parquet files (pipeline output)
│   │   ├── courses.parquet
│   │   ├── assessments.parquet
│   │   ├── vle.parquet
│   │   ├── student_info.parquet
│   │   ├── student_registration.parquet
│   │   ├── student_assessment.parquet
│   │   └── student_vle.parquet
│   ├── comparative_analysis.json   # Source comparison results
│   └── ingestion_results.json      # Multi-source ingestion log
│
├── src/                            # Production Python package
│   ├── __init__.py
│   ├── data/                       # Data ingestion and loading
│   │   ├── __init__.py
│   │   ├── ingestion_pipeline.py   # KMi → Parquet canonical pipeline
│   │   └── loaders.py              # Parquet loading utilities
│   ├── features/                   # Feature engineering
│   │   ├── __init__.py
│   │   ├── temporal.py             # Sliding-window VLE aggregations
│   │   ├── assessment.py           # Assessment trajectory features
│   │   └── demographic.py          # Static demographic features
│   ├── models/                     # Model training and evaluation
│   │   ├── __init__.py
│   │   ├── train.py                # Training orchestration
│   │   ├── evaluate.py             # Metric computation and reporting
│   │   └── tuning.py               # Hyperparameter optimization
│   └── utils/                      # Shared utilities
│       ├── __init__.py
│       ├── metrics.py              # Custom EWS metrics
│       └── explainability.py       # SHAP integration and XAI utilities
│
├── notebooks/                      # Experimental Jupyter notebooks
│
├── docs/                           # Technical documentation
│   └── architecture_and_decisions.md
│
├── reports/                        # Generated analysis reports
│   └── OULAD_Source_Analysis_Report.md
│
├── scripts/                        # Standalone analysis scripts (legacy)
│   ├── comparative_analysis.py
│   ├── diff_investigation.py
│   └── ingest_all_sources.py
│
└── requirements.txt                # Python dependencies
```

### 3.2 Module Responsibilities

#### `src/data/` — Data Ingestion and Loading

Owns the full data lifecycle from remote fetch to validated local storage. The `ingestion_pipeline.py` module implements the canonical KMi-to-Parquet pipeline including download, NA normalization, type enforcement, and validation gating. The `loaders.py` module provides standardized Parquet reading functions that enforce the schema contract from ADR-002, ensuring all downstream consumers receive correctly typed DataFrames.

#### `src/features/` — Feature Engineering

Dedicated to transforming raw Parquet tables into ML-ready feature matrices. The module is organized by signal source:

- **`temporal.py`**: Sliding-window and cumulative aggregations over `student_vle` — the primary behavioral signal per ADR-004. Responsible for computing engagement volume metrics (total clicks, active days), activity diversity indices (entropy across `activity_type`), and engagement trajectory features (week-over-week change rates) at configurable observation windows.
- **`assessment.py`**: Assessment trajectory features from `student_assessment` — score trends, submission latency relative to deadlines, banked-credit detection, and weighted performance indices.
- **`demographic.py`**: Static feature extraction from `student_info` — encoding of categorical demographics (gender, region, education level, IMD band), prior attempt history, and credit load normalization.

#### `src/models/` — Model Training and Evaluation

Encapsulates the full training lifecycle:

- **`train.py`**: Training orchestration with support for multiple classifier backends (XGBoost, scikit-learn ensembles). Handles train/validation splitting with temporal awareness (no future data leakage), class weight configuration, and model serialization.
- **`evaluate.py`**: Standardized metric computation (AUROC, F1, precision, recall, confusion matrix) across multiple observation-window cutoffs. Produces evaluation reports that measure early detection capability as a function of how much module timeline the model observes.
- **`tuning.py`**: Hyperparameter optimization via cross-validated search, integrated with the evaluation pipeline for consistent metric reporting.

#### `src/utils/` — Shared Utilities

Cross-cutting concerns shared across modules:

- **`metrics.py`**: Custom evaluation metrics tailored to EWS requirements, including cost-sensitive metrics that weight false negatives (missed at-risk students) more heavily than false positives.
- **`explainability.py`**: SHAP-based model interpretability utilities — global feature importance, per-student local explanations, and temporal feature contribution analysis. Critical for establishing trust in EWS predictions among academic advisors and institutional stakeholders.

### 3.3 Data Flow

```
[KMi Portal]
     │
     ▼
src/data/ingestion_pipeline.py
     │
     ▼
data/ews_clean/*.parquet  ◄── Schema contract (ADR-002)
     │
     ├──► src/features/temporal.py      ──► VLE time-series features
     ├──► src/features/assessment.py    ──► Assessment trajectory features
     └──► src/features/demographic.py   ──► Static demographic features
              │
              ▼
         Feature Matrix (merged)
              │
              ▼
     src/models/train.py  ──► Trained model artifact
              │
              ▼
     src/models/evaluate.py  ──► Metrics + reports
              │
              ▼
     src/utils/explainability.py  ──► SHAP explanations
```

---

## 4. Workflow Plan: Next Phases

### Phase 2: Feature Engineering

| Step | Description | Module | Input | Output |
|------|-------------|--------|-------|--------|
| 2.1 | VLE sliding-window aggregation | `src/features/temporal.py` | `student_vle.parquet` + `vle.parquet` | Temporal feature matrix |
| 2.2 | Assessment trajectory extraction | `src/features/assessment.py` | `student_assessment.parquet` + `assessments.parquet` | Assessment feature matrix |
| 2.3 | Demographic encoding | `src/features/demographic.py` | `student_info.parquet` | Demographic feature matrix |
| 2.4 | Feature matrix assembly | `src/features/` | All feature matrices | Unified train-ready dataset |

### Phase 3: Model Training and Evaluation

| Step | Description | Module |
|------|-------------|--------|
| 3.1 | Temporal train/test split (by presentation) | `src/models/train.py` |
| 3.2 | Baseline model (Logistic Regression) | `src/models/train.py` |
| 3.3 | Gradient boosting (XGBoost) | `src/models/train.py` |
| 3.4 | Hyperparameter tuning | `src/models/tuning.py` |
| 3.5 | Multi-window evaluation | `src/models/evaluate.py` |
| 3.6 | SHAP interpretability analysis | `src/utils/explainability.py` |
