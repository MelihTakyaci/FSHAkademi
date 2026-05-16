"""
Temporal feature engineering from VLE clickstream data (student_vle).
Sliding-window and cumulative aggregations at a configurable observation cutoff.
"""
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "ews_clean"


def build_temporal_features(cutoff_day: int = 30) -> pd.DataFrame:
    sv = pd.read_parquet(DATA_DIR / "student_vle.parquet")
    vle = pd.read_parquet(DATA_DIR / "vle.parquet", columns=["id_site", "activity_type"])

    sv = sv[sv["date"] <= cutoff_day]
    sv = sv.merge(vle, on="id_site", how="left")

    grp = ["id_student", "code_module", "code_presentation"]

    # --- Engagement volume ---
    volume = sv.groupby(grp, observed=True).agg(
        total_clicks=("sum_click", "sum"),
        total_sessions=("date", "nunique"),
        total_resources=("id_site", "nunique"),
        mean_clicks_per_day=("sum_click", "mean"),
        max_clicks_day=("sum_click", "max"),
        std_clicks=("sum_click", "std"),
    ).reset_index()
    volume["std_clicks"] = volume["std_clicks"].fillna(0)

    # --- Activity type diversity ---
    type_clicks = (
        sv.groupby(grp + ["activity_type"], observed=True)["sum_click"]
        .sum()
        .reset_index()
    )
    type_pivot = type_clicks.pivot_table(
        index=grp, columns="activity_type", values="sum_click", fill_value=0,
        observed=True,
    )
    type_pivot.columns = [f"clicks_{c}" for c in type_pivot.columns]
    type_pivot = type_pivot.reset_index()

    row_sums = type_pivot.filter(like="clicks_").sum(axis=1)
    proportions = type_pivot.filter(like="clicks_").div(row_sums.replace(0, 1), axis=0)
    log_p = np.log2(proportions.replace(0, 1))
    type_pivot["activity_entropy"] = -(proportions * log_p).sum(axis=1)
    type_pivot["n_activity_types"] = (proportions > 0).sum(axis=1)

    # --- Weekly engagement trajectory (weeks 1-4) ---
    sv["week"] = (sv["date"].clip(lower=0) // 7) + 1
    sv.loc[sv["date"] < 0, "week"] = 0

    weekly = (
        sv.groupby(grp + ["week"], observed=True)["sum_click"]
        .sum()
        .reset_index()
        .pivot_table(index=grp, columns="week", values="sum_click", fill_value=0,
                     observed=True)
    )
    max_week = min(4, cutoff_day // 7)
    for w in range(max_week + 1):
        if w not in weekly.columns:
            weekly[w] = 0
    weekly = weekly.rename(columns={w: f"clicks_week_{w}" for w in weekly.columns})
    weekly = weekly.reset_index()

    week_cols = [c for c in weekly.columns if c.startswith("clicks_week_")]
    if len(week_cols) >= 2:
        weekly["clicks_trend_slope"] = weekly[week_cols].apply(
            lambda r: np.polyfit(range(len(r)), r.values, 1)[0]
            if r.sum() > 0 else 0.0, axis=1
        )
    else:
        weekly["clicks_trend_slope"] = 0.0

    # --- Pre-course engagement (date < 0) ---
    pre = sv[sv["date"] < 0].groupby(grp, observed=True).agg(
        pre_course_clicks=("sum_click", "sum"),
        pre_course_days=("date", "nunique"),
    ).reset_index()

    # --- Merge all temporal features ---
    result = volume.merge(type_pivot, on=grp, how="outer")
    result = result.merge(weekly, on=grp, how="outer")
    result = result.merge(pre, on=grp, how="outer")
    num_cols = result.select_dtypes(include="number").columns
    result[num_cols] = result[num_cols].fillna(0)

    return result
