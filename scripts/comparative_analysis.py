"""
OULAD Comparative Analysis: Source 2 (UCI) vs Source 3 (GitHub R Package)
Schema comparison, quality profiling, and mergeability assessment.
"""
import pandas as pd
import numpy as np
import hashlib
import json
from pathlib import Path

BASE = Path("/Users/melihtakyaci/FSHAkademi/data")
S2 = BASE / "source2_uci"
S3 = BASE / "source3_github"

# ─── Table name mapping (UCI uses different naming than GitHub) ───
TABLE_MAP = {
    "courses":              ("courses.csv",              "course.csv"),
    "assessments":          ("assessments.csv",          "assessment.csv"),
    "vle":                  ("vle.csv",                  "vle.csv"),
    "studentInfo":          ("studentInfo.csv",          "student.csv"),
    "studentRegistration":  ("studentRegistration.csv",  "student_registration.csv"),
    "studentAssessment":    ("studentAssessment.csv",    "student_assessment.csv"),
    "studentVle":           ("studentVle.csv",           "student_vle.csv"),
}

print("=" * 80)
print("OULAD COMPARATIVE ANALYSIS: UCI (Source 2) vs GitHub (Source 3)")
print("=" * 80)

# ─── 1. Schema Comparison ───
print("\n\n" + "─" * 80)
print("1. SCHEMA COMPARISON")
print("─" * 80)

schema_report = {}
for table_name, (s2_file, s3_file) in TABLE_MAP.items():
    s2_path = S2 / s2_file
    s3_path = S3 / s3_file

    s2_df = pd.read_csv(s2_path, nrows=0)
    s3_df = pd.read_csv(s3_path, nrows=0)

    s2_cols = set(s2_df.columns)
    s3_cols = set(s3_df.columns)

    common = s2_cols & s3_cols
    only_s2 = s2_cols - s3_cols
    only_s3 = s3_cols - s2_cols

    schema_report[table_name] = {
        "s2_columns": sorted(s2_cols),
        "s3_columns": sorted(s3_cols),
        "common": sorted(common),
        "only_in_uci": sorted(only_s2),
        "only_in_github": sorted(only_s3),
        "schemas_identical": s2_cols == s3_cols,
    }

    status = "IDENTICAL" if s2_cols == s3_cols else "DIFFERS"
    print(f"\n  [{status}] {table_name}")
    print(f"    UCI columns ({len(s2_cols)}): {sorted(s2_cols)}")
    print(f"    GitHub columns ({len(s3_cols)}): {sorted(s3_cols)}")
    if only_s2:
        print(f"    Only in UCI: {sorted(only_s2)}")
    if only_s3:
        print(f"    Only in GitHub: {sorted(only_s3)}")

# ─── 2. Row Count & Data Shape Comparison ───
print("\n\n" + "─" * 80)
print("2. ROW COUNT & SHAPE COMPARISON")
print("─" * 80)

shape_report = {}
for table_name, (s2_file, s3_file) in TABLE_MAP.items():
    # For large files, just count rows
    if table_name == "studentVle":
        s2_count = sum(1 for _ in open(S2 / s2_file)) - 1  # minus header
        s3_count = sum(1 for _ in open(S3 / s3_file)) - 1
        s2_cols = pd.read_csv(S2 / s2_file, nrows=0).shape[1]
        s3_cols = pd.read_csv(S3 / s3_file, nrows=0).shape[1]
    else:
        s2_df = pd.read_csv(S2 / s2_file)
        s3_df = pd.read_csv(S3 / s3_file)
        s2_count, s2_cols = s2_df.shape
        s3_count, s3_cols = s3_df.shape

    match = "MATCH" if s2_count == s3_count else "MISMATCH"
    shape_report[table_name] = {
        "uci_rows": s2_count, "uci_cols": s2_cols,
        "github_rows": s3_count, "github_cols": s3_cols,
        "rows_match": s2_count == s3_count,
    }
    print(f"  [{match}] {table_name}: UCI=({s2_count}, {s2_cols}) vs GitHub=({s3_count}, {s3_cols})")

# ─── 3. Data Quality Profiling (per table, per source) ───
print("\n\n" + "─" * 80)
print("3. DATA QUALITY PROFILING")
print("─" * 80)

