import numpy as np
import pandas as pd

from config import (
    SUBJECTS,
    PASS_MARKS,
    ATTENDANCE_THRESHOLD
)


# ==================================================
# ACADEMIC RISK CLASSIFICATION
# ==================================================

def classify_risk(df):
    df = df.copy()
    high_risk = (
        (df["Failed_Subjects"] >= 2)
        | (df["Attendance"] < 65)
    )
    moderate_risk = (
        (df["Failed_Subjects"] == 1)
        | (df["Percentage"] < 50)
        | (df["Attendance"] < ATTENDANCE_THRESHOLD)
    )
    df["Risk_Level"] = np.select(
        [high_risk, moderate_risk],
        ["High Risk", "Moderate Risk"],
        default="Low Risk"
    )
    df["Recommendation"] = np.select(
        [
            df["Risk_Level"] == "High Risk",
            df["Risk_Level"] == "Moderate Risk"
        ],
        [
            "Academic support and attendance review",
            "Monitor progress and revise weak subjects"
        ],
        default="Maintain current performance"
    )
    return df


# ==================================================
# AUTOMATED ACADEMIC INSIGHTS
# ==================================================

def generate_insights(df, statistics_df):
    insights = []
    for semester, group in df.groupby("Semester"):
        subject_stats = statistics_df[
            statistics_df["Semester"] == semester
        ]
        if subject_stats.empty:
            continue
        strongest = subject_stats.loc[
            subject_stats["Mean"].idxmax()
        ]
        weakest = subject_stats.loc[
            subject_stats["Mean"].idxmin()
        ]
        highest_failure = subject_stats.loc[
            subject_stats["Failure_Percentage"].idxmax()
        ]
        highest_variation = subject_stats.loc[
            subject_stats["Standard_Deviation"].idxmax()
        ]
        section_average = (
            group.groupby("Section")["Percentage"]
            .mean()
        )
        best_section = section_average.idxmax()
        high_risk = (
            group["Risk_Level"] == "High Risk"
        ).sum()
        moderate_risk = (
            group["Risk_Level"] == "Moderate Risk"
        ).sum()
        passed = (group["Result"] == "PASS").mean() * 100
        high_attendance_low_marks = (
            (group["Attendance"] >= 85)
            & (group["Percentage"] < 50)
        ).sum()
        insights.extend([
            f"SEMESTER {semester} ANALYSIS",
            "-" * 45,
            f"Students analysed: {len(group)}",
            f"Average percentage: "
            f"{group['Percentage'].mean():.2f}%",
            f"Overall pass rate: {passed:.2f}%",
            f"Highest subject average: "
            f"{strongest['Subject']} "
            f"({strongest['Mean']:.2f})",
            f"Lowest subject average: "
            f"{weakest['Subject']} "
            f"({weakest['Mean']:.2f})",
            f"Highest failure rate: "
            f"{highest_failure['Subject']} "
            f"({highest_failure['Failure_Percentage']:.2f}%)",
            f"Highest variation: "
            f"{highest_variation['Subject']}",
            f"Highest-scoring section: "
            f"{best_section} "
            f"({section_average.max():.2f}%)",
            f"High-risk students: {high_risk}",
            f"Moderate-risk students: {moderate_risk}",
            f"High attendance with low marks: "
            f"{high_attendance_low_marks}",
            ""
        ])
    # Semester comparison
    paired = df.pivot(
        index="Student_ID",
        columns="Semester",
        values="Percentage"
    )
    if 1 in paired.columns and 2 in paired.columns:
        paired = paired[[1, 2]].dropna()
        if not paired.empty:
            change = paired[2] - paired[1]
            insights.extend([
                "SEMESTER COMPARISON",
                "-" * 45,
                f"Matched students: {len(paired)}",
                f"Average change: "
                f"{change.mean():+.2f} percentage points",
                f"Improved students: "
                f"{(df['Performance_Trend'] == 'Improved').sum()}",
                f"Declined students: "
                f"{(df['Performance_Trend'] == 'Declined').sum()}",
                f"Stable students: "
                f"{(df['Performance_Trend'] == 'Stable').sum()}",
                ""
            ])
    insights.extend([
        "ANALYSIS NOTES",
        "-" * 45,
        "The sample dataset is synthetic.",
        "Risk classifications use predefined rules.",
        "Correlation does not establish causation.",
        "Flagged outliers require individual review."
    ])
    return insights


# ==================================================
# SUBJECT-WISE PERFORMANCE SUMMARY
# ==================================================

def subject_summary(df):
    records = []
    for semester, group in df.groupby("Semester"):
        for subject in SUBJECTS:
            marks = group[subject].dropna()
            if marks.empty:
                continue
            records.append({
                "Semester": semester,
                "Subject": subject,
                "Average": marks.mean(),
                "Passed": (marks >= PASS_MARKS).sum(),
                "Failed": (marks < PASS_MARKS).sum(),
                "Pass_Rate": (
                    marks >= PASS_MARKS
                ).mean() * 100
            })
    return pd.DataFrame(records).round(2)
