import os
import sys
import snowflake.connector

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import (
    SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD,
    SNOWFLAKE_DATABASE, SNOWFLAKE_SCHEMA, SNOWFLAKE_WAREHOUSE
)

def get_snowflake_connection():
    """
    Create and return a Snowflake connection
    """
    conn = snowflake.connector.connect(
        account   = SNOWFLAKE_ACCOUNT,
        user      = SNOWFLAKE_USER,
        password  = SNOWFLAKE_PASSWORD,
        warehouse = SNOWFLAKE_WAREHOUSE
    )
    return conn


def setup_snowflake():
    print("=" * 50)
    print("PHASE 4: Setting Up Snowflake")
    print("=" * 50)

    conn = get_snowflake_connection()
    cur  = conn.cursor()

    try:
        # Step 1 — Create Database
        print("Creating database FRAUD_DB...")
        cur.execute("CREATE DATABASE IF NOT EXISTS FRAUD_DB")
        cur.execute("USE DATABASE FRAUD_DB")
        print("FRAUD_DB created")

        # Step 2 — Create Schema
        print("Creating schema...")
        cur.execute("CREATE SCHEMA IF NOT EXISTS FRAUD_DB.PUBLIC")
        cur.execute("USE SCHEMA PUBLIC")
        print("Schema PUBLIC created")

        # Step 3 — Use Warehouse
        cur.execute(f"USE WAREHOUSE {SNOWFLAKE_WAREHOUSE}")
        print(f"Using warehouse: {SNOWFLAKE_WAREHOUSE}")

        # Step 4 — Create raw transactions table
        print("\nCreating RAW_TRANSACTIONS table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS FRAUD_DB.PUBLIC.RAW_TRANSACTIONS (
                transaction_id   VARCHAR(100),
                transaction_time VARCHAR(50),
                amount           FLOAT,
                is_fraud         INTEGER,
                V1  FLOAT, V2  FLOAT, V3  FLOAT, V4  FLOAT,
                V5  FLOAT, V6  FLOAT, V7  FLOAT, V8  FLOAT,
                V9  FLOAT, V10 FLOAT, V11 FLOAT, V12 FLOAT,
                V13 FLOAT, V14 FLOAT, V15 FLOAT, V16 FLOAT,
                V17 FLOAT, V18 FLOAT, V19 FLOAT, V20 FLOAT,
                V21 FLOAT, V22 FLOAT, V23 FLOAT, V24 FLOAT,
                V25 FLOAT, V26 FLOAT, V27 FLOAT, V28 FLOAT
            )
        """)
        print("RAW_TRANSACTIONS table created")

        # Step 5 — Create featured transactions table
        print("Creating FEATURED_TRANSACTIONS table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS (
                transaction_id            VARCHAR(100),
                transaction_time          VARCHAR(50),
                amount                    FLOAT,
                is_fraud                  INTEGER,
                V1  FLOAT, V2  FLOAT, V3  FLOAT, V4  FLOAT,
                V5  FLOAT, V6  FLOAT, V7  FLOAT, V8  FLOAT,
                V9  FLOAT, V10 FLOAT, V11 FLOAT, V12 FLOAT,
                V13 FLOAT, V14 FLOAT, V15 FLOAT, V16 FLOAT,
                V17 FLOAT, V18 FLOAT, V19 FLOAT, V20 FLOAT,
                V21 FLOAT, V22 FLOAT, V23 FLOAT, V24 FLOAT,
                V25 FLOAT, V26 FLOAT, V27 FLOAT, V28 FLOAT,
                amount_mean               FLOAT,
                amount_std                FLOAT,
                amount_zscore             FLOAT,
                is_high_amount            INTEGER,
                amount_category           VARCHAR(20),
                hour_of_day               INTEGER,
                day_of_week               INTEGER,
                day_of_month              INTEGER,
                month                     INTEGER,
                is_night_transaction      INTEGER,
                is_weekend                INTEGER,
                transaction_count         INTEGER,
                hourly_transaction_count  INTEGER,
                daily_transaction_count   INTEGER,
                fraud_risk_score          FLOAT
            )
        """)
        print("FEATURED_TRANSACTIONS table created")

        # Step 6 — Create fraud summary table
        print("Creating FRAUD_SUMMARY table...")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS FRAUD_DB.PUBLIC.FRAUD_SUMMARY (
                summary_date        VARCHAR(20),
                total_transactions  INTEGER,
                fraud_transactions  INTEGER,
                legit_transactions  INTEGER,
                fraud_rate          FLOAT,
                avg_fraud_amount    FLOAT,
                avg_legit_amount    FLOAT,
                high_risk_count     INTEGER
            )
        """)
        print("FRAUD_SUMMARY table created")

        print("\n" + "=" * 50)
        print("SNOWFLAKE SETUP COMPLETE")
        print("=" * 50)
        print("  Database  : FRAUD_DB")
        print("  Schema    : PUBLIC")
        print("  Tables    : RAW_TRANSACTIONS")
        print("            : FEATURED_TRANSACTIONS")
        print("            : FRAUD_SUMMARY")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"ERROR during Snowflake setup: {e}")
        raise
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    setup_snowflake()