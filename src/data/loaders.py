"""
Standardized Parquet loaders for the OULAD EWS dataset.
All downstream consumers should read data exclusively through these functions
to enforce the schema contract defined in ADR-002.
"""
import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "ews_clean"

_TABLE_NAMES = [
    "courses",
    "assessments",
    "vle",
    "student_info",
    "student_registration",
    "student_assessment",
    "student_vle",
]


def load_table(name: str, columns: list[str] | None = None) -> pd.DataFrame:
    if name not in _TABLE_NAMES:
        raise ValueError(f"Unknown table '{name}'. Valid: {_TABLE_NAMES}")
    path = DATA_DIR / f"{name}.parquet"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run the ingestion pipeline first: "
            "python -m src.data.ingestion_pipeline"
        )
    return pd.read_parquet(path, columns=columns)


def load_courses() -> pd.DataFrame:
    return load_table("courses")


def load_assessments() -> pd.DataFrame:
    return load_table("assessments")


def load_vle() -> pd.DataFrame:
    return load_table("vle")


def load_student_info() -> pd.DataFrame:
    return load_table("student_info")


def load_student_registration() -> pd.DataFrame:
    return load_table("student_registration")


def load_student_assessment() -> pd.DataFrame:
    return load_table("student_assessment")


def load_student_vle(columns: list[str] | None = None) -> pd.DataFrame:
    return load_table("student_vle", columns=columns)


def load_target() -> pd.DataFrame:
    si = load_student_info()
    si["at_risk"] = si["final_result"].isin(["Withdrawn", "Fail"]).astype(int)
    return si[["id_student", "code_module", "code_presentation", "at_risk"]]
