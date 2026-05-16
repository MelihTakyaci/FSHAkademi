"""
OULAD EWS Ingestion Pipeline
Canonical data pipeline: KMi download → Clean → Type-cast → Parquet store

Usage:
    python3 -m src.data.ingestion_pipeline
"""
import io
import zipfile
import hashlib
import requests
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "ews_clean"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

KMI_URL = "https://analyse.kmi.open.ac.uk/open-dataset/download"

MISSING_SENTINELS = ["?", ""]

TABLE_SCHEMAS = {
    "courses": {
        "file": "courses.csv",
        "dtypes": {
            "code_module": "category",
            "code_presentation": "category",
            "module_presentation_length": "int16",
        },
    },
    "assessments": {
        "file": "assessments.csv",
        "dtypes": {
            "code_module": "category",
            "code_presentation": "category",
            "id_assessment": "int32",
            "assessment_type": "category",
            "date": "Int16",  # nullable integer (exam dates can be NA)
            "weight": "float32",
        },
    },
    "vle": {
        "file": "vle.csv",
        "dtypes": {
            "id_site": "int32",
            "code_module": "category",
            "code_presentation": "category",
            "activity_type": "category",
            "week_from": "Int16",  # nullable (82% missing)
            "week_to": "Int16",
        },
    },
    "student_info": {
        "file": "studentInfo.csv",
        "dtypes": {
            "code_module": "category",
            "code_presentation": "category",
            "id_student": "int32",
            "gender": "category",
            "region": "category",
            "highest_education": "category",
            "imd_band": "category",
            "age_band": "category",
            "num_of_prev_attempts": "int8",
            "studied_credits": "int16",
            "disability": "category",
            "final_result": "category",
        },
    },
    "student_registration": {
        "file": "studentRegistration.csv",
        "dtypes": {
            "code_module": "category",
            "code_presentation": "category",
            "id_student": "int32",
            "date_registration": "Int16",
            "date_unregistration": "Int16",  # nullable (69% missing = non-withdrawn students)
        },
    },
    "student_assessment": {
        "file": "studentAssessment.csv",
        "dtypes": {
            "id_assessment": "int32",
            "id_student": "int32",
            "date_submitted": "int16",
            "is_banked": "bool",
            "score": "Float32",  # nullable (173 missing)
        },
    },
    "student_vle": {
        "file": "studentVle.csv",
        "dtypes": {
            "code_module": "category",
            "code_presentation": "category",
            "id_student": "int32",
            "id_site": "int32",
            "date": "int16",
            "sum_click": "int32",
        },
    },
}


def download_and_extract() -> dict[str, bytes]:
    print(f"Downloading OULAD from {KMI_URL}...")
    resp = requests.get(KMI_URL, timeout=120, allow_redirects=True)
    resp.raise_for_status()
    print(f"Downloaded {len(resp.content):,} bytes (MD5: {hashlib.md5(resp.content).hexdigest()})")

    z = zipfile.ZipFile(io.BytesIO(resp.content))
    return {name: z.read(name) for name in z.namelist() if name.endswith(".csv")}


def load_and_clean(csv_bytes: bytes, schema: dict) -> pd.DataFrame:
    df = pd.read_csv(
        io.BytesIO(csv_bytes),
        na_values=MISSING_SENTINELS,
        keep_default_na=True,
    )

    target_dtypes = schema["dtypes"]
    for col, dtype in target_dtypes.items():
        if col not in df.columns:
            continue
        try:
            df[col] = df[col].astype(dtype)
        except (ValueError, TypeError):
            if dtype in ("bool",):
                df[col] = df[col].map({0: False, 1: True, "0": False, "1": True})
            else:
                df[col] = pd.to_numeric(df[col], errors="coerce").astype(dtype)

    return df


def validate(tables: dict[str, pd.DataFrame]) -> bool:
    checks = []

    c = tables["courses"]
    checks.append(("courses_pk_unique", c.duplicated(subset=["code_module", "code_presentation"]).sum() == 0))
    checks.append(("courses_row_count", len(c) == 22))

    si = tables["student_info"]
    checks.append(("student_info_pk_unique", si.duplicated(subset=["id_student", "code_module", "code_presentation"]).sum() == 0))
    checks.append(("student_info_row_count", len(si) == 32593))
    checks.append(("final_result_no_nulls", si["final_result"].isnull().sum() == 0))

    sa = tables["student_assessment"]
    checks.append(("student_assessment_row_count", len(sa) == 173912))

    sv = tables["student_vle"]
    checks.append(("student_vle_row_count", len(sv) == 10655280))
    checks.append(("student_vle_no_null_clicks", sv["sum_click"].isnull().sum() == 0))

    print("\nValidation Results:")
    all_passed = True
    for name, passed in checks:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        print(f"  [{status}] {name}")

    return all_passed


def main():
    raw_files = download_and_extract()
    print(f"Extracted {len(raw_files)} CSV files\n")

    tables = {}
    for table_name, schema in TABLE_SCHEMAS.items():
        csv_name = schema["file"]
        if csv_name not in raw_files:
            print(f"WARNING: {csv_name} not found in archive")
            continue

        print(f"Processing {table_name} ({csv_name})...")
        df = load_and_clean(raw_files[csv_name], schema)
        tables[table_name] = df

        out_path = OUTPUT_DIR / f"{table_name}.parquet"
        df.to_parquet(out_path, index=False, engine="pyarrow")

        mem_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
        disk_mb = out_path.stat().st_size / 1024 / 1024
        null_pct = (df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) * 100)
        print(f"  {df.shape[0]:>10,} rows × {df.shape[1]} cols | "
              f"Memory: {mem_mb:.1f} MB | Parquet: {disk_mb:.1f} MB | "
              f"Nulls: {null_pct:.2f}%")

    valid = validate(tables)
    print(f"\nPipeline {'SUCCEEDED' if valid else 'FAILED'}")
    print(f"Clean Parquet files written to: {OUTPUT_DIR}")

    total_parquet = sum(f.stat().st_size for f in OUTPUT_DIR.glob("*.parquet")) / 1024 / 1024
    print(f"Total Parquet size: {total_parquet:.1f} MB")


if __name__ == "__main__":
    main()
