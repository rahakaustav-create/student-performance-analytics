from pathlib import Path

from src.statistics_engine import (
    descriptive_statistics,
    correlation_analysis,
    hypothesis_tests,
    detect_outliers
)

from src.insights import (
    classify_risk,
    generate_insights,
    subject_summary
)

from src.visualizations import generate_all_charts


BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_DIR = BASE_DIR / "outputs" / "reports"

PROCESSED_DIR = BASE_DIR / "outputs" / "processed_data"


def run_day2_analysis(results, synthetic=True):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    print("\n" + "=" * 70)
    print("ADVANCED STATISTICAL ANALYSIS")
    print("=" * 70)
    # 1. Descriptive statistics
    print("\n[1/7] Calculating descriptive statistics...")
    statistics_df = descriptive_statistics(results)
    statistics_df.to_csv(
        REPORT_DIR / "descriptive_statistics.csv",
        index=False
    )
    columns = [
        "Semester",
        "Subject",
        "Mean",
        "Median",
        "Standard_Deviation",
        "Skewness",
        "Excess_Kurtosis"
    ]
    print(
        statistics_df[columns].to_string(index=False)
    )
    # 2. Correlation
    print("\n[2/7] Calculating correlations...")
    correlations = correlation_analysis(results)
    correlations.to_csv(
        REPORT_DIR / "correlation_analysis.csv",
        index=False
    )
    print(correlations.to_string(index=False))
    # 3. Hypothesis testing
    print("\n[3/7] Performing hypothesis tests...")
    tests = hypothesis_tests(results)
    tests.to_csv(
        REPORT_DIR / "hypothesis_tests.csv",
        index=False
    )
    print(tests.to_string(index=False))
    # 4. Outlier detection
    print("\n[4/7] Detecting statistical outliers...")
    outliers = detect_outliers(results)
    outliers.to_csv(
        REPORT_DIR / "outliers.csv",
        index=False
    )
    print(f"Outlying observations: {len(outliers)}")
    print(
        "Unique students flagged:",
        outliers["Student_ID"].nunique()
    )
    # 5. Risk analysis
    print("\n[5/7] Calculating academic risk...")
    results = classify_risk(results)
    risk_students = results[
        results["Risk_Level"] != "Low Risk"
    ]
    risk_students.to_csv(
        REPORT_DIR / "at_risk_students.csv",
        index=False
    )
    print(
        results.groupby(
            ["Semester", "Risk_Level"]
        ).size().to_string()
    )
    # 6. Automated academic insights
    print("\n[6/7] Generating academic insights...")
    insights = generate_insights(
        results,
        statistics_df
    )
    if not synthetic:
        insights = [
            line for line in insights
            if line != "The sample dataset is synthetic."
        ]
    insights_text = "\n".join(insights)
    print("\n" + insights_text)
    insight_path = REPORT_DIR / "academic_insights.txt"
    insight_path.write_text(
        insights_text,
        encoding="utf-8"
    )
    summary = subject_summary(results)
    summary.to_csv(
        REPORT_DIR / "subject_summary.csv",
        index=False
    )
    # 7. Visualisations
    print("\n[7/7] Generating visualisations...")
    generate_all_charts(results)
    print("\n" + "=" * 70)
    print("ADVANCED ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 70)
    return results
