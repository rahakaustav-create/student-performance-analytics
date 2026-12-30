from config import SUBJECTS


def search_student(results):
    student_id = input(
        "\nEnter Student ID (example ST001): "
    ).strip().upper()
    student = results[
        results["Student_ID"] == student_id
    ].sort_values("Semester")
    if student.empty:
        print("\nStudent ID not found.")
        return
    print("\n" + "=" * 60)
    print(f"INDIVIDUAL ACADEMIC REPORT — {student_id}")
    print("=" * 60)
    for _, row in student.iterrows():
        print("\n" + "-" * 60)
        print(f"SEMESTER {row['Semester']}")
        print("-" * 60)
        print(f"Section: {row['Section']}")
        print(f"Attendance: {row['Attendance']:.2f}%")
        print(
            f"Daily Study Hours: {row['Study_Hours']:.2f}"
        )
        print("\nSUBJECT-WISE MARKS")
        for subject in SUBJECTS:
            print(f"{subject:<20} {row[subject]}")
        print("\nACADEMIC SUMMARY")
        print(f"Total Marks: {row['Total_Marks']}")
        print(f"Percentage: {row['Percentage']:.2f}%")
        print(f"Grade: {row['Grade']}")
        print(f"Result: {row['Result']}")
        print(
            f"Failed Subjects: {row['Failed_Subjects']}"
        )
        print(
            f"Semester Rank: {row['Semester_Rank']}"
        )
        print(
            f"Section Rank: {row['Section_Rank']}"
        )
        print(
            f"Strongest Subject: {row['Strongest_Subject']}"
        )
        print(
            f"Weakest Subject: {row['Weakest_Subject']}"
        )
        print(
            f"Attendance Status: {row['Attendance_Status']}"
        )
        print(f"Risk Level: {row['Risk_Level']}")
        print(
            f"Performance Trend: {row['Performance_Trend']}"
        )
        print(
            f"Recommendation: {row['Recommendation']}"
        )
    print("\n" + "=" * 60)
