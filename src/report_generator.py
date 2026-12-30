from pathlib import Path
from datetime import datetime
from html import escape
import base64

import pandas as pd

from config import SUBJECTS


# ==================================================
# PROJECT DIRECTORIES
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "outputs"

REPORT_DIR = OUTPUT_DIR / "reports"

CHART_DIR = OUTPUT_DIR / "charts"


# ==================================================
# EMBED IMAGES INTO HTML
# ==================================================

def embed_image(filename):

    path = CHART_DIR / filename

    if not path.is_file():
        return ""

    encoded = base64.b64encode(
        path.read_bytes()
    ).decode("utf-8")

    return (
        f'<img src="data:image/png;base64,{encoded}" '
        f'alt="{escape(filename)}" loading="eager">'
    )


# ==================================================
# CONVERT DATAFRAME TO HTML
# ==================================================

def dataframe_table(df):

    if df.empty:
        return "<p>No records available.</p>"

    return df.to_html(
        index=False,
        border=0,
        classes="report-table",
        escape=True,
        na_rep="N/A",
        float_format=lambda value: f"{value:.4g}"
    )


# ==================================================
# MAIN HTML REPORT GENERATOR
# ==================================================

def generate_html_report(results, quality_report,
                         source_name="students.csv",
                         synthetic=True):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if results.empty:
        raise ValueError("No records available for reporting.")

    semester = results["Semester"].max()

    current = results[
        results["Semester"] == semester
    ].copy()

    total_students = current["Student_ID"].nunique()

    average = current["Percentage"].mean()

    pass_rate = (
        current["Result"] == "PASS"
    ).mean() * 100

    high_risk = (
        current["Risk_Level"] == "High Risk"
    ).sum()

    generated = datetime.now().strftime(
        "%d %B %Y · %I:%M %p"
    )

    # Top performers
    top_students = current.nlargest(
        10, "Percentage"
    )[
        [
            "Student_ID",
            "Section",
            "Percentage",
            "Grade",
            "Result",
            "Semester_Rank"
        ]
    ]

    # Academic risk summary
    risk_summary = (
        current["Risk_Level"]
        .value_counts()
        .reindex(
            ["Low Risk", "Moderate Risk", "High Risk"],
            fill_value=0
        )
        .rename_axis("Risk Level")
        .reset_index(name="Students")
    )

    risk_summary["Percentage"] = (
        risk_summary["Students"]
        / len(current) * 100
    )

    # Subject summary
    subject_summary = pd.DataFrame({

        "Subject": SUBJECTS,

        "Average": current[SUBJECTS].mean().values,

        "Median": current[SUBJECTS].median().values,

        "Highest": current[SUBJECTS].max().values,

        "Lowest": current[SUBJECTS].min().values,

        "Standard Deviation": (
            current[SUBJECTS].std(ddof=0).values
        )
    })

    # Semester comparison
    semester_summary = results.groupby(
        "Semester"
    ).agg(

        Students=("Student_ID", "nunique"),

        Average=("Percentage", "mean"),

        Highest=("Percentage", "max"),

        Attendance=("Attendance", "mean"),

        Pass_Rate=(
            "Result",
            lambda x: (x == "PASS").mean() * 100
        )

    ).reset_index()

    # Data quality
    quality_df = pd.DataFrame(
        list(quality_report.items()),
        columns=["Metric", "Value"]
    )

    # Academic insights
    insight_path = REPORT_DIR / "academic_insights.txt"

    if insight_path.exists():

        insights = insight_path.read_text(
            encoding="utf-8"
        )

        insights = insights.split("ANALYSIS NOTES")[0]

    else:

        insights = "No automated insights available."

    # Statistical test tables
    statistical_tables = ""

    for filename, title in [

        ("correlation_analysis.csv", "Correlation Analysis"),

        ("hypothesis_tests.csv", "Hypothesis Tests")

    ]:

        path = REPORT_DIR / filename

        if path.is_file():

            try:

                table = pd.read_csv(path)

                for column in [
                    "P_Value", "Pearson_p", "Spearman_p"
                ]:

                    if column in table.columns:

                        table[column] = table[column].map(
                            lambda x: (
                                f"{x:.3g}"
                                if pd.notna(x) else "N/A"
                            )
                        )

                statistical_tables += f"""
                <section>
                    <h2>{title}</h2>
                    <div class="table-wrap">
                        {dataframe_table(table)}
                    </div>
                </section>
                """

            except pd.errors.EmptyDataError:

                continue

    # Chart gallery
    chart_files = [

        ("01_subject_averages.png", "Subject Performance"),

        ("02_percentage_distribution.png", "Score Distribution"),

        ("03_pass_fail.png", "Pass and Fail Distribution"),

        ("04_subject_boxplot.png", "Subject Variation"),

        ("05_attendance_scatter.png", "Attendance Analysis"),

        ("06_study_hours_scatter.png", "Study Hours Analysis"),

        ("07_correlation_heatmap.png", "Correlation Matrix"),

        ("08_section_comparison.png", "Section Comparison"),

        ("09_semester_trends.png", "Semester Trends"),

        ("10_top_performers.png", "Top Performers"),

        ("11_grade_distribution.png", "Grade Distribution"),

        ("12_risk_distribution.png", "Academic Risk")
    ]

    gallery = ""

    for filename, title in chart_files:

        image = embed_image(filename)

        if image:

            gallery += f"""
            <div class="chart">
                <h3>{title}</h3>
                {image}
            </div>
            """

    dashboard = embed_image(
        "13_analytics_dashboard.png"
    )

    source_description = (
        "Synthetic academic dataset"
        if synthetic
        else "User-selected academic dataset"
    )

    # ==================================================
    # PROFESSIONAL HTML DESIGN
    # ==================================================

    html = f"""
    <!DOCTYPE html>

    <html lang="en">

    <head>

        <meta charset="UTF-8">

        <meta name="viewport"
              content="width=device-width, initial-scale=1.0">

        <title>Student Performance Analytics</title>

        <style>

            * {{
                box-sizing: border-box;
            }}

            body {{
                margin: 0;
                background: #f1f5f9;
                font-family: -apple-system, BlinkMacSystemFont,
                             "Segoe UI", Arial, sans-serif;
                color: #24344a;
                line-height: 1.6;
            }}

            .container {{
                width: 92%;
                max-width: 1350px;
                margin: auto;
                padding: 35px 0;
            }}

            header {{
                background: #102846;
                color: white;
                padding: 48px;
                border-radius: 20px;
                margin-bottom: 25px;
                border-bottom: 6px solid #18a49c;
            }}

            header h1 {{
                margin: 12px 0;
                font-size: clamp(28px, 4vw, 43px);
                line-height: 1.2;
                letter-spacing: -1.2px;
            }}

            header p {{
                color: #c9d8e9;
                margin: 7px 0;
            }}

            .eyebrow {{
                color: #62ded1;
                font-size: 12px;
                letter-spacing: 3px;
                font-weight: 700;
            }}

            .kpis {{
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 18px;
                margin-bottom: 25px;
            }}

            .card {{
                background: white;
                border-radius: 15px;
                padding: 25px;
                box-shadow: 0 4px 16px #152b4508;
                border-top: 4px solid #3267c8;
            }}

            .card:nth-child(2) {{
                border-color: #128c91;
            }}

            .card:nth-child(3) {{
                border-color: #20a477;
            }}

            .card:nth-child(4) {{
                border-color: #e35b63;
            }}

            .card span {{
                color: #64748b;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 1px;
            }}

            .card strong {{
                display: block;
                color: #142d4e;
                font-size: 36px;
                margin-top: 8px;
            }}

            .card:nth-child(4) strong {{
                color: #d44c56;
            }}

            section {{
                background: white;
                border-radius: 16px;
                padding: 30px;
                margin-bottom: 24px;
                box-shadow: 0 4px 16px #152b4508;
            }}

            h2 {{
                margin-top: 0;
                color: #142d4e;
                font-size: 23px;
                border-left: 5px solid #128c91;
                padding-left: 14px;
            }}

            h3 {{
                color: #142d4e;
                font-size: 17px;
            }}

            img {{
                display: block;
                width: 100%;
                height: auto;
                border-radius: 8px;
            }}

            .table-wrap {{
                overflow-x: auto;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                font-size: 14px;
            }}

            th {{
                background: #142d4e;
                color: white;
                padding: 14px;
                text-align: left;
                white-space: nowrap;
            }}

            td {{
                padding: 13px 14px;
                border-bottom: 1px solid #e5eaf0;
            }}

            tr:nth-child(even) {{
                background: #f5f8fc;
            }}

            tbody tr:hover {{
                background: #e7f5f3;
            }}

            .gallery {{
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 20px;
            }}

            .chart {{
                border: 1px solid #e3e9f1;
                border-radius: 12px;
                padding: 16px;
                min-width: 0;
            }}

            .insights {{
                white-space: pre-wrap;
                background: #edf8f7;
                color: #164e52;
                padding: 25px;
                border-radius: 12px;
                line-height: 1.9;
                font-size: 15px;
            }}

            .note {{
                font-size: 14px;
                color: #52637a;
            }}

            button {{
                background: #128c91;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: 600;
                cursor: pointer;
                margin-top: 18px;
            }}

            footer {{
                text-align: center;
                color: #64748b;
                padding: 25px;
                font-size: 13px;
            }}

            @media (max-width: 800px) {{

                .kpis {{
                    grid-template-columns: repeat(2, 1fr);
                }}

                .gallery {{
                    grid-template-columns: 1fr;
                }}

                header, section {{
                    padding: 22px;
                }}

            }}

            @media (max-width: 450px) {{

                .kpis {{
                    grid-template-columns: 1fr;
                }}

            }}

            @page {{
                size: A4 landscape;
                margin: 12mm;
            }}

            @media print {{

                body {{
                    background: white;
                    print-color-adjust: exact;
                    -webkit-print-color-adjust: exact;
                }}

                button {{
                    display: none;
                }}

                .container {{
                    width: 100%;
                    padding: 0;
                }}

                section {{
                    box-shadow: none;
                    padding: 10px;
                }}

                .chart, .card, tr {{
                    break-inside: avoid;
                }}

                table {{
                    font-size: 10px;
                }}

                th, td {{
                    padding: 6px;
                    white-space: normal;
                }}

                .gallery {{
                    grid-template-columns: repeat(2, 1fr);
                }}

            }}

        </style>

    </head>

    <body>

        <div class="container">

            <header>

                <div class="eyebrow">
                    ACADEMIC ANALYTICS REPORT
                </div>

                <h1>Student Performance<br>
                Analytics & Insights</h1>

                <p>{source_description} · Semester {semester}</p>

                <p>Source file · {escape(source_name)}</p>

                <p>Generated on {generated}</p>

                <button onclick="window.print()">
                    Print / Save as PDF
                </button>

            </header>

            <div class="kpis">

                <div class="card">
                    <span>TOTAL STUDENTS</span>
                    <strong>{total_students}</strong>
                </div>

                <div class="card">
                    <span>AVERAGE SCORE</span>
                    <strong>{average:.1f}%</strong>
                </div>

                <div class="card">
                    <span>PASS RATE</span>
                    <strong>{pass_rate:.1f}%</strong>
                </div>

                <div class="card">
                    <span>HIGH RISK</span>
                    <strong>{high_risk}</strong>
                </div>

            </div>

            <section>

                <h2>Executive Dashboard</h2>

                {dashboard}

            </section>

            <section>

                <h2>Automated Academic Insights</h2>

                <div class="insights">{escape(insights)}</div>

            </section>

            <section>

                <h2>Semester Comparison</h2>

                <div class="table-wrap">
                    {dataframe_table(semester_summary)}
                </div>

            </section>

            <section>

                <h2>Subject Performance · Semester {semester}</h2>

                <div class="table-wrap">
                    {dataframe_table(subject_summary)}
                </div>

            </section>

            <section>

                <h2>Top 10 Performers · Semester {semester}</h2>

                <div class="table-wrap">
                    {dataframe_table(top_students)}
                </div>

            </section>

            <section>

                <h2>Academic Risk Analysis</h2>

                <div class="table-wrap">
                    {dataframe_table(risk_summary)}
                </div>

            </section>

            <section>

                <h2>Data Quality Report</h2>

                <div class="table-wrap">
                    {dataframe_table(quality_df)}
                </div>

            </section>

            {statistical_tables}

            <section>

                <h2>Visual Analytics</h2>

                <div class="gallery">
                    {gallery}
                </div>

            </section>

            <section>

                <h2>Methodology and Limitations</h2>

                <p class="note">
                    Results are calculated from the supplied dataset.
                    Risk classifications follow predefined academic
                    and attendance thresholds.
                </p>

                <p class="note">
                    Statistical tests are exploratory and use a
                    significance level of 0.05. Correlations do not
                    establish causation. Statistical assumptions and
                    multiple comparisons require consideration before
                    drawing conclusions.
                </p>

                <p class="note">
                    {"The demonstration dataset is generated through "
                     "mathematical simulation. Its relationships do not "
                     "establish real-world educational outcomes."
                     if synthetic else
                     "Interpretation depends on the quality and "
                     "representativeness of the supplied records."}
                </p>

            </section>

            <footer>

                Student Performance Analytics & Insights System
                <br>
                Python · NumPy · Pandas · SciPy · Matplotlib

            </footer>

        </div>

    </body>

    </html>
    """

    report_path = (
        REPORT_DIR / "student_analytics_report.html"
    )

    report_path.write_text(html, encoding="utf-8")

    return report_path