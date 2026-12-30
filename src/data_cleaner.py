import pandas as pd

from config import (
    SUBJECTS,
    VALID_SECTIONS,
    VALID_SEMESTERS,
    MIN_MARKS,
    MAX_MARKS,
    MIN_ATTENDANCE,
    MAX_ATTENDANCE,
    MIN_STUDY_HOURS,
    MAX_STUDY_HOURS
)


def clean_data(
    df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Clean and validate student academic records.
    Returns:
        Cleaned dataset.
        Rejected records with reasons.
        Data quality summary.
    """
    # Preserve original dataset
    df = df.copy().reset_index(drop=True)
    total_records = len(df)
    # Required columns
    required_columns = [
        "Student_ID",
        "Section",
        "Semester",
        "Attendance",
        "Study_Hours",
        *SUBJECTS
    ]
    # Standardise column names
    df.columns = df.columns.str.strip()
    if df.columns.duplicated().any():
        raise ValueError("Duplicate column names detected.")
    # Check missing columns
    missing_columns = set(required_columns) - set(df.columns)
    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )
    # Preserve original values
    original = df.copy()
    # Standardise text columns
    for column in ["Student_ID", "Section"]:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .str.upper()
        )
    # Remove exact duplicate records
    duplicate_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()
    # Convert numerical columns
    numeric_columns = [
        "Semester",
        "Attendance",
        "Study_Hours",
        *SUBJECTS
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )
    # Store rejection reasons
    reasons = pd.Series("", index=df.index, dtype="string")
    # Identify missing values
    missing = df[required_columns].isna().any(axis=1)
    reasons.loc[missing] += "Missing or non-numeric value; "
    # Validate student IDs
    invalid_id = ~df["Student_ID"].str.fullmatch(
        r"ST[0-9]{3,}",
        na=False
    )
    reasons.loc[invalid_id] += "Invalid student ID; "
    # Validate sections
    invalid_section = ~df["Section"].isin(VALID_SECTIONS)
    reasons.loc[invalid_section] += "Invalid section; "
    # Validate semester
    invalid_semester = ~df["Semester"].isin(VALID_SEMESTERS)
    reasons.loc[invalid_semester] += "Invalid semester; "
    # Validate attendance
    invalid_attendance = (
        df["Attendance"].notna()
        & ~df["Attendance"].between(
            MIN_ATTENDANCE,
            MAX_ATTENDANCE
        )
    )
    reasons.loc[invalid_attendance] += "Invalid attendance; "
    # Validate study hours
    invalid_hours = (
        df["Study_Hours"].notna()
        & ~df["Study_Hours"].between(
            MIN_STUDY_HOURS,
            MAX_STUDY_HOURS
        )
    )
    reasons.loc[invalid_hours] += "Invalid study hours; "
    # Validate subject marks
    for subject in SUBJECTS:
        invalid_marks = (
            df[subject].notna()
            & ~df[subject].between(MIN_MARKS, MAX_MARKS)
        )
        reasons.loc[invalid_marks] += (
            f"Invalid {subject} marks; "
        )
    # Detect conflicting student records
    conflicts = (
        df.duplicated(
            subset=["Student_ID", "Semester"],
            keep=False
        )
        & ~invalid_id
        & ~invalid_semester
    )
    reasons.loc[conflicts] += "Conflicting records; "
    # Separate valid and invalid records
    invalid_rows = reasons != ""
    rejected_df = original.loc[
        reasons.index[invalid_rows]
    ].copy()
    rejected_df["Rejection_Reason"] = (
        reasons.loc[invalid_rows].str.rstrip("; ")
    )
    clean_df = df.loc[~invalid_rows].copy()
    # Reset indexes
    clean_df = clean_df.reset_index(drop=True)
    rejected_df = rejected_df.reset_index(drop=True)
    # Calculate data quality score
    quality_score = (
        len(clean_df) / total_records * 100
        if total_records > 0 else 0
    )
    # Generate data quality report
    report = {
        "Total Records": total_records,
        "Duplicates Removed": duplicate_count,
        "Rejected Records": len(rejected_df),
        "Valid Records": len(clean_df),
        "Data Quality Score (%)": round(quality_score, 2)
    }
    return clean_df, rejected_df, report
