import os
import sys
import pandas as pd
import pytest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import RAW_DATA_PATH, PROCESSED_PATH

class TestIngestion:

    def test_raw_file_exists(self):
        """Check raw CSV file was downloaded"""
        assert os.path.exists(RAW_DATA_PATH), \
            f"Raw file not found at {RAW_DATA_PATH}"

    def test_raw_file_not_empty(self):
        """Check raw file has data"""
        df = pd.read_csv(RAW_DATA_PATH)
        assert len(df) > 0, "Raw file is empty"

    def test_raw_file_row_count(self):
        """Check correct number of rows"""
        df = pd.read_csv(RAW_DATA_PATH)
        assert len(df) == 284807, \
            f"Expected 284807 rows but got {len(df)}"

    def test_raw_file_has_required_columns(self):
        """Check required columns exist"""
        df = pd.read_csv(RAW_DATA_PATH)
        required = ["Time", "Amount", "Class"]
        for col in required:
            assert col in df.columns, \
                f"Missing column: {col}"

    def test_prepared_file_exists(self):
        """Check prepared file was created"""
        path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")
        assert os.path.exists(path), \
            f"Prepared file not found at {path}"

    def test_prepared_file_has_transaction_id(self):
        """Check transaction_id column was added"""
        path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")
        df   = pd.read_csv(path)
        assert "transaction_id" in df.columns, \
            "transaction_id column missing"

    def test_prepared_file_has_transaction_time(self):
        """Check transaction_time column was added"""
        path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")
        df   = pd.read_csv(path)
        assert "transaction_time" in df.columns, \
            "transaction_time column missing"

    def test_is_fraud_column_renamed(self):
        """Check Class column was renamed to is_fraud"""
        path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")
        df   = pd.read_csv(path)
        assert "is_fraud" in df.columns, \
            "is_fraud column missing"
        assert "Class" not in df.columns, \
            "Old Class column still exists"