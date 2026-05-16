# OULAD Multi-Source Comparative Analysis Report

**Project:** FSH Akademi — Early Warning System (EWS) for Student Performance Prediction  
**Date:** 2026-05-16  
**Analyst:** Data Engineering Agent (Claude)

---

## 1. Executive Summary

Four data sources for the Open University Learning Analytics Dataset (OULAD) were evaluated. Three were successfully ingested; one (Source 4) is an internal OU server that is not publicly accessible. **All three accessible sources contain identical data** — the same 7 tables, same 32,593 student records, same 10.6M VLE interaction rows. The only differences are in missing-value encoding. **No source provides additional features or tables over any other.**

**Verdict:** Use **Source 1 (KMi Official Portal)** as the canonical source with a standardized ingestion pipeline. Merging across sources provides **zero analytical advantage**.

---

## 2. Source Accessibility Summary

| Source | Name | URL Status | Data Retrieved | Format |
|--------|------|-----------|----------------|--------|
| 1 | KMi Official Portal | **Accessible** (ZIP download) | 7 CSV files, ~46.7 MB compressed | Raw CSV |
| 2 | UCI ML Repository | **Accessible** (direct ZIP) | 7 CSV + 1 metadata file, ~46.7 MB | Raw CSV |
| 3 | GitHub R Package | **Accessible** (per-file download) | 7 .rda files → CSV conversion | R .rda → CSV |
| 4 | Mashup RData | **Unreachable** (internal OU server) | N/A | .RData |

---

## 3. Schema Comparison

All three accessible sources share **identical schemas** — same column names, same table structure.

### 3.1 Table Inventory (7 tables)

| Table | Rows | Columns | Primary Key | Description |
|-------|------|---------|-------------|-------------|
| `courses` | 22 | 3 | `(code_module, code_presentation)` | Module catalog with duration |
| `assessments` | 206 | 6 | `id_assessment` | Assessment metadata and deadlines |
| `vle` | 6,364 | 6 | `id_site` | VLE material catalog |
| `studentInfo` | 32,593 | 12 | `(id_student, code_module, code_presentation)` | Demographics + final_result (target) |
| `studentRegistration` | 32,593 | 5 | — | Registration/unregistration timestamps |
| `studentAssessment` | 173,912 | 5 | — | Individual assessment scores |
| `studentVle` | 10,655,280 | 6 | — | Daily VLE click interactions |

### 3.2 Column-Level Schema (All Sources Identical)

```
courses:             code_module, code_presentation, module_presentation_length
assessments:         code_module, code_presentation, id_assessment, assessment_type, date, weight
vle:                 id_site, code_module, code_presentation, activity_type, week_from, week_to
studentInfo:         code_module, code_presentation, id_student, gender, region,
                     highest_education, imd_band, age_band, num_of_prev_attempts,
                     studied_credits, disability, final_result
studentRegistration: code_module, code_presentation, id_student, date_registration, date_unregistration
studentAssessment:   id_assessment, id_student, date_submitted, is_banked, score
studentVle:          code_module, code_presentation, id_student, id_site, date, sum_click
```

### 3.3 Naming Differences (cosmetic only)

| Concept | KMi/UCI File Name | GitHub File Name |
|---------|-------------------|------------------|
| Courses | `courses.csv` | `course.csv` |
| Assessments | `assessments.csv` | `assessment.csv` |
| Student info | `studentInfo.csv` | `student.csv` |
| Student registration | `studentRegistration.csv` | `student_registration.csv` |
| Student assessment | `studentAssessment.csv` | `student_assessment.csv` |
| Student VLE | `studentVle.csv` | `student_vle.csv` |
| VLE | `vle.csv` | `vle.csv` |

---

## 4. Data Quality Scores

### 4.1 Missing Value Encoding (Root Cause of All Differences)

| Column with Missing Values | KMi (Source 1) | UCI (Source 2) | GitHub (Source 3) | Count |
|---------------------------|----------------|----------------|-------------------|-------|
| `assessments.date` | empty string `""` | `?` | `NaN` (float) | 11 |
| `vle.week_from` | `""` | `?` | `NaN` | 5,243 |
| `vle.week_to` | `""` | `?` | `NaN` | 5,243 |
| `studentInfo.imd_band` | `""` | `?` | `NaN` | 1,111 |
| `studentRegistration.date_registration` | `""` | `?` | `NaN` | 45 |
| `studentRegistration.date_unregistration` | `""` | `?` | `NaN` | 22,521 |
| `studentAssessment.score` | `""` | `?` | `NaN` | 173 |
| `studentAssessment.is_banked` | `0/1` (int) | `0/1` (int) | `True/False` (bool) | — |

### 4.2 Completeness Scores per Table

| Table | Total Cells | Missing Cells | Completeness |
|-------|------------|---------------|-------------|
| `courses` | 66 | 0 | **100.00%** |
| `assessments` | 1,236 | 11 | **99.11%** |
| `vle` | 38,184 | 10,486 | **72.54%** |
| `studentInfo` | 391,116 | 1,111 | **99.72%** |
| `studentRegistration` | 162,965 | 22,566 | **86.15%** |
| `studentAssessment` | 869,560 | 173 | **99.98%** |
| `studentVle` | 63,931,680 | 0 | **100.00%** |

### 4.3 Data Quality Score Card

