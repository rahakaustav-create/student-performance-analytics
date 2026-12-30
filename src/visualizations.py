from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from matplotlib.ticker import PercentFormatter

from config import SUBJECTS, GRADE_THRESHOLDS


# ==================================================
# OUTPUT DIRECTORY
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CHART_DIR = BASE_DIR / "outputs" / "charts"


# ==================================================
# PROFESSIONAL COLOUR THEME
# ==================================================

NAVY = "#142D4E"
BLUE = "#3267C8"
TEAL = "#128C91"
GREEN = "#20A477"
RED = "#E35B63"
AMBER = "#E8A33D"
GREY = "#68778D"
LIGHT = "#F3F6FA"
WHITE = "#FFFFFF"

RISK_COLORS = {
    "Low Risk": GREEN,
    "Moderate Risk": AMBER,
    "High Risk": RED
}


# ==================================================
# GLOBAL VISUAL SETTINGS
# ==================================================

def configure_theme():
    plt.rcParams.update({
        "figure.facecolor": WHITE,
        "axes.facecolor": WHITE,
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titlesize": 16,
        "axes.titleweight": "bold",
        "axes.titlecolor": NAVY,
        "axes.labelcolor": NAVY,
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#D9E2EC",
        "xtick.color": GREY,
        "ytick.color": GREY,
        "grid.color": "#E5EAF0",
        "grid.alpha": 0.8,
        "legend.frameon": False,
        "savefig.dpi": 220
    })


# ==================================================
# COMMON CHART FUNCTIONS
# ==================================================

def new_chart(title, size=(11, 6)):
    fig, ax = plt.subplots(figsize=size)
    ax.set_title(
        title,
        loc="left",
        pad=20
    )
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    return fig, ax


def save_chart(fig, filename):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(
        CHART_DIR / filename,
        bbox_inches="tight",
        facecolor=fig.get_facecolor()
    )
    plt.close(fig)


def latest_semester(df):
    semester = df["Semester"].max()
    current = df[df["Semester"] == semester].copy()
    return current, semester


# ==================================================
# CHART 1: SUBJECT-WISE AVERAGES
# ==================================================

def subject_average_chart(df):
    data, semester = latest_semester(df)
    averages = data[SUBJECTS].mean()
    fig, ax = new_chart(
        f"Average Marks by Subject | Semester {semester}"
    )
    bars = ax.bar(
        averages.index,
        averages.values,
        color=TEAL,
        width=0.6
    )
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_ylim(0, 110)
    ax.set_ylabel("Average marks out of 100")
    save_chart(fig, "01_subject_averages.png")


# ==================================================
# CHART 2: PERCENTAGE DISTRIBUTION
# ==================================================

def percentage_histogram(df):
    data, semester = latest_semester(df)
    fig, ax = new_chart(
        f"Student Score Distribution | Semester {semester}"
    )
    values = data["Percentage"]
    ax.hist(
        values,
        bins=np.arange(0, 105, 5),
        color=BLUE,
        edgecolor=WHITE
    )
    ax.axvline(
        values.mean(),
        color=RED,
        linestyle="--",
        linewidth=2,
        label=f"Mean: {values.mean():.1f}%"
    )
    ax.axvline(
        values.median(),
        color=TEAL,
        linestyle=":",
        linewidth=2,
        label=f"Median: {values.median():.1f}%"
    )
    ax.set_xlabel("Percentage")
    ax.set_ylabel("Number of students")
    ax.legend()
    save_chart(fig, "02_percentage_distribution.png")


# ==================================================
# CHART 3: PASS AND FAIL DONUT
# ==================================================

def pass_fail_chart(df):
    data, semester = latest_semester(df)
    counts = data["Result"].value_counts().reindex(
        ["PASS", "FAIL"],
        fill_value=0
    )
    fig, ax = new_chart(
        f"Academic Results | Semester {semester}",
        (8, 6)
    )
    ax.pie(
        counts.values,
        labels=counts.index,
        colors=[GREEN, RED],
        autopct="%1.1f%%",
        startangle=90,
        pctdistance=0.82,
        wedgeprops={
            "width": 0.4,
            "edgecolor": WHITE
        }
    )
    ax.text(
        0, 0,
        f"{len(data)}\nStudents",
        ha="center",
        va="center",
        fontsize=18,
        fontweight="bold",
        color=NAVY
    )
    save_chart(fig, "03_pass_fail.png")


