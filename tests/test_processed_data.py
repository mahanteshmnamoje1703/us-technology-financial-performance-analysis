import unittest
from pathlib import Path
import pandas as pd

class ProcessedDataTests(unittest.TestCase):
    def test_summary_has_expected_shape_and_keys(self):
        path = Path("data/processed/annual_financials_summary.csv")
        self.assertTrue(path.exists(), f"Missing {path}")
        df = pd.read_csv(path)
        self.assertEqual(len(df), 25)
        self.assertEqual(df["ticker"].nunique(), 5)
        self.assertEqual(df[["ticker", "fiscal_year"]].duplicated().sum(), 0)

    def test_financial_values_are_nonnegative_where_expected(self):
        df = pd.read_csv("data/processed/annual_financials_summary.csv")
        for col in ["revenue", "total_assets"]:
            self.assertTrue((df[col].dropna() >= 0).all(), col)

if __name__ == "__main__":
    unittest.main()
