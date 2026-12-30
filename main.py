from pathlib import Path

import argparse
import webbrowser

from src.data_loader import load_data

from src.data_cleaner import clean_data

from src.performance import (
    calculate_performance,
    calculate_rankings,
    calculate_improvement
)

from src.data_exporter import (
    export_results,
    export_rejected_records,
    export_quality_report,
    export_semester_summary
)

from src.day2_analysis import run_day2_analysis

from src.report_generator import generate_html_report

from src.student_search import search_student

from src.file_selector import select_csv_file

from src.logger import setup_logger


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DATASET = BASE_DIR / "data" / "students.csv"

OUTPUT_DIR = BASE_DIR / "outputs"

REPORT_DIR = OUTPUT_DIR / "reports"

CHART_DIR = OUTPUT_DIR / "charts"

logger = setup_logger()


# ==================================================
# APPLICATION HEADER
# ==================================================

def display_header():
    print("\n" + "=" * 70)
    print("       STUDENT PERFORMANCE ANALYTICS & INSIGHTS SYSTEM")
    print("                       VERSION 1.0")
    print("=" * 70)


# ==================================================
# MAIN ANALYSIS PIPELINE
# ==================================================

def run_analysis(file_path):
    file_path = Path(file_path)
    synthetic = (
        file_path.resolve() == DEFAULT_DATASET.resolve()
    )
    logger.info("Analysis started")
    print("\n[1/6] Loading dataset...")
    df = load_data(file_path)
    print(f"Records loaded: {len(df)}")
    print("\n[2/6] Cleaning dataset...")
    clean_df, rejected_df, quality = clean_data(df)
    # Export validation results
    export_rejected_records(rejected_df)
    export_quality_report(quality)
    print("\nDATA QUALITY REPORT")
    print("-" * 55)
    for key, value in quality.items():
        print(f"{key:<30} {value}")
    if clean_df.empty:
        raise ValueError(
            "No valid student records available."
        )
    print("\n[3/6] Calculating academic performance...")
    results = calculate_performance(clean_df)
    results = calculate_rankings(results)
    results = calculate_improvement(results)
    print("\n[4/6] Running scientific analysis...")
    results = run_day2_analysis(
        results,
        synthetic=synthetic
    )
    print("\n[5/6] Exporting results...")
    export_results(results)
    export_semester_summary(results)
    print("\n[6/6] Generating HTML report...")
    report_path = generate_html_report(
        results,
        quality,
        source_name=file_path.name,
        synthetic=synthetic
    )
    logger.info(
        "Analysis completed. Valid records: %s",
        len(results)
    )
    print("\n" + "=" * 65)
    print("ANALYSIS COMPLETED SUCCESSFULLY")
    print("=" * 65)
    print(f"Total Records: {len(results)}")
    print(
        f"Unique Students: "
        f"{results['Student_ID'].nunique()}"
    )
    print(f"Total Columns: {results.shape[1]}")
    print(f"\nReport saved at:\n{report_path}")
    return results, report_path, quality


# ==================================================
# ACADEMIC SUMMARY
# ==================================================

def display_summary(results):
    for semester, group in results.groupby("Semester"):
        print("\n" + "=" * 60)
        print(f"SEMESTER {semester} SUMMARY")
        print("=" * 60)
        passed = (group["Result"] == "PASS").sum()
        failed = (group["Result"] == "FAIL").sum()
        print(f"Students: {len(group)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(
            f"Pass Rate: {passed / len(group) * 100:.2f}%"
        )
        print(
            f"Average: {group['Percentage'].mean():.2f}%"
        )
        print(
            f"Highest: {group['Percentage'].max():.2f}%"
        )
        print(
            f"Lowest: {group['Percentage'].min():.2f}%"
        )
        print("\nGRADE DISTRIBUTION")
        print(
            group["Grade"].value_counts().to_string()
        )
        print("\nACADEMIC RISK DISTRIBUTION")
        print(
            group["Risk_Level"].value_counts().to_string()
        )
    print("\nPERFORMANCE TRENDS")
    comparison = results[
        results["Performance_Change"].notna()
    ]
    if not comparison.empty:
        print(
            comparison["Performance_Trend"]
            .value_counts()
            .to_string()
        )
    else:
        print("No previous semester available.")


# ==================================================
# TOP PERFORMERS
# ==================================================

