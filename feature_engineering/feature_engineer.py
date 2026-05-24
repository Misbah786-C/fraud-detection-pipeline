import os
import sys
import pandas as pd
import numpy as np

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import PROCESSED_PATH

def load_cleaned_data():
    """
    Load cleaned data from Phase 2
    """
    print("=" * 50)
    print("STEP 1: Loading Cleaned Data from Phase 2")
    print("=" * 50)

    input_path = os.path.join(PROCESSED_PATH, "cleaned_transactions.csv")

    if not os.path.exists(input_path):
        print(f"ERROR: File not found at {input_path}")
        print("Make sure Phase 2 has been run first!")
        sys.exit(1)

    df = pd.read_csv(input_path)
    print(f"Data loaded successfully!")
    print(f"Shape: {df.shape}")
    print("STEP 1 COMPLETE\n")
    return df


def create_amount_features(df):
    """
    Step 2: Create amount-based features
    Amount deviation tells us if a transaction is unusually large or small
    """
    print("=" * 50)
    print("STEP 2: Creating Amount Features")
    print("=" * 50)

    # Overall average and std of amount
    amount_mean = df["amount"].mean()
    amount_std  = df["amount"].std()

    df["amount_mean"] = round(amount_mean, 2)
    df["amount_std"]  = round(amount_std, 2)

    # Z-score — how many standard deviations away from mean
    # High z-score = unusual amount = higher fraud risk
    df["amount_zscore"] = ((df["amount"] - amount_mean) / amount_std).round(4)

    # Flag transactions where amount is more than 3 std deviations above mean
    df["is_high_amount"] = (df["amount_zscore"] > 3).astype(int)

    # Amount categories
    df["amount_category"] = pd.cut(
        df["amount"],
        bins    = [0, 10, 50, 200, 1000, float("inf")],
        labels  = ["very_low", "low", "medium", "high", "very_high"]
    ).astype(str)

    print(f"amount_mean     : ${amount_mean:.2f}")
    print(f"amount_std      : ${amount_std:.2f}")
    print(f"amount_zscore   : created")
    print(f"is_high_amount  : {df['is_high_amount'].sum():,} flagged")
    print(f"amount_category : created")
    print("STEP 2 COMPLETE\n")
    return df


def create_time_features(df):
    """
    Step 3: Create time-based features
    Fraud often happens at unusual hours
    """
    print("=" * 50)
    print("STEP 3: Creating Time-Based Features")
    print("=" * 50)

    # Convert transaction_time to datetime
    df["transaction_time"] = pd.to_datetime(df["transaction_time"], utc=True)

    # Extract time components
    df["hour_of_day"]  = df["transaction_time"].dt.hour
    df["day_of_week"]  = df["transaction_time"].dt.dayofweek  # 0=Monday, 6=Sunday
    df["day_of_month"] = df["transaction_time"].dt.day
    df["month"]        = df["transaction_time"].dt.month

    # Night transactions (12AM - 6AM) — higher fraud risk
    df["is_night_transaction"] = (
        (df["hour_of_day"] >= 0) & (df["hour_of_day"] < 6)
    ).astype(int)

    # Weekend transactions
    df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

    # Convert back to string for storage
    df["transaction_time"] = df["transaction_time"].dt.strftime("%Y-%m-%d %H:%M:%S")

    print(f"hour_of_day          : created")
    print(f"day_of_week          : created")
    print(f"is_night_transaction : {df['is_night_transaction'].sum():,} night transactions")
    print(f"is_weekend           : {df['is_weekend'].sum():,} weekend transactions")
    print("STEP 3 COMPLETE\n")
    return df


def create_velocity_features(df):
    """
    Step 4: Create transaction velocity features
    Velocity = how many transactions happening in a short time
    Sudden spike in transactions = fraud risk
    """
    print("=" * 50)
    print("STEP 4: Creating Velocity Features")
    print("=" * 50)

    # Total transaction count (running count by row number)
    df["transaction_count"] = range(1, len(df) + 1)

    # Transaction count per hour of day
    hourly_counts = df.groupby("hour_of_day")["transaction_id"].transform("count")
    df["hourly_transaction_count"] = hourly_counts

    # Transaction count per day of week
    daily_counts = df.groupby("day_of_week")["transaction_id"].transform("count")
    df["daily_transaction_count"] = daily_counts

    print(f"transaction_count         : created")
    print(f"hourly_transaction_count  : created")
    print(f"daily_transaction_count   : created")
    print("STEP 4 COMPLETE\n")
    return df


