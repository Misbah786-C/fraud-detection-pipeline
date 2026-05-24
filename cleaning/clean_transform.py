import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import PROCESSED_PATH

def load_data():
    """
    Load prepared data from local processed folder
    which was saved in Phase 1
    """
    print("=" * 50)
    print("STEP 1: Loading Data from Phase 1")
    print("=" * 50)

    input_path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")

    if not os.path.exists(input_path):
        print(f"ERROR: File not found at {input_path}")
        print("Make sure Phase 1 has been run first!")
        sys.exit(1)

    df = pd.read_csv(input_path)
    print(f"Data loaded successfully!")
    print(f"Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print("STEP 1 COMPLETE\n")
    return df


def remove_duplicates(df):
    """
    Step 2: Remove duplicate transactions
    """
    print("=" * 50)
    print("STEP 2: Removing Duplicates")
    print("=" * 50)

    before = len(df)
    df = df.drop_duplicates(subset=["transaction_id"])
    after  = len(df)
    removed = before - after

    print(f"Rows before : {before:,}")
    print(f"Rows after  : {after:,}")
    print(f"Duplicates removed: {removed}")
    print("STEP 2 COMPLETE\n")
    return df


def handle_missing_values(df):
    """
    Step 3: Handle missing/null values
    """
    print("=" * 50)
    print("STEP 3: Handling Missing Values")
    print("=" * 50)

    # Check nulls before
    null_counts = df.isnull().sum()
    total_nulls = null_counts.sum()
    print(f"Total null values found: {total_nulls}")

    if total_nulls > 0:
        print("\nNull values per column:")
        print(null_counts[null_counts > 0])

        # Fill missing amounts with median
        if df["amount"].isnull().any():
            median_amount = df["amount"].median()
            df["amount"] = df["amount"].fillna(median_amount)
            print(f"Filled missing amounts with median: {median_amount:.2f}")

        # Fill missing transaction_time with forward fill
        if df["transaction_time"].isnull().any():
            df["transaction_time"] = df["transaction_time"].fillna(method="ffill")
            print("Filled missing transaction times with forward fill")

        # Fill missing V columns with 0
        v_columns = [col for col in df.columns if col.startswith("V")]
        for col in v_columns:
            if df[col].isnull().any():
                df[col] = df[col].fillna(0)
        print("Filled missing V columns with 0")

    else:
        print("No missing values found — data is clean!")

    print("STEP 3 COMPLETE\n")
    return df


def fix_data_types(df):
    """
    Step 4: Fix and standardize data types
    """
    print("=" * 50)
    print("STEP 4: Fixing Data Types")
    print("=" * 50)

    # Ensure amount is float with 2 decimal places
    df["amount"] = df["amount"].astype(float).round(2)
    print("amount → float (2 decimal places)")

    # Ensure is_fraud is integer (0 or 1)
    df["is_fraud"] = df["is_fraud"].astype(int)
    print("is_fraud → integer (0 or 1)")

    # Ensure transaction_time is string in ISO format
    df["transaction_time"] = pd.to_datetime(df["transaction_time"], utc=True)
    df["transaction_time"] = df["transaction_time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    print("transaction_time → standardized UTC datetime string")

    # Ensure transaction_id is string
    df["transaction_id"] = df["transaction_id"].astype(str)
    print("transaction_id → string")

    # Ensure all V columns are float
    v_columns = [col for col in df.columns if col.startswith("V")]
    for col in v_columns:
        df[col] = df[col].astype(float)
    print(f"{len(v_columns)} V columns → float")

    print("\nFinal data types:")
    print(df.dtypes)
    print("STEP 4 COMPLETE\n")
    return df


def remove_invalid_transactions(df):
    """
    Step 5: Remove invalid transactions
    """
    print("=" * 50)
    print("STEP 5: Removing Invalid Transactions")
    print("=" * 50)

    before = len(df)

    # Remove transactions with negative amounts
    negative_amounts = df[df["amount"] < 0]
    if len(negative_amounts) > 0:
        print(f"Removing {len(negative_amounts)} transactions with negative amounts")
        df = df[df["amount"] >= 0]

    # Remove transactions with amount = 0
    zero_amounts = df[df["amount"] == 0]
    if len(zero_amounts) > 0:
        print(f"Removing {len(zero_amounts)} transactions with zero amounts")
        df = df[df["amount"] > 0]

    # Remove rows where is_fraud is not 0 or 1
    invalid_fraud = df[~df["is_fraud"].isin([0, 1])]
    if len(invalid_fraud) > 0:
        print(f"Removing {len(invalid_fraud)} rows with invalid fraud labels")
        df = df[df["is_fraud"].isin([0, 1])]

    after   = len(df)
    removed = before - after
    print(f"\nRows before : {before:,}")
    print(f"Rows after  : {after:,}")
    print(f"Invalid rows removed: {removed}")
    print("STEP 5 COMPLETE\n")
    return df


def print_cleaning_summary(df):
    """
    Step 6: Print final cleaning summary
    """
    print("=" * 50)
    print("CLEANING SUMMARY")
    print("=" * 50)
    print(f"  Final row count    : {len(df):,}")
    print(f"  Total columns      : {df.shape[1]}")
    print(f"  Fraud transactions : {df['is_fraud'].sum():,}")
    print(f"  Legit transactions : {(df['is_fraud'] == 0).sum():,}")
    print(f"  Null values left   : {df.isnull().sum().sum()}")
    print(f"  Amount range       : ${df['amount'].min():.2f} - ${df['amount'].max():.2f}")
    print(f"  Average amount     : ${df['amount'].mean():.2f}")
    print("=" * 50 + "\n")


def save_cleaned_data(df):
    """
    Step 7: Save cleaned data locally
    """
    print("=" * 50)
    print("STEP 6: Saving Cleaned Data")
    print("=" * 50)

    os.makedirs(PROCESSED_PATH, exist_ok=True)
    output_path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")
    df.to_csv(output_path, index=False)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Cleaned data saved: {output_path} ({size_mb:.1f} MB)")
    print("STEP 6 COMPLETE\n")
    return output_path


def run_cleaning():
    print("\n" + "=" * 50)
    print("  PHASE 2: DATA CLEANING STARTED")
    print("=" * 50 + "\n")

    # Step 1 — Load data
    df = load_data()

    # Step 2 — Remove duplicates
    df = remove_duplicates(df)

    # Step 3 — Handle missing values
    df = handle_missing_values(df)

    # Step 4 — Fix data types
    df = fix_data_types(df)

    # Step 5 — Remove invalid transactions
    df = remove_invalid_transactions(df)

    # Step 6 — Print summary
    print_cleaning_summary(df)

    # Step 7 — Save cleaned data
    output_path = save_cleaned_data(df)

    print("=" * 50)
    print("  PHASE 2 COMPLETE")
    print("=" * 50 + "\n")

    return df, output_path


if __name__ == "__main__":
    run_cleaning()