# ==================================================
# CHART 4: SUBJECT BOX PLOT
# ==================================================

def subject_boxplot(df):
    data, semester = latest_semester(df)
    fig, ax = new_chart(
        f"Subject Score Variation | Semester {semester}"
    )
    boxes = ax.boxplot(
        [data[subject].dropna() for subject in SUBJECTS],
        patch_artist=True,
        medianprops={
            "color": NAVY,
            "linewidth": 2
        }
    )
    colors = [BLUE, TEAL, GREEN, AMBER, RED]
    for index, box in enumerate(boxes["boxes"]):
        box.set_facecolor(colors[index % len(colors)])
        box.set_alpha(0.65)
    ax.set_xticks(
        range(1, len(SUBJECTS) + 1),
        SUBJECTS
    )
    ax.set_ylabel("Marks")
    ax.set_ylim(-5, 105)
    save_chart(fig, "04_subject_boxplot.png")


# ==================================================
# CHARTS 5 & 6: SCATTER PLOTS
# ==================================================

def scatter_chart(df, column, title, filename):
    data, semester = latest_semester(df)
    fig, ax = new_chart(
        f"{title} | Semester {semester}"
    )
    x = data[column].to_numpy(dtype=float)
    y = data["Percentage"].to_numpy(dtype=float)
    ax.scatter(
        x,
        y,
        color=TEAL,
        alpha=0.45,
        s=28,
        edgecolors="none"
    )
    if len(x) >= 2 and np.ptp(x) > 0:
        slope, intercept = np.polyfit(x, y, 1)
        line_x = np.linspace(x.min(), x.max(), 100)
        ax.plot(
            line_x,
            slope * line_x + intercept,
            color=RED,
            linewidth=2.5,
            label="Linear trend"
        )
        ax.legend()
    ax.set_xlabel(column.replace("_", " "))
    ax.set_ylabel("Academic percentage")
    ax.set_ylim(0, 105)
    save_chart(fig, filename)


# ==================================================
# CHART 7: CORRELATION HEATMAP
# ==================================================

def correlation_heatmap(df):
    data, semester = latest_semester(df)
    columns = SUBJECTS + [
        "Attendance",
        "Study_Hours",
        "Percentage"
    ]
    matrix = data[columns].corr()
    fig, ax = new_chart(
        f"Correlation Matrix | Semester {semester}",
        (11, 9)
    )
    ax.grid(False)
    image = ax.imshow(
        matrix,
        cmap="RdBu_r",
        vmin=-1,
        vmax=1
    )
    ax.set_xticks(range(len(columns)), columns)
    ax.set_yticks(range(len(columns)), columns)
    plt.setp(
        ax.get_xticklabels(),
        rotation=35,
        ha="right"
    )
    for i in range(len(columns)):
        for j in range(len(columns)):
            value = matrix.iloc[i, j]
            label = (
                f"{value:.2f}"
                if np.isfinite(value)
                else "N/A"
            )
            ax.text(
                j,
                i,
                label,
                ha="center",
                va="center",
                color=WHITE if abs(value) > 0.6 else NAVY,
                fontsize=10
            )
    fig.colorbar(
        image,
        ax=ax,
        label="Pearson correlation"
    )
    save_chart(fig, "07_correlation_heatmap.png")


# ==================================================
# CHART 8: SECTION COMPARISON
# ==================================================

def section_comparison(df):
    summary = df.pivot_table(
        index="Section",
        columns="Semester",
        values="Percentage",
        aggfunc="mean"
    )
    fig, ax = new_chart(
        "Section Performance by Semester"
    )
    summary.plot(
        kind="bar",
        ax=ax,
        color=[BLUE, TEAL],
        width=0.7,
        rot=0
    )
    ax.set_ylim(0, 105)
    ax.set_ylabel("Average percentage")
    ax.legend(title="Semester")
    save_chart(fig, "08_section_comparison.png")


