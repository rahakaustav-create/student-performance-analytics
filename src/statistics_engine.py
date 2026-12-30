import numpy as np
import pandas as pd

from scipy import stats

from config import SUBJECTS, PASS_MARKS


# ==================================================
# DESCRIPTIVE STATISTICS
# ==================================================

def descriptive_statistics(df):
    records = []
    for semester, group in df.groupby("Semester"):
        for subject in SUBJECTS:
            marks = group[subject].dropna().to_numpy(
                dtype=float
            )
            if marks.size == 0:
                continue
            mode = stats.mode(marks, keepdims=False)
            q1, q3 = np.percentile(marks, [25, 75])
            passed = np.sum(marks >= PASS_MARKS)
            failed = np.sum(marks < PASS_MARKS)
            variable = np.ptp(marks) > 0
            skewness = (
                stats.skew(marks, bias=False)
                if len(marks) >= 3 and variable
                else np.nan
            )
            kurtosis = (
                stats.kurtosis(
                    marks,
                    fisher=True,
                    bias=False
                )
                if len(marks) >= 4 and variable
                else np.nan
            )
            records.append({
                "Semester": semester,
                "Subject": subject,
                "Total_Students": marks.size,
                "Mean": np.mean(marks),
                "Median": np.median(marks),
                "Mode": mode.mode,
                "Mode_Frequency": mode.count,
                "Standard_Deviation": np.std(marks),
                "Variance": np.var(marks),
                "Minimum": np.min(marks),
                "Maximum": np.max(marks),
                "Range": np.ptp(marks),
                "Q1": q1,
                "Q3": q3,
                "IQR": stats.iqr(marks),
                "Skewness": skewness,
                "Excess_Kurtosis": kurtosis,
                "Passed_Students": int(passed),
                "Failed_Students": int(failed),
                "Pass_Percentage": passed / marks.size * 100,
                "Failure_Percentage": failed / marks.size * 100
            })
    return pd.DataFrame(records).round(3)


# ==================================================
# CORRELATION ANALYSIS
# ==================================================

def correlation_analysis(df):
    records = []
    pairs = [
        ("Attendance", "Percentage"),
        ("Study_Hours", "Percentage"),
        ("Attendance", "Study_Hours"),
        ("Mathematics", "Python"),
        ("Physics", "Electronics"),
        ("Mathematics", "Mechanics")
    ]
    for semester, group in df.groupby("Semester"):
        for first, second in pairs:
            valid = group[[first, second]].dropna()
            x = valid[first]
            y = valid[second]
            if (
                len(valid) < 3
                or x.nunique() < 2
                or y.nunique() < 2
            ):
                continue
            pearson = stats.pearsonr(x, y)
            spearman = stats.spearmanr(x, y)
            records.append({
                "Semester": semester,
                "Variable_1": first,
                "Variable_2": second,
                "Observations": len(valid),
                "Pearson_r": pearson.statistic,
                "Pearson_p": pearson.pvalue,
                "Spearman_r": spearman.statistic,
                "Spearman_p": spearman.pvalue
            })
    return pd.DataFrame(records, columns=[
        "Semester", "Variable_1", "Variable_2", "Observations",
        "Pearson_r", "Pearson_p", "Spearman_r", "Spearman_p"
    ])


# ==================================================
# HYPOTHESIS TESTING
# ==================================================

def hypothesis_tests(df):
    records = []
    alpha = 0.05
    def add_result(name, semester, result, difference=np.nan):
        p = float(result.pvalue)
        if not np.isfinite(p):
            conclusion = "Insufficient variation"
        elif p < alpha:
            conclusion = "Reject H0"
        else:
            conclusion = "Fail to reject H0"
        records.append({
            "Test": name,
            "Semester": semester,
            "Statistic": float(result.statistic),
            "P_Value": p,
            "Alpha": alpha,
            "Mean_Difference": difference,
            "Conclusion": conclusion
        })
    # Independent samples and ANOVA
    for semester, group in df.groupby("Semester"):
        section_a = group.loc[
            group["Section"] == "A",
            "Percentage"
        ].dropna()
        section_b = group.loc[
            group["Section"] == "B",
            "Percentage"
        ].dropna()
        if len(section_a) >= 2 and len(section_b) >= 2:
            if section_a.var() > 0 or section_b.var() > 0:
                result = stats.ttest_ind(
                    section_a,
                    section_b,
                    equal_var=False
                )
                add_result(
                    "Welch t-test A vs B",
                    semester,
                    result,
                    section_a.mean() - section_b.mean()
                )
        groups = [
            values["Percentage"].dropna().to_numpy()
            for _, values in group.groupby("Section")
        ]
        if (
            len(groups) >= 2
            and all(len(x) >= 2 for x in groups)
            and any(np.ptp(x) > 0 for x in groups)
        ):
            result = stats.f_oneway(*groups)
            add_result(
                "One-way ANOVA across sections",
                semester,
                result
            )
    # Paired semester comparison
    paired = df.pivot(
        index="Student_ID",
        columns="Semester",
        values="Percentage"
    )
    if 1 in paired.columns and 2 in paired.columns:
        paired = paired[[1, 2]].dropna()
        difference = paired[2] - paired[1]
        if len(paired) >= 2 and difference.std() > 0:
            result = stats.ttest_rel(
                paired[2],
                paired[1]
            )
            add_result(
                "Paired t-test Semester 2 vs 1",
                "1 & 2",
                result,
                difference.mean()
            )
    return pd.DataFrame(
        records,
        columns=[
            "Test", "Semester", "Statistic",
            "P_Value", "Alpha", "Mean_Difference",
            "Conclusion"
        ]
    )


# ==================================================
# OUTLIER DETECTION USING IQR
# ==================================================

def detect_outliers(df):
    records = []
    columns = SUBJECTS + [
        "Attendance",
        "Study_Hours",
        "Percentage"
    ]
    for semester, group in df.groupby("Semester"):
        for column in columns:
            values = group[column].dropna()
            if len(values) < 4:
                continue
            q1 = values.quantile(0.25)
            q3 = values.quantile(0.75)
            iqr = q3 - q1
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr
            mask = (
                (group[column] < lower_bound)
                | (group[column] > upper_bound)
            )
            outliers = group.loc[mask]
            for _, row in outliers.iterrows():
                records.append({

                    "Student_ID": row["Student_ID"],
                    "Semester": semester,
                    "Variable": column,
                    "Value": row[column],
                    "Lower_Bound": lower_bound,
                    "Upper_Bound": upper_bound
                })
    return pd.DataFrame(
        records,
        columns=[
            "Student_ID", "Semester", "Variable",
            "Value", "Lower_Bound", "Upper_Bound"
        ]
    ).round(3)
