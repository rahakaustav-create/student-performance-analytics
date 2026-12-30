# ==================================================
# PROJECT CONFIGURATION
# ==================================================

SUBJECTS = [
    "Mathematics",
    "Physics",
    "Python",
    "Electronics",
    "Mechanics"
]

VALID_SECTIONS = ["A", "B", "C"]

VALID_SEMESTERS = [1, 2]

MIN_MARKS = 0
MAX_MARKS = 100

MIN_ATTENDANCE = 0
MAX_ATTENDANCE = 100

MIN_STUDY_HOURS = 0
MAX_STUDY_HOURS = 24

PASS_MARKS = 40

ATTENDANCE_THRESHOLD = 75

# ==================================================
# ACADEMIC PERFORMANCE CONFIGURATION
# ==================================================

GRADE_THRESHOLDS = {
    "A+": 90,
    "A": 80,
    "B+": 70,
    "B": 60,
    "C": 50,
    "D": 40
}

IMPROVEMENT_THRESHOLD = 5