# ==================================================
# CHART 9: SEMESTER TRENDS
# ==================================================

def semester_trend(df):
    summary = df.groupby("Semester")[SUBJECTS].mean()
    fig, ax = new_chart(
        "Subject Performance Across Semesters"
    )
    colors = [BLUE, TEAL, GREEN, AMBER, RED]
    for index, subject in enumerate(SUBJECTS):
        ax.plot(
            summary.index,
            summary[subject],
            marker="o",
            linewidth=2.5,
            markersize=8,
            label=subject,
            color=colors[index % len(colors)]
        )
    ax.set_xticks(summary.index)
    ax.set_xlabel("Semester")
    ax.set_ylabel("Average marks")
    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )
    save_chart(fig, "09_semester_trends.png")


# ==================================================
# CHART 10: TOP PERFORMERS
# ==================================================

def top_performers(df):
    data, semester = latest_semester(df)
    top = data.nlargest(
        10, "Percentage"
    ).sort_values("Percentage")
    fig, ax = new_chart(
        f"Top 10 Performers | Semester {semester}"
    )
    ax.grid(False)
    bars = ax.barh(
        top["Student_ID"],
        top["Percentage"],
        color=BLUE
    )
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_xlim(0, 110)
    ax.set_xlabel("Percentage")
    save_chart(fig, "10_top_performers.png")


# ==================================================
# CHART 11: GRADE DISTRIBUTION
# ==================================================

def grade_distribution(df):
    data, semester = latest_semester(df)
    grades = list(GRADE_THRESHOLDS) + ["F"]
    summary = pd.crosstab(
        data["Section"],
        data["Grade"]
    ).reindex(
        columns=grades,
        fill_value=0
    )
    fig, ax = new_chart(
        f"Grade Distribution by Section | Semester {semester}"
    )
    summary.plot(
        kind="bar",
        stacked=True,
        ax=ax,
        rot=0,
        width=0.65,
        color=[
            NAVY, BLUE, TEAL,
            GREEN, AMBER, "#ED9161", RED
        ]
    )
    ax.set_ylabel("Number of students")
    ax.legend(
        title="Grade",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )
    save_chart(fig, "11_grade_distribution.png")


# ==================================================
# CHART 12: ACADEMIC RISK
# ==================================================

def risk_distribution(df):
    data, semester = latest_semester(df)
    counts = data["Risk_Level"].value_counts().reindex(
        list(RISK_COLORS),
        fill_value=0
    )
    fig, ax = new_chart(
        f"Academic Risk Distribution | Semester {semester}"
    )
    bars = ax.bar(
        counts.index,
        counts.values,
        color=list(RISK_COLORS.values()),
        width=0.55
    )
    ax.bar_label(bars, padding=5)
    ax.set_ylim(0, max(counts.max() * 1.2, 1))
    ax.set_ylabel("Number of students")
    save_chart(fig, "12_risk_distribution.png")


# ==================================================
# COMBINED ANALYTICS DASHBOARD
# ==================================================

