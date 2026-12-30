import unittest
from pathlib import Path

import pandas as pd

from src.data_loader import load_data
from src.data_cleaner import clean_data


class TestDataCleaning(unittest.TestCase):

    def test_invalid_records(self):

        base_dir = Path(__file__).resolve().parent.parent

        file_path = base_dir / "data" / "students.csv"

        # Load dataset
        df = load_data(file_path).copy()

        original_count = len(df)

        # Introduce deliberately invalid records
        df.loc[0, "Mathematics"] = 150

        df.loc[1, "Attendance"] = 120

        df.loc[2, "Physics"] = -10

        df.loc[3, "Study_Hours"] = 30

        df.loc[4, "Section"] = "Z"

        # Introduce duplicate record
        df = pd.concat(
            [df, df.iloc[[10]]],
            ignore_index=True
        )

        # Execute cleaning function
        clean_df, rejected_df, report = clean_data(df)

        # Verify duplicate detection
        self.assertEqual(
            report["Duplicates Removed"], 1
        )

        # Verify rejected records
        self.assertEqual(len(rejected_df), 5)

        # Verify valid records
        self.assertEqual(
            len(clean_df), original_count - 5
        )

        # Verify total record accounting
        self.assertEqual(
            len(clean_df) + len(rejected_df) + 1,
            len(df)
        )


if __name__ == "__main__":
    unittest.main()