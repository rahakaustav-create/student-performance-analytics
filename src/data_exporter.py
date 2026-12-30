from pathlib import Path

import pandas as pd


# ==================================================
# PROJECT OUTPUT DIRECTORIES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "outputs"

PROCESSED_DIR = OUTPUT_DIR / "processed_data"

REPORT_DIR = OUTPUT_DIR / "reports"


# ==================================================
# CREATE OUTPUT DIRECTORIES
# ==================================================

def create_directories() -> None:
    """
    Create required output directories.
    """
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )
    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


# ==================================================
# EXPORT ANALYSED DATASET
# ==================================================

def export_results(
    results: pd.DataFrame
) -> Path:
    """
    Export complete student performance results.
    """
    create_directories()
    file_path = PROCESSED_DIR / "student_performance.csv"
    results.to_csv(
        file_path,
        index=False
    )
    return file_path


# ==================================================
# EXPORT REJECTED RECORDS
# ==================================================

def export_rejected_records(
    rejected_df: pd.DataFrame
) -> Path:
    """
    Export invalid records with rejection reasons.
    """
    create_directories()
    file_path = PROCESSED_DIR / "rejected_records.csv"
    rejected_df.to_csv(
        file_path,
        index=False
    )
    return file_path


# ==================================================
# EXPORT DATA QUALITY REPORT
# ==================================================

def export_quality_report(
    report: dict
) -> Path:
    """
    Export data quality metrics into a CSV file.
    """
    create_directories()
    file_path = REPORT_DIR / "data_quality_report.csv"
    report_df = pd.DataFrame(
        list(report.items()),
        columns=["Metric", "Value"]
    )
    report_df.to_csv(
        file_path,
        index=False
    )
    return file_path


# ==================================================
# EXPORT SEMESTER SUMMARY
# ==================================================

def export_semester_summary(
    results: pd.DataFrame
) -> Path:
    """
    Generate and export semester-wise statistics.
    """
    create_directories()
    summary = results.groupby("Semester").agg(
        Total_Students=("Student_ID", "nunique"),
        Average_Percentage=("Percentage", "mean"),
        Highest_Percentage=("Percentage", "max"),
        Lowest_Percentage=("Percentage", "min"),
        Average_Attendance=("Attendance", "mean"),
        Average_Study_Hours=("Study_Hours", "mean"),
        Passed_Students=(
            "Result",
            lambda x: (x == "PASS").sum()
        ),
        Failed_Students=(
            "Result",
            lambda x: (x == "FAIL").sum()
        )
    ).reset_index()
    # Calculate pass percentage
    summary["Pass_Percentage"] = (
        summary["Passed_Students"]
        / summary["Total_Students"]
        * 100
    )
    summary = summary.round(2)
    file_path = REPORT_DIR / "semester_summary.csv"
    summary.to_csv(
        file_path,
        index=False
    )
    return file_path