def create_dashboard(df):
    data, semester = latest_semester(df)
    fig = plt.figure(
        figsize=(18, 12),
        facecolor=LIGHT
    )
    grid = fig.add_gridspec(
        3,
        4,
        height_ratios=[0.58, 1.5, 1.5],
        left=0.06,
        right=0.96,
        top=0.87,
        bottom=0.08,
        hspace=0.55,
        wspace=0.5
    )
    fig.text(
        0.06,
        0.95,
        "Student Performance Analytics",
        fontsize=28,
        fontweight="bold",
        color=NAVY
    )
    fig.text(
        0.06,
        0.91,
        f"Academic overview  |  Semester {semester}  |  "
        "Student academic records",
        fontsize=13,
        color=GREY
    )
    pass_rate = (
        data["Result"] == "PASS"
    ).mean() * 100
    high_risk = (
        data["Risk_Level"] == "High Risk"
    ).sum()
    metrics = [
        ("TOTAL STUDENTS", str(len(data)), BLUE),
        (
            "AVERAGE SCORE",
            f"{data['Percentage'].mean():.1f}%",
            TEAL
        ),
        ("PASS RATE", f"{pass_rate:.1f}%", GREEN),
        ("HIGH RISK", str(high_risk), RED)
    ]
    # KPI cards
    for i, (label, value, color) in enumerate(metrics):
        ax = fig.add_subplot(grid[0, i])
        ax.set_facecolor(WHITE)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.text(
            0.08, 0.72,
            label,
            transform=ax.transAxes,
            fontsize=11,
            color=GREY,
            fontweight="bold"
        )
        ax.text(
            0.08, 0.18,
            value,
            transform=ax.transAxes,
            fontsize=25,
            color=color,
            fontweight="bold"
        )
    # Subject averages
    ax1 = fig.add_subplot(grid[1, :2])
    averages = data[SUBJECTS].mean().sort_values()
    bars = ax1.barh(
        averages.index,
        averages.values,
        color=TEAL
    )
    ax1.bar_label(bars, fmt="%.1f", padding=4)
    ax1.set_xlim(0, 110)
    ax1.set_title(
        "Average Marks by Subject",
        loc="left",
        pad=12
    )
    # Score distribution
    ax2 = fig.add_subplot(grid[1, 2:])
    ax2.hist(
        data["Percentage"],
        bins=np.arange(0, 105, 5),
        color=BLUE,
        edgecolor=WHITE
    )
    ax2.set_title(
        "Score Distribution",
        loc="left",
        pad=12
    )
    ax2.set_xlabel("Percentage")
    ax2.set_ylabel("Students")
    # Risk distribution
    ax3 = fig.add_subplot(grid[2, :2])
    risk = data["Risk_Level"].value_counts().reindex(
        list(RISK_COLORS),
        fill_value=0
    )
    bars = ax3.bar(
        risk.index,
        risk.values,
        color=list(RISK_COLORS.values()),
        width=0.55
    )
    ax3.bar_label(bars, padding=4)
    ax3.set_ylim(0, max(risk.max() * 1.2, 1))
    ax3.set_title(
        "Academic Risk",
        loc="left",
        pad=12
    )
    # Section comparison
    ax4 = fig.add_subplot(grid[2, 2:])
    section = df.pivot_table(
        index="Section",
        columns="Semester",
        values="Percentage",
        aggfunc="mean"
    )
    section.plot(
        kind="bar",
        ax=ax4,
        rot=0,
        color=[BLUE, TEAL]
    )
    ax4.set_title(
        "Section Performance",
        loc="left",
        pad=12
    )
    ax4.set_ylim(0, 105)
    ax4.set_ylabel("Average percentage")
    ax4.legend(title="Semester")
    fig.text(
        0.06,
        0.025,
        "Student Performance Analytics & Insights System",
        color=GREY,
        fontsize=10
    )
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        CHART_DIR / "13_analytics_dashboard.png",
        dpi=200,
        bbox_inches="tight",
        facecolor=LIGHT
    )
    plt.close(fig)


# ==================================================
# GENERATE ALL VISUALISATIONS
# ==================================================

def generate_all_charts(df):
    configure_theme()
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    subject_average_chart(df)
    percentage_histogram(df)
    pass_fail_chart(df)
    subject_boxplot(df)
    scatter_chart(
        df,
        "Attendance",
        "Attendance vs Academic Performance",
        "05_attendance_scatter.png"
    )
    scatter_chart(
        df,
        "Study_Hours",
        "Study Hours vs Academic Performance",
        "06_study_hours_scatter.png"
    )
    correlation_heatmap(df)
    section_comparison(df)
    semester_trend(df)
    top_performers(df)
    grade_distribution(df)
    risk_distribution(df)
    create_dashboard(df)
    print("\n12 graphs and 1 dashboard generated.")
    print(f"Chart directory: {CHART_DIR}")
