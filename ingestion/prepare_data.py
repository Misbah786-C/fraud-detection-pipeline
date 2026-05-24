import os
import sys
import uuid
import pandas as pd
from datetime import datetime, timedelta, timezone

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import RAW_DATA_PATH, PROCESSED_PATH

def prepare_data():
    print("=" * 50)
    print("STEP 2: Preparing and Structuring Data")
    print("=" * 50)

    # Read raw CSV
    print(f"Reading data from {RAW_DATA_PATH}...")
    df = pd.read_csv(RAW_DATA_PATH)
    print(f"Raw data shape: {df.shape}")

    # Rename columns
    df = df.rename(columns={
        "Class":  "is_fraud",
        "Amount": "amount",
        "Time":   "seconds_elapsed"
    })

    # Add transaction_id
    print("Adding transaction IDs...")
    df["transaction_id"] = [str(uuid.uuid4()) for _ in range(len(df))]

    # Convert seconds to timestamps
    print("Converting timestamps to UTC...")
    base_time = datetime(2024, 1, 1, tzinfo=timezone.utc)
    df["transaction_time"] = df["seconds_elapsed"].apply(
        lambda s: (base_time + timedelta(seconds=float(s))).isoformat()
    )

    # Drop seconds_elapsed
    df = df.drop(columns=["seconds_elapsed"])

    # Reorder columns
    priority_cols = ["transaction_id", "transaction_time", "amount", "is_fraud"]
    other_cols    = [c for c in df.columns if c not in priority_cols]
    df            = df[priority_cols + other_cols]

    # Show summary
    print("\nData Summary:")
    print(f"  Total transactions : {len(df):,}")
    print(f"  Fraud cases        : {df['is_fraud'].sum():,}")
    print(f"  Legitimate cases   : {(df['is_fraud'] == 0).sum():,}")
    print(f"  Columns            : {df.shape[1]}")
    print(f"  Null values        : {df.isnull().sum().sum()}")

    # Save prepared CSV
    os.makedirs(PROCESSED_PATH, exist_ok=True)
    output_path = os.path.join(PROCESSED_PATH, "prepared_transactions.csv")
    df.to_csv(output_path, index=False)
    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"\nPrepared data saved: {output_path} ({size_mb:.1f} MB)")
    print("STEP 2 COMPLETE\n")

    return df, output_path

if __name__ == "__main__":
    prepare_data()