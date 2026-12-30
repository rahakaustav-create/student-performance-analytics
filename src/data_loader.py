from pathlib import Path

import csv
import pandas as pd


def load_data(file_path: str | Path) -> pd.DataFrame:
    """
    Load student academic records from a CSV file.
    Parameters:
        file_path: Location of the input CSV file.
    Returns:
        A Pandas DataFrame containing student records.
    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the CSV is invalid or empty.
    """
    file_path = Path(file_path)
    # Check whether the file exists
    if not file_path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )
    # Validate file extension
    if file_path.suffix.lower() != ".csv":
        raise ValueError(
            "Invalid file format. Please provide a CSV file."
        )
    # Pandas renames repeated headers, so validate the raw CSV first.
    with file_path.open(encoding="utf-8-sig", newline="") as stream:
        header = next((row for row in csv.reader(stream) if row), [])
        names = [name.strip() for name in header]
        if len(names) != len(set(names)):
            raise ValueError("Duplicate column names detected.")
    try:
        df = pd.read_csv(file_path)
    except pd.errors.EmptyDataError as error:
        raise ValueError(
            "The CSV file is empty."
        ) from error
    except pd.errors.ParserError as error:
        raise ValueError(
            "The CSV file contains invalid formatting."
        ) from error
    # Check for header-only CSV files
    if df.empty:
        raise ValueError(
            "The dataset contains no student records."
        )
    return df