def display_top_students(results):
    for semester, group in results.groupby("Semester"):
        print("\n" + "=" * 60)
        print(f"SEMESTER {semester} — TOP 10 STUDENTS")
        print("=" * 60)
        columns = [
            "Student_ID",
            "Section",
            "Percentage",
            "Grade",
            "Result",
            "Semester_Rank"
        ]
        print(
            group.nlargest(
                10, "Percentage"
            )[columns].to_string(index=False)
        )
    print("\nMOST IMPROVED STUDENTS")
    improved = results[
        results["Performance_Trend"] == "Improved"
    ]
    if not improved.empty:
        print(
            improved.nlargest(
                10, "Performance_Change"
            )[
                [
                    "Student_ID",
                    "Semester",
                    "Percentage",
                    "Performance_Change"
                ]
            ].to_string(index=False)
        )
    else:
        print("No improved students available.")


# ==================================================
# RISK ANALYSIS
# ==================================================

def display_risk(results):
    semester = results["Semester"].max()
    current = results[
        results["Semester"] == semester
    ]
    risk = current[
        current["Risk_Level"] != "Low Risk"
    ]
    print(f"\nSEMESTER {semester} — ACADEMIC RISK")
    print("-" * 65)
    print(
        current["Risk_Level"].value_counts().to_string()
    )
    if risk.empty:
        print("\nNo students flagged for support.")
        return
    columns = [
        "Student_ID",
        "Section",
        "Percentage",
        "Attendance",
        "Failed_Subjects",
        "Risk_Level"
    ]
    print("\nFirst 20 flagged students")
    print(
        risk.sort_values(
            "Percentage"
        )[columns].head(20).to_string(index=False)
    )
    print("\nComplete list available in:")
    print(REPORT_DIR / "at_risk_students.csv")


# ==================================================
# OPEN GENERATED FILES
# ==================================================

def open_file(path):
    path = Path(path)
    if not path.exists():
        print("\nFile unavailable. Run analysis first.")
        return
    opened = webbrowser.open(
        path.resolve().as_uri()
    )
    if not opened:
        print(f"\nOpen this file manually:\n{path}")


# ==================================================
# INTERACTIVE MENU
# ==================================================

def display_menu():
    display_header()
    print("""
    1.  Run Complete Analysis
    2.  Select Another CSV Dataset
    3.  View Academic Summary
    4.  Search Individual Student
    5.  View Top Performers
    6.  View Academic Risk Analysis
    7.  View Automated Insights
    8.  Open Analytics Dashboard
    9.  Open HTML Report
    10. View Data Quality Report
    0.  Exit Application
    """)
    print("=" * 70)


# ==================================================
# APPLICATION CONTROLLER
# ==================================================

def interactive_menu(dataset):
    results = None
    report_path = None
    quality = None
    while True:
        display_menu()
        print(f"\nCurrent dataset: {dataset.name}")
        choice = input(
            "\nEnter your choice: "
        ).strip()
        try:
            if choice == "0":
                print("\nApplication closed successfully.")
                logger.info("Application closed")
                break
            elif choice == "1":
                results = None
                results, report_path, quality = (
                    run_analysis(dataset)
                )
            elif choice == "2":
                selected = select_csv_file()
                if selected:

                    dataset = selected

                    results = None

                    report_path = None

                    quality = None

                    print(f"\nSelected dataset: {dataset}")

                    print("Choose option 1 to run analysis.")
                else:

                    print("\nNo dataset selected.")
            elif choice not in {
                "3", "4", "5", "6",
                "7", "8", "9", "10"
            }:
                print("\nInvalid choice. Please try again.")
            elif results is None:
                print("\nPlease run option 1 first.")
            elif choice == "3":
                display_summary(results)
            elif choice == "4":
                search_student(results)
            elif choice == "5":
                display_top_students(results)
            elif choice == "6":
                display_risk(results)
            elif choice == "7":
                path = REPORT_DIR / "academic_insights.txt"
                print(
                    path.read_text(encoding="utf-8")
                )
            elif choice == "8":
                open_file(
                    CHART_DIR / "13_analytics_dashboard.png"
                )
            elif choice == "9":
                open_file(report_path)
            elif choice == "10":
                print("\nDATA QUALITY REPORT")
                print("-" * 55)
                for key, value in quality.items():

                    print(f"{key:<30} {value}")
        except Exception as error:
            logger.exception("Application operation failed")
            print(f"\nError: {error}")
            print("Check outputs/logs/application.log")
        input("\nPress Enter to return to the menu...")


# ==================================================
# COMMAND LINE ARGUMENTS
# ==================================================

def main():
    parser = argparse.ArgumentParser(
        description="Student Performance Analytics System"
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_DATASET,
        help="Path to a student CSV file"
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Run complete analysis and generate report"
    )
    args = parser.parse_args()
    logger.info("Application started")
    if args.report:
        try:
            run_analysis(args.input)
        except Exception as error:
            logger.exception("Analysis failed")
            raise SystemExit(f"Analysis failed: {error}")
    else:
        interactive_menu(args.input)


# ==================================================
# APPLICATION ENTRY POINT
# ==================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
