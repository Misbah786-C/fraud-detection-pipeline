import os
import sys
import snowflake.connector
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import (
    SNOWFLAKE_ACCOUNT, SNOWFLAKE_USER, SNOWFLAKE_PASSWORD,
    SNOWFLAKE_DATABASE, SNOWFLAKE_SCHEMA, SNOWFLAKE_WAREHOUSE
)

def get_connection():
    return snowflake.connector.connect(
        account   = SNOWFLAKE_ACCOUNT,
        user      = SNOWFLAKE_USER,
        password  = SNOWFLAKE_PASSWORD,
        database  = SNOWFLAKE_DATABASE,
        schema    = SNOWFLAKE_SCHEMA,
        warehouse = SNOWFLAKE_WAREHOUSE
    )

def run_query(conn, query, description):
    print(f"\n--- {description} ---")
    cur = conn.cursor()
    cur.execute(query)
    df = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    print(df.to_string(index=False))
    return df

def run_fraud_analysis():
    print("\n" + "=" * 50)
    print("  PHASE 6: FRAUD ANALYTICS")
    print("=" * 50)

    conn = get_connection()

    try:
        # Query 1 — Overall fraud summary
        run_query(conn, """
            SELECT
                COUNT(*)                                    AS total_transactions,
                SUM(IS_FRAUD)                               AS fraud_count,
                COUNT(*) - SUM(IS_FRAUD)                    AS legit_count,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
        """, "Overall Fraud Summary")

        # Query 2 — Average amount fraud vs legit
        run_query(conn, """
            SELECT
                IS_FRAUD,
                ROUND(AVG(AMOUNT), 2)   AS avg_amount,
                ROUND(MIN(AMOUNT), 2)   AS min_amount,
                ROUND(MAX(AMOUNT), 2)   AS max_amount
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY IS_FRAUD
            ORDER BY IS_FRAUD
        """, "Amount Analysis - Fraud vs Legitimate")

        # Query 3 — Fraud by hour of day
        run_query(conn, """
            SELECT
                HOUR_OF_DAY,
                COUNT(*)        AS total,
                SUM(IS_FRAUD)   AS fraud_count
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY HOUR_OF_DAY
            ORDER BY fraud_count DESC
            LIMIT 10
        """, "Top 10 Hours with Most Fraud")

        # Query 4 — Night transaction fraud rate
        run_query(conn, """
            SELECT
                IS_NIGHT_TRANSACTION,
                COUNT(*)                                    AS total,
                SUM(IS_FRAUD)                               AS fraud_count,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY IS_NIGHT_TRANSACTION
            ORDER BY IS_NIGHT_TRANSACTION
        """, "Night vs Day Fraud Rate")

        # Query 5 — High amount fraud
        run_query(conn, """
            SELECT
                IS_HIGH_AMOUNT,
                COUNT(*)                                    AS total,
                SUM(IS_FRAUD)                               AS fraud_count,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY IS_HIGH_AMOUNT
            ORDER BY IS_HIGH_AMOUNT
        """, "High Amount Transactions Fraud Rate")

        # Query 6 — Fraud by amount category
        run_query(conn, """
            SELECT
                AMOUNT_CATEGORY,
                COUNT(*)                                    AS total,
                SUM(IS_FRAUD)                               AS fraud_count,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY AMOUNT_CATEGORY
            ORDER BY fraud_count DESC
        """, "Fraud by Amount Category")

        # Query 7 — Weekend vs weekday fraud
        run_query(conn, """
            SELECT
                IS_WEEKEND,
                COUNT(*)                                    AS total,
                SUM(IS_FRAUD)                               AS fraud_count,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            GROUP BY IS_WEEKEND
            ORDER BY IS_WEEKEND
        """, "Weekend vs Weekday Fraud Rate")

        # Query 8 — High risk transactions
        run_query(conn, """
            SELECT
                COUNT(*)                                    AS high_risk_count,
                SUM(IS_FRAUD)                               AS fraud_in_high_risk,
                ROUND(SUM(IS_FRAUD) / COUNT(*) * 100, 4)   AS fraud_rate_pct
            FROM FRAUD_DB.PUBLIC.FEATURED_TRANSACTIONS
            WHERE FRAUD_RISK_SCORE > 5
        """, "High Risk Score Transactions (Score > 5)")

        print("\n" + "=" * 50)
        print("  PHASE 6 COMPLETE")
        print("=" * 50 + "\n")

    except Exception as e:
        print(f"ERROR: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    run_fraud_analysis()