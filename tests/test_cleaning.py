import os
import sys
import pandas as pd
import pytest

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import PROCESSED_PATH

class TestCleaning:

    def test_cleaned_file_exists(self):
        """Check cleaned file was created"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        assert os.path.exists(path), \
            f"Cleaned file not found at {path}"

    def test_no_null_values(self):
        """Check no null values in cleaned data"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert df.isnull().sum().sum() == 0, \
            "Cleaned data still has null values"

    def test_no_duplicate_transactions(self):
        """Check no duplicate transaction IDs"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert df["transaction_id"].duplicated().sum() == 0, \
            "Duplicate transaction IDs found"

    def test_amount_is_positive(self):
        """Check all amounts are positive"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert (df["amount"] > 0).all(), \
            "Negative or zero amounts found"

    def test_is_fraud_is_binary(self):
        """Check is_fraud only contains 0 or 1"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert set(df["is_fraud"].unique()).issubset({0, 1}), \
            "is_fraud contains values other than 0 and 1"

    def test_fraud_cases_exist(self):
        """Check fraud cases are present"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert df["is_fraud"].sum() > 0, \
            "No fraud cases found in cleaned data"

    def test_amount_is_float(self):
        """Check amount column is float type"""
        path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
        df   = pd.read_csv(path)
        assert df["amount"].dtype == float, \
            "Amount column is not float type"

    def test_featured_file_exists(self):
        """Check featured file was created by Phase 3"""
        path = os.path.join(PROCESSED_PATH, "featured_transactions.csv")
        assert os.path.exists(path), \
            f"Featured file not found at {path}"

    def test_featured_file_has_new_columns(self):
        """Check feature engineering columns exist"""
        path = os.path.join(PROCESSED_PATH, "featured_transactions.csv")
        df   = pd.read_csv(path)
        new_columns = [
            "amount_zscore",
            "is_high_amount",
            "hour_of_day",
            "is_night_transaction",
            "is_weekend",
            "fraud_risk_score"
        ]
        for col in new_columns:
            assert col in df.columns, \
                f"Missing feature column: {col}"

    def test_fraud_risk_score_range(self):
        """Check fraud risk score is between 0 and 10"""
        path = os.path.join(PROCESSED_PATH, "featured_transactions.csv")
        df   = pd.read_csv(path)
        assert df["fraud_risk_score"].min() >= 0, \
            "Fraud risk score below 0"
        assert df["fraud_risk_score"].max() <= 10, \
            "Fraud risk score above 10"