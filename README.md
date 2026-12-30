# Student Performance Analytics & Insights

How did the same students perform across two semesters? This Python application links academic records by student ID, checks the data and builds a printable HTML report with embedded charts.

![Semester 2 dashboard from the synthetic demonstration](screenshots/dashboard.png)

## Results on the included sample

| Semester | Students | Average | Passed | Pass rate |
|---|---:|---:|---:|---:|
| 1 | 500 | 61.67% | 393 | 78.6% |
| 2 | 500 | 65.04% | 411 | 82.2% |

The pass rate rose by 3.6 percentage points. In semester 2 the rules flagged 91 students as high risk. That count differs from the 89 who failed because attendance also affects risk.


## Run locally

Tested with Python 3.12. Use Python 3.12 or 3.14 and run these commands from the repository root on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --report
python -m unittest discover -s tests -v
```

The synthetic CSV is included. To recreate it, run `python data/generate_dataset.py`. This replaces data/students.csv. Keep personal datasets elsewhere. Integration tests run a separate copy of the pipeline.

Open `outputs/reports/student_analytics_report.html` in a browser. Use Print / Save as PDF to export it. For the interactive menu run `python main.py`, choose 1 to analyse, then 4 to look up ST001 or 9 to view the report. Tkinter is optional.

## Input and output

For a separate file use `python main.py --input path/to/records.csv --report`. Each run reuses the output paths. Archive important results first.

| CSV fields | Expected values |
|---|---|
| Student_ID, Section, Semester | ST followed by at least three digits, A/B/C, 1 or 2 |
| Attendance, Study_Hours | 0–100 percent, 0–24 hours per day |
| Mathematics, Physics, Python, Electronics, Mechanics | Each scored from 0 to 100 |

Pandas removes duplicate rows and separates invalid records with reasons. NumPy assigns grades. Pandas calculates ranks and performance changes. A score below 40 in any subject results in failure. Tied percentages share rank within a semester or section. Changes above five percentage points count as improvement and changes below minus five count as decline.

## Reading the results

SciPy computes Pearson and Spearman correlations, Welch’s test for sections A and B, one-way ANOVA across sections and a paired t-test for students with both semesters. The tests are exploratory at 0.05 without multiple-testing correction. Review independence, variance and distribution assumptions before interpreting results.

![Subject relationships](screenshots/correlation.png)

The sample contains 500 simulated students and 1,000 records. The generator deliberately links attendance, study habits and scores. These relationships cannot establish real-world effects. Subject scores contribute to the overall percentage, so part of their correlation is mechanical. Risk flags use fixed thresholds and require human review.

## Project structure

- `main.py` coordinates the menu and command-line workflow.
- `config.py` stores subject and grade settings.
- `src/` contains validation, performance scoring, statistics, charts and reporting.
- `tests/` contains unit and integration checks.
- `outputs/` holds local reports, charts, logs and processed records.

Keep identifiable records and individual reports private. The included previews use generated data.
