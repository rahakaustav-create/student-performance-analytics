from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

NUM_STUDENTS = 500
student_ids = [
    f"ST{i:03d}" for i in range(1, NUM_STUDENTS + 1)
]

print(student_ids[:10])
print("Total students:", len(student_ids))

# Generate student sections
sections = rng.choice(
    ["A", "B", "C"],
    size=NUM_STUDENTS,
    p=[0.35, 0.35, 0.30]
)

# Calculate section distribution
unique_sections, counts = np.unique(
    sections,
    return_counts=True
)

# Display section distribution
print("\nSection Distribution")

for section, count in zip(unique_sections, counts):
    print(f"Section {section}: {count} students")

print("Total students:", np.sum(counts))

# Generate attendance percentages
attendance = rng.normal(
    loc=80,
    scale=10,
    size=NUM_STUDENTS
)

# Restrict attendance to valid simulation limits
attendance = np.clip(attendance, 30, 100)

# Round to two decimal places
attendance = np.round(attendance, 2)

# Display attendance statistics
print("\nAttendance Analysis")

print("First 10 values:", attendance[:10])

print(f"Average Attendance: {np.mean(attendance):.2f}%")
print(f"Minimum Attendance: {np.min(attendance):.2f}%")
print(f"Maximum Attendance: {np.max(attendance):.2f}%")
print(f"Standard Deviation: {np.std(attendance):.2f}")


low_attendance = attendance < 75

print("Students below 75%:", np.sum(low_attendance))

# Generate random variation in study habits
study_noise = rng.normal(
    loc=0,
    scale=1.5,
    size=NUM_STUDENTS
)

# Establish relationship with attendance
study_hours = 3.5 + 0.04 * (attendance - 80) + study_noise

# Restrict and round study hours
study_hours = np.clip(study_hours, 0, 10)
study_hours = np.round(study_hours, 2)

# Display study hours statistics
print("\nStudy Hours Analysis")

print("First 10 values:", study_hours[:10])

print(f"Average Study Hours: {np.mean(study_hours):.2f}")
print(f"Minimum Study Hours: {np.min(study_hours):.2f}")
print(f"Maximum Study Hours: {np.max(study_hours):.2f}")
print(f"Standard Deviation: {np.std(study_hours):.2f}")

# Identify different study patterns
print("Students studying below 2 hours:", np.sum(study_hours < 2))
print("Students studying above 5 hours:", np.sum(study_hours > 5))

# Generate individual academic ability
academic_ability = rng.normal(
    loc=65,
    scale=12,
    size=NUM_STUDENTS
)

# Subject-specific marks adjustments
subject_adjustments = {
    "Mathematics": -5,
    "Physics": -2,
    "Python": 5,
    "Electronics": -4,
    "Mechanics": 0
}


# Function to generate subject marks
def generate_marks(ability, attendance, study_hours, adjustment, rng):

    exam_noise = rng.normal(
        loc=0,
        scale=8,
        size=len(ability)
    )

    marks = (
        ability
        + 0.3 * (attendance - 80)
        + 4 * (study_hours - 3.5)
        + adjustment
        + exam_noise
    )

    marks = np.clip(marks, 0, 100)

    return np.round(marks).astype(int)


# Generate marks for all subjects
subject_marks = {}

for subject, adjustment in subject_adjustments.items():

    subject_marks[subject] = generate_marks(
        academic_ability,
        attendance,
        study_hours,
        adjustment,
        rng
    )


# Display subject-wise statistics
print("\nSubject-wise Performance")

for subject, marks in subject_marks.items():

    print(f"\n{subject}")
    print(f"Average Marks: {np.mean(marks):.2f}")
    print(f"Highest Marks: {np.max(marks)}")
    print(f"Lowest Marks: {np.min(marks)}")
    print(f"Failed Students: {np.sum(marks < 40)}")

# ==================================================
# SEMESTER 2 SIMULATION
# ==================================================

# Generate Semester 2 attendance
attendance_change = rng.normal(
    loc=1,
    scale=5,
    size=NUM_STUDENTS
)

attendance_sem2 = attendance + attendance_change
attendance_sem2 = np.clip(attendance_sem2, 30, 100)
attendance_sem2 = np.round(attendance_sem2, 2)


# Generate Semester 2 study hours
study_change = rng.normal(
    loc=0.2,
    scale=0.8,
    size=NUM_STUDENTS
)

study_hours_sem2 = (
    study_hours
    + study_change
    + 0.04 * (attendance_sem2 - attendance)
)

