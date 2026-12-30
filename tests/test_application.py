import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import pandas as pd
import tempfile
import shutil
import subprocess
import sys
import main
from src.data_loader import load_data
from src.student_search import search_student
from src.logger import setup_logger

class TestApplication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Generate fresh sample outputs without overwriting the user's files.
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        base = Path(__file__).resolve().parents[1]
        for filename in ["main.py", "config.py", "data/students.csv"]:
            (cls.root / filename).parent.mkdir(exist_ok=True)
            shutil.copy2(base / filename, cls.root / filename)
        shutil.copytree(base / "src", cls.root / "src", ignore=shutil.ignore_patterns("__pycache__"))
        subprocess.run([sys.executable, "main.py", "--report"], cwd=cls.root,
                       stdout=subprocess.DEVNULL, check=True)

    def test_duplicate_header(self):
        path = self.root / "bad.csv"
        path.write_text("ID,ID\n1,2\n")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            load_data(path)

    def test_menu_exit(self):
        with patch("builtins.input", return_value="0"), redirect_stdout(StringIO()) as out:
            main.interactive_menu(main.DEFAULT_DATASET)
        self.assertIn("closed", out.getvalue().lower())

    def test_search_both_semesters(self):
        data = pd.read_csv(self.root / "outputs/processed_data/student_performance.csv")
        with patch("builtins.input", return_value=" st001 "), redirect_stdout(StringIO()) as out:
            search_student(data)
        for label in ["ST001", "SEMESTER 1", "SEMESTER 2", "Risk Level"]:
            self.assertIn(label, out.getvalue())

    def test_unknown_student(self):
        with patch("builtins.input", return_value="ST999999"), redirect_stdout(StringIO()) as out:
            search_student(pd.DataFrame(columns=["Student_ID", "Semester"]))
        self.assertIn("not found", out.getvalue().lower())

    def test_logger(self):
        logger = setup_logger()
        self.assertEqual(len(logger.handlers), 1)
        logger.info("Logging check")
        self.assertIn("Logging check", Path("outputs/logs/application.log").read_text())

    def test_report(self):
        report = (self.root / "outputs/reports/student_analytics_report.html").read_text()
        self.assertIn("Synthetic academic dataset", report)
        self.assertEqual(report.count("data:image/png;base64,"), 13)
        for label in ["Hypothesis Tests", "Correlation Analysis", "Academic Risk Analysis"]:
            self.assertIn(label, report)

    def test_export(self):
        data = pd.read_csv(self.root / "outputs/processed_data/student_performance.csv")
        self.assertEqual(data.shape, (1000, 27))
        self.assertEqual(data.Student_ID.nunique(), 500)
        self.assertFalse(data.duplicated(["Student_ID", "Semester"]).any())
        self.assertFalse(data.Risk_Level.isna().any())

    def test_file_picker_cancel(self):
        import importlib.util
        if not importlib.util.find_spec("tkinter"):
            self.skipTest("Tkinter unavailable")
        from src.file_selector import select_csv_file
        with patch("tkinter.Tk"), patch("tkinter.filedialog.askopenfilename", return_value=""), patch("builtins.input", return_value="fallback.csv"):
            self.assertIsNone(select_csv_file())
