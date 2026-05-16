"""
Assessment trajectory feature engineering from student_assessment.
Score trends, submission latency, and weighted performance indices.
"""
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "ews_clean"


def build_assessment_features(cutoff_day: int = 30) -> pd.DataFrame:
    sa = pd.read_parquet(DATA_DIR / "student_assessment.parquet")
    assess = pd.read_parquet(DATA_DIR / "assessments.parquet")

    sa = sa.merge(
        assess[["id_assessment", "code_module", "code_presentation", "date", "weight", "assessment_type"]],
        on="id_assessment", how="left",
    )

    sa = sa[sa["date_submitted"] <= cutoff_day]
    grp = ["id_student", "code_module", "code_presentation"]

    if len(sa) == 0:
        return pd.DataFrame(columns=grp)

    sa["submission_delta"] = sa["date_submitted"] - sa["date"].astype("float32")
    sa["is_late"] = (sa["submission_delta"] > 0).astype(int)
    sa["weighted_score"] = sa["score"] * sa["weight"] / 100.0

    agg = sa.groupby(grp, observed=True).agg(
        n_submissions=("id_assessment", "count"),
        mean_score=("score", "mean"),
        std_score=("score", "std"),
        min_score=("score", "min"),
        max_score=("score", "max"),
        mean_weighted_score=("weighted_score", "mean"),
        mean_submission_delta=("submission_delta", "mean"),
        n_late_submissions=("is_late", "sum"),
        n_banked=("is_banked", "sum"),
    ).reset_index()
    agg["std_score"] = agg["std_score"].fillna(0)
    agg["late_ratio"] = agg["n_late_submissions"] / agg["n_submissions"].clip(lower=1)

    # TMA vs CMA breakdown
    for atype in ["TMA", "CMA"]:
        sub = sa[sa["assessment_type"] == atype]
        type_agg = sub.groupby(grp, observed=True).agg(
            **{f"{atype}_count": ("score", "count"),
               f"{atype}_mean_score": ("score", "mean")}
        ).reset_index()
        agg = agg.merge(type_agg, on=grp, how="left")

    num_cols = agg.select_dtypes(include="number").columns
    agg[num_cols] = agg[num_cols].fillna(0)
    return agg