quality_report = {}
for table_name, (s2_file, s3_file) in TABLE_MAP.items():
    if table_name == "studentVle":
        # Sample-based profiling for the massive file
        s2_df = pd.read_csv(S2 / s2_file, nrows=100000)
        s3_df = pd.read_csv(S3 / s3_file, nrows=100000)
        sample_note = " (sampled 100K rows)"
    else:
        s2_df = pd.read_csv(S2 / s2_file)
        s3_df = pd.read_csv(S3 / s3_file)
        sample_note = ""

    print(f"\n  Table: {table_name}{sample_note}")

    for label, df in [("UCI", s2_df), ("GitHub", s3_df)]:
        total_cells = df.shape[0] * df.shape[1]
        null_cells = df.isnull().sum().sum()
        completeness = ((total_cells - null_cells) / total_cells * 100) if total_cells > 0 else 0

        null_by_col = df.isnull().sum()
        null_pct = (null_by_col / len(df) * 100).round(2)
        cols_with_nulls = null_pct[null_pct > 0].to_dict()

        dtype_map = df.dtypes.astype(str).to_dict()

        key = f"{table_name}_{label}"
        quality_report[key] = {
            "rows": len(df),
            "columns": df.shape[1],
            "total_cells": total_cells,
            "null_cells": int(null_cells),
            "completeness_pct": round(completeness, 4),
            "columns_with_nulls": cols_with_nulls,
            "dtypes": dtype_map,
        }

        print(f"    {label}: {len(df)} rows, completeness={completeness:.2f}%")
        if cols_with_nulls:
            for col, pct in cols_with_nulls.items():
                print(f"      -> {col}: {pct}% null")
        print(f"      Dtypes: {dtype_map}")

# ─── 4. Content-Level Hash Comparison (verify identical data) ───
print("\n\n" + "─" * 80)
print("4. CONTENT-LEVEL COMPARISON (row-by-row hash)")
print("─" * 80)

content_report = {}
for table_name, (s2_file, s3_file) in TABLE_MAP.items():
    if table_name == "studentVle":
        # Compare first and last 10K rows
        s2_head = pd.read_csv(S2 / s2_file, nrows=10000)
        s3_head = pd.read_csv(S3 / s3_file, nrows=10000)

        # Align columns
        common_cols = sorted(set(s2_head.columns) & set(s3_head.columns))
        s2_head = s2_head[common_cols].sort_values(common_cols).reset_index(drop=True)
        s3_head = s3_head[common_cols].sort_values(common_cols).reset_index(drop=True)

        match = s2_head.equals(s3_head)
        content_report[table_name] = {"method": "head_10K_sorted", "identical": match}
        status = "IDENTICAL (head 10K sorted)" if match else "DIFFERS (head 10K sorted)"
    else:
        s2_df = pd.read_csv(S2 / s2_file)
        s3_df = pd.read_csv(S3 / s3_file)

        # Align columns to common set
        common_cols = sorted(set(s2_df.columns) & set(s3_df.columns))
        s2_aligned = s2_df[common_cols].sort_values(common_cols).reset_index(drop=True)
        s3_aligned = s3_df[common_cols].sort_values(common_cols).reset_index(drop=True)

        # Fill NaN consistently for comparison
        s2_hash = hashlib.md5(pd.util.hash_pandas_object(s2_aligned.fillna("__NULL__")).values.tobytes()).hexdigest()
        s3_hash = hashlib.md5(pd.util.hash_pandas_object(s3_aligned.fillna("__NULL__")).values.tobytes()).hexdigest()

        match = s2_hash == s3_hash
        content_report[table_name] = {
            "method": "full_hash",
            "uci_hash": s2_hash,
            "github_hash": s3_hash,
            "identical": match,
        }
        status = "IDENTICAL" if match else "DIFFERS"

        if not match:
            # Find where they differ
            diff_mask = (s2_aligned != s3_aligned) & ~(s2_aligned.isnull() & s3_aligned.isnull())
            diff_count = diff_mask.sum().sum()
            content_report[table_name]["diff_cells"] = int(diff_count)
            status += f" ({diff_count} cells differ)"

    print(f"  [{status}] {table_name}")

# ─── 5. Key Analysis for Mergeability ───
print("\n\n" + "─" * 80)
print("5. PRIMARY/FOREIGN KEY ANALYSIS")
print("─" * 80)

