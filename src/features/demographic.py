"""
Static demographic feature extraction from student_info and student_registration.
Ordinal encoding for ordered categoricals, one-hot for nominals.
"""
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "ews_clean"

IMD_ORDER = ["0-10%", "10-20", "20-30%", "30-40%", "40-50%",
             "50-60%", "60-70%", "70-80%", "80-90%", "90-100%"]

EDUCATION_ORDER = ["No Formal quals", "Lower Than A Level",
                   "A Level or Equivalent", "HE Qualification",
                   "Post Graduate Qualification"]

AGE_ORDER = ["0-35", "35-55", "55<="]


def build_demographic_features() -> pd.DataFrame:
    si = pd.read_parquet(DATA_DIR / "student_info.parquet")
    sr = pd.read_parquet(DATA_DIR / "student_registration.parquet")
    courses = pd.read_parquet(DATA_DIR / "courses.parquet")

    grp = ["id_student", "code_module", "code_presentation"]

    df = si[grp + ["gender", "region", "highest_education", "imd_band",
                    "age_band", "num_of_prev_attempts", "studied_credits",
                    "disability"]].copy()

    # Ordinal encoding
    df["imd_band_ord"] = df["imd_band"].map({v: i for i, v in enumerate(IMD_ORDER)})
    df["education_ord"] = df["highest_education"].map({v: i for i, v in enumerate(EDUCATION_ORDER)})
    df["age_ord"] = df["age_band"].map({v: i for i, v in enumerate(AGE_ORDER)})

    # Binary encoding
    df["is_female"] = (df["gender"] == "F").astype(int)
    df["has_disability"] = (df["disability"] == "Y").astype(int)

    # One-hot for region (high cardinality nominal)
    region_dummies = pd.get_dummies(df["region"], prefix="region", dtype=int)
    df = pd.concat([df, region_dummies], axis=1)

    # Registration timing
    sr_sub = sr[grp + ["date_registration", "date_unregistration"]].copy()
    df = df.merge(sr_sub, on=grp, how="left")
    df["reg_days_before_start"] = -df["date_registration"].fillna(0)

    # Module length context
    df = df.merge(courses, on=["code_module", "code_presentation"], how="left")

    # Drop raw categoricals
    df = df.drop(columns=["gender", "region", "highest_education", "imd_band",
                           "age_band", "disability", "date_registration",
                           "date_unregistration"])

    num_cols = df.select_dtypes(include="number").columns
    df[num_cols] = df[num_cols].fillna(0)
    return df