study_hours_sem2 = np.clip(study_hours_sem2, 0, 10)
study_hours_sem2 = np.round(study_hours_sem2, 2)


# Simulate academic progress
academic_progress = rng.normal(
    loc=2,
    scale=6,
    size=NUM_STUDENTS
)

ability_sem2 = academic_ability + academic_progress


# Generate Semester 2 marks
subject_marks_sem2 = {}

for subject, adjustment in subject_adjustments.items():

    subject_marks_sem2[subject] = generate_marks(
        ability_sem2,
        attendance_sem2,
        study_hours_sem2,
        adjustment,
        rng
    )


# Create marks matrices
sem1_matrix = np.column_stack(
    list(subject_marks.values())
)

sem2_matrix = np.column_stack(
    list(subject_marks_sem2.values())
)


# Calculate individual averages
sem1_average = np.mean(sem1_matrix, axis=1)
sem2_average = np.mean(sem2_matrix, axis=1)


# Calculate performance change
performance_change = np.round(
    sem2_average - sem1_average, 2
)


# Classify performance trends
improved = performance_change > 5

declined = performance_change < -5

stable = (
    (performance_change >= -5)
    & (performance_change <= 5)
)


# Display semester comparison
print("\nSEMESTER PERFORMANCE ANALYSIS")
print("-" * 40)

print(f"Semester 1 Average: {np.mean(sem1_average):.2f}")
print(f"Semester 2 Average: {np.mean(sem2_average):.2f}")

print(f"Average Change: {np.mean(performance_change):.2f}")

print(f"Improved Students: {np.sum(improved)}")
print(f"Declined Students: {np.sum(declined)}")
print(f"Stable Students: {np.sum(stable)}")

print(f"Total Students: {NUM_STUDENTS}")

print("\nMatrix Dimensions")
print("Semester 1:", sem1_matrix.shape)
print("Semester 2:", sem2_matrix.shape)

# ==================================================
# PANDAS DATAFRAME CREATION
# ==================================================

# Create Semester 1 DataFrame
df_sem1 = pd.DataFrame({
    "Student_ID": student_ids,
    "Section": sections,
    "Semester": 1,
    "Attendance": attendance,
    "Study_Hours": study_hours,
    **subject_marks
})


# Create Semester 2 DataFrame
df_sem2 = pd.DataFrame({
    "Student_ID": student_ids,
    "Section": sections,
    "Semester": 2,
    "Attendance": attendance_sem2,
    "Study_Hours": study_hours_sem2,
    **subject_marks_sem2
})


# Combine both semesters
df = pd.concat(
    [df_sem1, df_sem2],
    axis=0,
    ignore_index=True
)


# Sort student records
df = df.sort_values(
    by=["Student_ID", "Semester"]
).reset_index(drop=True)


# Display dataset preview
print("\nSTUDENT DATASET PREVIEW")
print("=" * 80)

print(df.head(10).to_string(index=False))


# Display dataset summary
print("\nDATASET SUMMARY")
print("=" * 40)

print(f"Total Records: {df.shape[0]}")
print(f"Total Columns: {df.shape[1]}")
print(f"Unique Students: {df['Student_ID'].nunique()}")
print(f"Total Semesters: {df['Semester'].nunique()}")


# Display dataset information
print("\nDATASET INFORMATION")
print("=" * 40)

df.info()


# Display descriptive statistics
print("\nDESCRIPTIVE STATISTICS")
print("=" * 80)

print(df.describe().round(2).to_string())


# Dataset integrity checks
assert len(df) == NUM_STUDENTS * 2, "Incorrect record count"

assert df["Student_ID"].nunique() == NUM_STUDENTS, \
    "Invalid student count"

assert not df.isna().any().any(), \
    "Missing values detected"

assert not df.duplicated(
    subset=["Student_ID", "Semester"]
).any(), "Duplicate records detected"

assert set(df["Semester"]) == {1, 2}, \
    "Invalid semester values"


print("\nAll dataset integrity checks passed successfully.")
# ==================================================
# EXPORT DATASET TO CSV
# ==================================================

DATA_DIR = Path(__file__).resolve().parent

OUTPUT_FILE = DATA_DIR / "students.csv"

df.to_csv(OUTPUT_FILE, index=False)

print("\nDATASET EXPORTED SUCCESSFULLY")
print("=" * 50)

print(f"File Location: {OUTPUT_FILE}")
print(f"Total Records: {len(df)}")
print(f"Total Columns: {df.shape[1]}")