def create_fraud_risk_score(df):
    """
    Step 5: Create a combined fraud risk score
    Combines multiple features into one score
    Higher score = higher fraud risk
    """
    print("=" * 50)
    print("STEP 5: Creating Fraud Risk Score")
    print("=" * 50)

    # Risk score based on multiple features
    # Each condition adds points to the risk score
    df["fraud_risk_score"] = (
        # High amount adds 3 points
        (df["is_high_amount"] * 3) +
        # Night transaction adds 2 points
        (df["is_night_transaction"] * 2) +
        # Weekend transaction adds 1 point
        (df["is_weekend"] * 1) +
        # Very high amount category adds 2 points
        (df["amount_category"] == "very_high").astype(int) * 2
    )

    # Normalize score to 0-10 range
    max_score = df["fraud_risk_score"].max()
    if max_score > 0:
        df["fraud_risk_score"] = (
            (df["fraud_risk_score"] / max_score) * 10
        ).round(2)

    print(f"fraud_risk_score created")
    print(f"Average risk score : {df['fraud_risk_score'].mean():.2f}")
    print(f"Max risk score     : {df['fraud_risk_score'].max():.2f}")
    print(f"High risk (>5)     : {(df['fraud_risk_score'] > 5).sum():,} transactions")
    print("STEP 5 COMPLETE\n")
    return df


def print_feature_summary(df):
    """
    Print summary of all features created
    """
    print("=" * 50)
    print("FEATURE ENGINEERING SUMMARY")
    print("=" * 50)
    print(f"  Total rows          : {len(df):,}")
    print(f"  Total features      : {df.shape[1]}")
    print(f"  Fraud transactions  : {df['is_fraud'].sum():,}")
    print(f"  High amount flags   : {df['is_high_amount'].sum():,}")
    print(f"  Night transactions  : {df['is_night_transaction'].sum():,}")
    print(f"  Weekend transactions: {df['is_weekend'].sum():,}")
    print(f"  Avg fraud risk score: {df['fraud_risk_score'].mean():.2f}")
    print("\n  New features added:")
    new_features = [
        "amount_mean", "amount_std", "amount_zscore",
        "is_high_amount", "amount_category",
        "hour_of_day", "day_of_week", "day_of_month",
        "month", "is_night_transaction", "is_weekend",
        "transaction_count", "hourly_transaction_count",
        "daily_transaction_count", "fraud_risk_score"
    ]
    for f in new_features:
        print(f" {f}")
    print("=" * 50 + "\n")


def save_featured_data(df):
    """
    Step 6: Save feature-rich data locally
    """
    print("=" * 50)
    print("STEP 6: Saving Feature-Rich Data")
    print("=" * 50)

    output_path = os.path.join(PROCESSED_PATH, "featured_transactions.csv")
    df.to_csv(output_path, index=False)

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"Saved: {output_path} ({size_mb:.1f} MB)")
    print("STEP 6 COMPLETE\n")
    return output_path


def run_feature_engineering():
    print("\n" + "=" * 50)
    print("  PHASE 3: FEATURE ENGINEERING STARTED")
    print("=" * 50 + "\n")

    # Step 1 — Load cleaned data
    df = load_cleaned_data()

    # Step 2 — Amount features
    df = create_amount_features(df)

    # Step 3 — Time features
    df = create_time_features(df)

    # Step 4 — Velocity features
    df = create_velocity_features(df)

    # Step 5 — Fraud risk score
    df = create_fraud_risk_score(df)

    # Print summary
    print_feature_summary(df)

    # Step 6 — Save featured data
    output_path = save_featured_data(df)

    print("=" * 50)
    print("  PHASE 3 COMPLETE")
    print("=" * 50 + "\n")

    return df, output_path


if __name__ == "__main__":
    run_feature_engineering()