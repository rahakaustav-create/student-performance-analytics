import numpy as np
import pandas as pd

from config import (
    SUBJECTS,
    MAX_MARKS,
    PASS_MARKS,
    ATTENDANCE_THRESHOLD,
    GRADE_THRESHOLDS,
    IMPROVEMENT_THRESHOLD
)


# ==================================================
# INDIVIDUAL STUDENT PERFORMANCE
# ==================================================

def calculate_performance(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate academic performance for each student.
    """
    df = df.copy()
    # Select subject columns
    marks = df[SUBJECTS]
    # Calculate total possible marks
    maximum_total = len(SUBJECTS) * MAX_MARKS
    # Calculate total marks
    df["Total_Marks"] = marks.sum(axis=1)
    # Calculate average marks
    df["Average_Marks"] = marks.mean(axis=1).round(2)
    # Calculate percentage
    df["Percentage"] = (
        df["Total_Marks"] / maximum_total * 100
    ).round(2)
    # Count failed subjects
    df["Failed_Subjects"] = (
        marks < PASS_MARKS
    ).sum(axis=1)
    # Determine academic result
    df["Result"] = np.where(
        df["Failed_Subjects"] == 0,
        "PASS",
        "FAIL"
    )
    # Prepare grading conditions
    thresholds = sorted(
        GRADE_THRESHOLDS.items(),
        key=lambda item: item[1],
        reverse=True
    )
    conditions = [
        df["Percentage"] >= threshold
        for grade, threshold in thresholds
    ]
    grades = [
        grade for grade, threshold in thresholds
    ]
    # Assign grades
    df["Grade"] = np.select(
        conditions,
        grades,
        default="F"
    )
    # Override grade if any subject is failed
    df.loc[df["Result"] == "FAIL", "Grade"] = "F"
    # Identify strongest subject
    df["Strongest_Subject"] = marks.idxmax(axis=1)
    # Identify weakest subject
    df["Weakest_Subject"] = marks.idxmin(axis=1)
    # Highest and lowest subject marks
    df["Highest_Marks"] = marks.max(axis=1)
    df["Lowest_Marks"] = marks.min(axis=1)
    # Attendance eligibility
    df["Attendance_Status"] = np.where(
        df["Attendance"] >= ATTENDANCE_THRESHOLD,
        "Eligible",
        "Short Attendance"
    )
    return df


# ==================================================
# STUDENT RANKING SYSTEM
# ==================================================

def calculate_rankings(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Calculate semester-wise and section-wise ranks.
    """
    df = df.copy()
    # Semester-wise ranking
    df["Semester_Rank"] = (
        df.groupby("Semester")["Percentage"]
        .rank(method="min", ascending=False)
        .astype(int)
    )
    # Section-wise ranking
    df["Section_Rank"] = (
        df.groupby(
            ["Semester", "Section"]
        )["Percentage"]
        .rank(method="min", ascending=False)
        .astype(int)
    )
    return df


# ==================================================
# SEMESTER PERFORMANCE COMPARISON
# ==================================================

def calculate_improvement(
    df: pd.DataFrame
) -> pd.DataFrame:
    """
    Compare academic performance across semesters.
    """
    df = df.copy()
    # Arrange records in chronological order
    df = df.sort_values(
        by=["Student_ID", "Semester"]
    ).reset_index(drop=True)
    # Calculate percentage point change
    df["Performance_Change"] = (
        df.groupby("Student_ID")["Percentage"]
        .diff()
        .round(2)
    )
    # Define performance trend conditions
    conditions = [
        df["Performance_Change"].isna(),
        df["Performance_Change"]
        > IMPROVEMENT_THRESHOLD,
        df["Performance_Change"]
        < -IMPROVEMENT_THRESHOLD
    ]
    choices = [
        "No Previous Record",
        "Improved",
        "Declined"
    ]
    # Assign performance trend
    df["Performance_Trend"] = np.select(
        conditions,
        choices,
        default="Stable"
    )
    return df
