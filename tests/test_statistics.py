import unittest

import pandas as pd
import numpy as np

from config import SUBJECTS

from src.statistics_engine import (
    descriptive_statistics,
    correlation_analysis,
    hypothesis_tests,
    detect_outliers
)

from src.insights import classify_risk


class TestStatistics(unittest.TestCase):

    def setUp(self):

        self.df = pd.DataFrame({

            "Student_ID": [
                "ST001", "ST002", "ST003",
                "ST004", "ST005", "ST006"
            ],

            "Semester": [1, 1, 1, 1, 1, 1],

            "Section": ["A", "A", "B", "B", "C", "C"],

            "Attendance": [60, 70, 80, 85, 90, 95],

            "Study_Hours": [1, 2, 3, 4, 5, 6],

            "Percentage": [40, 50, 60, 70, 80, 90],

            "Failed_Subjects": [2, 1, 0, 0, 0, 0]
        })

        for subject in SUBJECTS:

            self.df[subject] = [40, 50, 60, 70, 80, 90]

    def test_mean(self):

        result = descriptive_statistics(self.df)

        self.assertAlmostEqual(
            result.loc[0, "Mean"],
            65.0
        )

    def test_median(self):

        result = descriptive_statistics(self.df)

        self.assertEqual(
            result.loc[0, "Median"],
            65
        )

    def test_range(self):

        result = descriptive_statistics(self.df)

        self.assertEqual(
            result.loc[0, "Range"],
            50
        )

    def test_iqr(self):

        result = descriptive_statistics(self.df)

        self.assertEqual(
            result.loc[0, "IQR"],
            25
        )

    def test_standard_deviation(self):

        result = descriptive_statistics(self.df)

        expected = np.std([40, 50, 60, 70, 80, 90])

        self.assertAlmostEqual(
            result.loc[0, "Standard_Deviation"],
            expected,
            places=3
        )

    def test_subject_pass_rate(self):

        result = descriptive_statistics(self.df)

        self.assertEqual(
            result.loc[0, "Pass_Percentage"],
            100
        )

    def test_correlation(self):

        result = correlation_analysis(self.df)

        record = result[
            (result["Variable_1"] == "Study_Hours")
            & (result["Variable_2"] == "Percentage")
        ]

        self.assertAlmostEqual(
            record.iloc[0]["Pearson_r"],
            1.0
        )

    def test_high_risk(self):

        result = classify_risk(self.df)

        self.assertEqual(
            result.loc[0, "Risk_Level"],
            "High Risk"
        )

    def test_moderate_risk(self):

        result = classify_risk(self.df)

        self.assertEqual(
            result.loc[1, "Risk_Level"],
            "Moderate Risk"
        )

    def test_low_risk(self):

        result = classify_risk(self.df)

        self.assertEqual(
            result.loc[2, "Risk_Level"],
            "Low Risk"
        )

    def test_outlier_detection(self):

        df = self.df.copy()

        df["Mathematics"] = [
            60, 61, 62, 63, 64, 100
        ]

        result = detect_outliers(df)

        maths_outliers = result[
            result["Variable"] == "Mathematics"
        ]

        self.assertEqual(
            len(maths_outliers),
            1
        )

    def test_hypothesis_tests(self):

        result = hypothesis_tests(self.df)

        self.assertIn(
            "Welch t-test A vs B",
            result["Test"].values
        )

        self.assertIn(
            "One-way ANOVA across sections",
            result["Test"].values
        )

    def test_paired_t_test(self):

        second = self.df.copy()

        second["Semester"] = 2

        second["Percentage"] = [
            45, 52, 68, 73, 85, 89
        ]

        combined = pd.concat(
            [self.df, second],
            ignore_index=True
        )

        result = hypothesis_tests(combined)

        self.assertIn(
            "Paired t-test Semester 2 vs 1",
            result["Test"].values
        )


if __name__ == "__main__":
    unittest.main()