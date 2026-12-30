import unittest

import pandas as pd

from config import SUBJECTS

from src.performance import (
    calculate_performance,
    calculate_rankings,
    calculate_improvement
)


class TestStudentPerformance(unittest.TestCase):

    def setUp(self):

        """
        Create controlled test data before each test.
        """

        self.df = pd.DataFrame({

            "Student_ID": [
                "ST001",
                "ST002",
                "ST003",
                "ST004"
            ],

            "Section": [
                "A", "A", "B", "B"
            ],

            "Semester": [
                1, 1, 1, 1
            ],

            "Attendance": [
                85, 70, 95, 80
            ],

            "Study_Hours": [
                4, 2, 6, 3
            ],

            "Mathematics": [
                80, 30, 95, 60
            ],

            "Physics": [
                80, 70, 95, 60
            ],

            "Python": [
                80, 75, 95, 60
            ],

            "Electronics": [
                80, 65, 95, 60
            ],

            "Mechanics": [
                80, 60, 95, 60
            ]
        })

        self.results = calculate_performance(self.df)

    # TEST 1: Total marks
    def test_total_marks(self):

        self.assertEqual(
            self.results.loc[0, "Total_Marks"],
            400
        )

    # TEST 2: Percentage
    def test_percentage(self):

        self.assertEqual(
            self.results.loc[0, "Percentage"],
            80
        )

    # TEST 3: Grade
    def test_grade(self):

        self.assertEqual(
            self.results.loc[0, "Grade"],
            "A"
        )

    # TEST 4: Passing result
    def test_pass_result(self):

        self.assertEqual(
            self.results.loc[0, "Result"],
            "PASS"
        )

    # TEST 5: Failing result
    def test_fail_result(self):

        self.assertEqual(
            self.results.loc[1, "Result"],
            "FAIL"
        )

    # TEST 6: Failed subject count
    def test_failed_subjects(self):

        self.assertEqual(
            self.results.loc[1, "Failed_Subjects"],
            1
        )

    # TEST 7: Grade override
    def test_failed_grade(self):

        self.assertEqual(
            self.results.loc[1, "Grade"],
            "F"
        )

    # TEST 8: Attendance eligibility
    def test_attendance_status(self):

        self.assertEqual(
            self.results.loc[1, "Attendance_Status"],
            "Short Attendance"
        )

    # TEST 9: Strongest subject
    def test_strongest_subject(self):

        self.assertEqual(
            self.results.loc[1, "Strongest_Subject"],
            "Python"
        )

    # TEST 10: Weakest subject
    def test_weakest_subject(self):

        self.assertEqual(
            self.results.loc[1, "Weakest_Subject"],
            "Mathematics"
        )

    # TEST 11: Semester ranking
    def test_semester_ranking(self):

        ranked = calculate_rankings(self.results)

        self.assertEqual(
            ranked.loc[2, "Semester_Rank"],
            1
        )

    # TEST 12: Section ranking
    def test_section_ranking(self):

        ranked = calculate_rankings(self.results)

        self.assertEqual(
            ranked.loc[0, "Section_Rank"],
            1
        )

    # TEST 13: Passing boundary
    def test_passing_boundary(self):

        df = self.df.copy()

        df.loc[0, SUBJECTS] = 40

        result = calculate_performance(df)

        self.assertEqual(
            result.loc[0, "Result"],
            "PASS"
        )

        self.assertEqual(
            result.loc[0, "Grade"],
            "D"
        )

    # TEST 14: Ranking ties
    def test_ranking_ties(self):

        df = self.df.copy()

        df.loc[3, SUBJECTS] = 80

        results = calculate_performance(df)

        ranked = calculate_rankings(results)

        self.assertEqual(
            ranked.loc[0, "Semester_Rank"],
            ranked.loc[3, "Semester_Rank"]
        )

    # TEST 15: Semester improvement
    def test_improvement(self):

        df = pd.DataFrame({

            "Student_ID": [
                "ST001", "ST001"
            ],

            "Semester": [1, 2],

            "Percentage": [70, 85]
        })

        result = calculate_improvement(df)

        self.assertEqual(
            result.loc[1, "Performance_Change"],
            15
        )

        self.assertEqual(
            result.loc[1, "Performance_Trend"],
            "Improved"
        )

    # TEST 16: Semester decline
    def test_decline(self):

        df = pd.DataFrame({

            "Student_ID": [
                "ST001", "ST001"
            ],

            "Semester": [1, 2],

            "Percentage": [85, 70]
        })

        result = calculate_improvement(df)

        self.assertEqual(
            result.loc[1, "Performance_Trend"],
            "Declined"
        )

    # TEST 17: Stable performance
    def test_stable_performance(self):

        df = pd.DataFrame({

            "Student_ID": [
                "ST001", "ST001"
            ],

            "Semester": [1, 2],

            "Percentage": [70, 75]
        })

        result = calculate_improvement(df)

        self.assertEqual(
            result.loc[1, "Performance_Trend"],
            "Stable"
        )


if __name__ == "__main__":
    unittest.main()