| Source | Schema Integrity | Type Correctness | NA Handling | Overall Quality |
|--------|-----------------|------------------|-------------|-----------------|
| KMi (Source 1) | 10/10 | 7/10 (empty strings → object dtype) | 6/10 (empty strings) | **7.7/10** |
| UCI (Source 2) | 10/10 | 7/10 (`?` → object dtype) | 6/10 (`?` strings) | **7.7/10** |
| GitHub (Source 3) | 10/10 | 10/10 (proper NaN, correct dtypes) | 10/10 (native NA) | **10/10** |

---

## 5. Merge Viability Matrix

### Can Source X merge with Source Y?

| | Source 1 (KMi) | Source 2 (UCI) | Source 3 (GitHub) | Source 4 (Mashup) |
|---|---|---|---|---|
| **Source 1 (KMi)** | — | REDUNDANT | REDUNDANT | Unknown |
| **Source 2 (UCI)** | REDUNDANT | — | REDUNDANT | Unknown |
| **Source 3 (GitHub)** | REDUNDANT | REDUNDANT | — | Unknown |
| **Source 4 (Mashup)** | Unknown | Unknown | Unknown | — |

### Merge Viability Verdict

**MERGING IS NOT VIABLE AND NOT NEEDED.** All three accessible sources contain byte-for-byte identical data (after normalizing missing-value encoding). Merging would produce:
- Zero additional features
- Zero additional rows  
- Zero additional tables
- Only redundant noise and pipeline complexity

Source 4 (Mashup) is described as an "optimized subset" of the same data — even if accessible, it would be a strict subset, not an enrichment.

---

## 6. Temporal Granularity Analysis (EWS Relevance)

### 6.1 Time Reference System
All temporal fields use **relative days from module-presentation start** (day 0 = first day of the module). Negative values indicate pre-course events.

### 6.2 Temporal Fields Available

| Field | Table | Granularity | Range | EWS Utility |
|-------|-------|-------------|-------|-------------|
| `date` | assessments | Day | [19, 269] | Assessment deadline scheduling |
| `date_submitted` | studentAssessment | Day | [-11, 608] | Submission timing (early/late detection) |
| `date_registration` | studentRegistration | Day | [-265, 235] | Early engagement signal |
| `date_unregistration` | studentRegistration | Day | [-20, 281] | Dropout timestamp (**key EWS target**) |
| `date` | studentVle | Day | [-24, 269+] | Daily behavioral time-series (**primary EWS signal**) |
| `week_from`/`week_to` | vle | Week | [0, 39] | Material scheduling (82% missing) |
| `module_presentation_length` | courses | Day | [234, 269] | Module duration context |

### 6.3 EWS Signal Assessment
- **studentVle** (10.6M rows, daily granularity): **Strongest signal** — daily click-level behavioral data supports sliding-window, time-series, and sequential modeling.
- **studentAssessment**: **Second strongest** — assessment score trajectories + submission timing.
- **studentRegistration**: **Dropout ground truth** — unregistration dates serve as dropout event labels.
- **vle.week_from/week_to**: **Weak utility** — 82% missing values, weekly granularity only.

---

## 7. Target Variable Distribution

| final_result | Count | Percentage | EWS Relevance |
|-------------|-------|------------|---------------|
| Pass | 12,361 | 37.9% | Positive outcome |
| **Withdrawn** | **10,156** | **31.2%** | **Primary EWS target** |
| Fail | 7,052 | 21.6% | Secondary EWS target |
| Distinction | 3,024 | 9.3% | Positive outcome |

**Class balance note:** Withdrawal+Fail = 52.8% — nearly balanced binary classification when combined as "at-risk."

---

## 8. Primary/Foreign Key Integrity

All keys validated against the UCI source (identical across all sources):

| Table | Key Type | Key Columns | Unique Values | Duplicates | Null FKs |
|-------|----------|-------------|---------------|------------|----------|
| courses | PK | (code_module, code_presentation) | 22 | 0 | 0 |
| assessments | PK | id_assessment | 206 | 0 | 0 |
| vle | PK | id_site | 6,364 | 0 | 0 |
| studentInfo | PK | (id_student, code_module, code_presentation) | 32,593 | 0 | 0 |
| studentAssessment | FK | id_assessment → assessments | 188 | — | 0 |
| studentAssessment | FK | id_student → studentInfo | 23,369 | — | 0 |
| studentVle | FK | (id_student, id_site, code_module, code_presentation) | — | — | 0 |

**Referential integrity is clean.** No orphan foreign keys detected.

---

## 9. Definitive Architectural Recommendation

### Primary Source: **Source 1 (KMi Official Portal)**

**Reasons:**
1. **Canonical origin** — all other sources derive from this exact data.
2. **Complete** — all 7 tables, no subsetting or transformation applied.
3. **Maintained** — hosted by the dataset creators at the Knowledge Media Institute.
4. **CC-BY 4.0 licensed** — permissive for research and commercial use.

### Why Not the Others?

| Source | Rejection Reason |
|--------|-----------------|
| UCI (Source 2) | Same data, but adds `?` markers for missing values (requires extra cleaning). No additional value. |
| GitHub (Source 3) | Same data, cleaner types — but R package format adds dependency complexity. CSVs are derived, not canonical. |
| Mashup (Source 4) | Internal server, unreachable. Documented as a subset, not an enrichment. |

### Pipeline Architecture

```
KMi ZIP Download → Extract CSVs → Standardize NA encoding → Type casting → Validated Parquet store
```

---

## 10. Recommended Ingestion Pipeline

See `scripts/ews_ingestion_pipeline.py` for the production-ready implementation.
