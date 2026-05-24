import os
import sys
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import (
    SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD,
    SNOWFLAKE_DATABASE, SNOWFLAKE_SCHEMA, SNOWFLAKE_WAREHOUSE,
    PROCESSED_PATH
)

def get_snowflake_connection():
    conn = snowflake.connector.connect(
        account   = SNOWFLAKE_ACCOUNT,
        user      = SNOWFLAKE_USER,
        password  = SNOWFLAKE_PASSWORD,
        database  = SNOWFLAKE_DATABASE,
        schema    = SNOWFLAKE_SCHEMA,
        warehouse = SNOWFLAKE_WAREHOUSE
    )
    return conn


def load_featured_data():
    """
    Load featured transactions CSV into Snowflake
    """
    print("=" * 50)
    print("STEP 1: Loading Featured Data")
    print("=" * 50)

    input_path = os.path.join(PROCESSED_PATH, "featured_transactions.csv")

    if not os.path.exists(input_path):
        print(f"ERROR: File not found at {input_path}")
        print("Make sure Phase 3 has been run first!")
        sys.exit(1)

    df = pd.read_csv(input_path)
    print(f"Loaded: {len(df):,} rows, {df.shape[1]} columns")

    # Make column names uppercase for Snowflake
    df.columns = [col.upper() for col in df.columns]

    print("STEP 1 COMPLETE\n")
    return df


def load_to_snowflake(df):
    """
    Load dataframe into Snowflake FEATURED_TRANSACTIONS table
    """
    print("=" * 50)
    print("STEP 2: Loading Data into Snowflake")
    print("=" * 50)

    conn = get_snowflake_connection()

    try:
        # Clear existing data first
        cur = conn.cursor()
        cur.execute("TRUNCATE TABLE IF EXISTS FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS")
        print("Existing data cleared")

        # Load new data
        print(f"Loading {len(df):,} rows into FEATURED_TRANSACTIONS...")
        success, chunks, rows, output = write_pandas(
            conn       = conn,
            df         = df,
            table_name = "FEATURED_TRANSACTIONS",
            database   = SNOWFLAKE_DATABASE,
            schema     = SNOWFLAKE_SCHEMA
        )

        if success:
            print(f"Data loaded successfully!")
            print(f"Rows loaded : {rows:,}")
        else:
            print("ERROR: Data load failed!")

        print("STEP 2 COMPLETE\n")

    except Exception as e:
        print(f"ERROR loading to Snowflake: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def create_fraud_summary(df):
    """
    Create and load fraud summary statistics into Snowflake
    """
    print("=" * 50)
    print("STEP 3: Creating Fraud Summary")
    print("=" * 50)

    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")

    # Calculate summary statistics
    total      = len(df)
    fraud      = df["IS_FRAUD"].sum()
    legit      = total - fraud
    fraud_rate = round((fraud / total) * 100, 4)

    avg_fraud_amount = round(
        df[df["IS_FRAUD"] == 1]["AMOUNT"].mean(), 2
    )
    avg_legit_amount = round(
        df[df["IS_FRAUD"] == 0]["AMOUNT"].mean(), 2
    )
    high_risk = int((df["FRAUD_RISK_SCORE"] > 5).sum())

    summary_df = pd.DataFrame([{
        "SUMMARY_DATE"       : today,
        "TOTAL_TRANSACTIONS" : total,
        "FRAUD_TRANSACTIONS" : int(fraud),
        "LEGIT_TRANSACTIONS" : int(legit),
        "FRAUD_RATE"         : fraud_rate,
        "AVG_FRAUD_AMOUNT"   : avg_fraud_amount,
        "AVG_LEGIT_AMOUNT"   : avg_legit_amount,
        "HIGH_RISK_COUNT"    : high_risk
    }])

    # Load summary into Snowflake
    conn = get_snowflake_connection()
    try:
        write_pandas(
            conn       = conn,
            df         = summary_df,
            table_name = "FRAUD_SUMMARY",
            database   = SNOWFLAKE_DATABASE,
            schema     = SNOWFLAKE_SCHEMA
        )
        print(f"Summary loaded into Snowflake")
        print(f"  Total transactions : {total:,}")
        print(f"  Fraud transactions : {fraud:,}")
        print(f"  Fraud rate         : {fraud_rate}%")
        print(f"  Avg fraud amount   : ${avg_fraud_amount}")
        print(f"  Avg legit amount   : ${avg_legit_amount}")
        print(f"  High risk count    : {high_risk:,}")
        print("STEP 3 COMPLETE\n")

    except Exception as e:
        print(f"ERROR loading summary: {e}")
        raise
    finally:
        conn.close()


def verify_snowflake_load():
    """
    Verify data was loaded correctly
    """
    print("=" * 50)
    print("STEP 4: Verifying Data in Snowflake")
    print("=" * 50)

    conn = get_snowflake_connection()
    cur  = conn.cursor()

    try:
        # Check row count
        cur.execute("SELECT COUNT(*) FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS")
        count = cur.fetchone()[0]
        print(f"FEATURED_TRANSACTIONS row count : {count:,}")

        # Check fraud distribution
        cur.execute("""
            SELECT IS_FRAUD, COUNT(*) as count
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY IS_FRAUD
            ORDER BY IS_FRAUD
        """)
        results = cur.fetchall()
        for row in results:
            label = "Legitimate" if row[0] == 0 else "Fraud"
            print(f"  {label} : {row[1]:,}")

        # Check summary table
        cur.execute("SELECT * FROM FRAUD_DB.PUBLIC.FRAUD_SUMMARY")
        summary = cur.fetchone()
        print(f"\nFRAUD_SUMMARY loaded")
        print(f"  Fraud rate : {summary[4]}%")

        print("STEP 4 COMPLETE\n")

    except Exception as e:
        print(f"ERROR verifying data: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def run_snowflake_load():
    print("\n" + "=" * 50)
    print("  PHASE 4: SNOWFLAKE LOADING STARTED")
    print("=" * 50 + "\n")

    # Step 1 — Load featured data locally
    df = load_featured_data()

    # Step 2 — Load into Snowflake
    load_to_snowflake(df)

    # Step 3 — Create fraud summary
    create_fraud_summary(df)

    # Step 4 — Verify
    verify_snowflake_load()

    print("=" * 50)
    print("  PHASE 4 COMPLETE")
    print("=" * 50)
    print("  Data is now in Snowflake and ready")
    print("  for analytics and fraud detection!")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    run_snowflake_load()