key_defs = {
    "courses":             {"pk": ["code_module", "code_presentation"]},
    "assessments":         {"pk": ["id_assessment"], "fk": ["code_module", "code_presentation"]},
    "vle":                 {"pk": ["id_site"], "fk": ["code_module", "code_presentation"]},
    "studentInfo":         {"pk": ["id_student", "code_module", "code_presentation"]},
    "studentRegistration": {"fk": ["id_student", "code_module", "code_presentation"]},
    "studentAssessment":   {"fk": ["id_assessment", "id_student"]},
    "studentVle":          {"fk": ["id_student", "code_module", "code_presentation", "id_site"]},
}

# Check key uniqueness and referential integrity using UCI source
print("\n  Loading UCI tables for key validation...")
tables = {}
for table_name, (s2_file, _) in TABLE_MAP.items():
    if table_name == "studentVle":
        tables[table_name] = pd.read_csv(S2 / s2_file, nrows=500000)
    else:
        tables[table_name] = pd.read_csv(S2 / s2_file)

for table_name, keys in key_defs.items():
    df = tables[table_name]
    print(f"\n  {table_name}:")

    if "pk" in keys:
        pk_cols = keys["pk"]
        avail = [c for c in pk_cols if c in df.columns]
        if avail:
            dupes = df.duplicated(subset=avail, keep=False).sum()
            unique_count = df[avail].drop_duplicates().shape[0]
            print(f"    PK {avail}: {unique_count} unique values, {dupes} duplicate rows")

    if "fk" in keys:
        for fk_col in keys["fk"]:
            if fk_col in df.columns:
                nulls = df[fk_col].isnull().sum()
                unique = df[fk_col].nunique()
                print(f"    FK {fk_col}: {unique} unique values, {nulls} nulls")

# ─── 6. Temporal Granularity Analysis ───
print("\n\n" + "─" * 80)
print("6. TEMPORAL GRANULARITY ANALYSIS (for EWS)")
print("─" * 80)

# Assessments dates
assess = tables["assessments"]
print(f"\n  assessments.date range: [{assess['date'].min()}, {assess['date'].max()}] (days from start)")
print(f"    Missing dates: {assess['date'].isnull().sum()} / {len(assess)}")

# Student assessment submission dates
sa = tables["studentAssessment"]
print(f"\n  studentAssessment.date_submitted range: [{sa['date_submitted'].min()}, {sa['date_submitted'].max()}]")
print(f"    Missing submissions: {sa['date_submitted'].isnull().sum()} / {len(sa)}")

# Student registration dates
sr = tables["studentRegistration"]
print(f"\n  studentRegistration.date_registration range: [{sr['date_registration'].min()}, {sr['date_registration'].max()}]")
print(f"    Missing registration dates: {sr['date_registration'].isnull().sum()} / {len(sr)}")
print(f"    date_unregistration present: {sr['date_unregistration'].notna().sum()} / {len(sr)} ({sr['date_unregistration'].notna().mean()*100:.1f}%)")

# studentVle temporal
svle = tables["studentVle"]
print(f"\n  studentVle.date range (sample): [{svle['date'].min()}, {svle['date'].max()}] (daily granularity)")
print(f"    Missing dates: {svle['date'].isnull().sum()} / {len(svle)}")

# VLE week ranges
vle = tables["vle"]
print(f"\n  vle.week_from range: [{vle['week_from'].min()}, {vle['week_from'].max()}]")
print(f"  vle.week_to range: [{vle['week_to'].min()}, {vle['week_to'].max()}]")
print(f"    Missing week_from: {vle['week_from'].isnull().sum()} / {len(vle)}")
print(f"    Missing week_to: {vle['week_to'].isnull().sum()} / {len(vle)}")

# Course lengths
courses = tables["courses"]
print(f"\n  courses.module_presentation_length values: {sorted(courses['module_presentation_length'].unique())}")

# ─── 7. Target Variable Distribution ───
print("\n\n" + "─" * 80)
print("7. TARGET VARIABLE DISTRIBUTION (final_result)")
print("─" * 80)

si = tables["studentInfo"]
print(f"\n  Total students: {len(si)}")
print(f"  final_result distribution:")
for val, cnt in si['final_result'].value_counts().items():
    print(f"    {val}: {cnt} ({cnt/len(si)*100:.1f}%)")

# ─── Save full report ───
full_report = {
    "schema_comparison": schema_report,
    "shape_comparison": shape_report,
    "quality_profiling": quality_report,
    "content_comparison": content_report,
}

out = BASE / "comparative_analysis.json"
with open(out, 'w') as f:
    json.dump(full_report, f, indent=2)
print(f"\n\nFull report saved to {out}")
