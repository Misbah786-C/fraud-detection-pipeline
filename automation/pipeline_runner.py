import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ingestion.download_dataset                import download_dataset
from ingestion.prepare_data                    import prepare_data
from ingestion.upload_to_s3                    import upload_to_s3
from cleaning.clean_transform                  import run_cleaning
from cleaning.upload_cleaned_to_s3             import upload_cleaned_to_s3
from feature_engineering.feature_engineer      import run_feature_engineering
from feature_engineering.upload_featured_to_s3 import upload_featured_to_s3
from snowflake_load.setup_snowflake            import setup_snowflake
from snowflake_load.load_to_snowflake          import run_snowflake_load
from analytics.fraud_analysis                  import run_fraud_analysis

def run_full_pipeline():
    print("\n" + "=" * 50)
    print("  FRAUD DETECTION PIPELINE — FULL RUN")
    print("=" * 50 + "\n")

    # Phase 1
    print("===== PHASE 1: INGESTION =====")
    download_dataset()
    df, prepared_file = prepare_data()
    upload_to_s3(prepared_file)

    # Phase 2
    print("===== PHASE 2: CLEANING =====")
    df, cleaned_file = run_cleaning()
    upload_cleaned_to_s3(cleaned_file)

    # Phase 3
    print("===== PHASE 3: FEATURE ENGINEERING =====")
    df, featured_file = run_feature_engineering()
    upload_featured_to_s3(featured_file)

    # Phase 4
    print("===== PHASE 4: SNOWFLAKE LOAD =====")
    setup_snowflake()
    run_snowflake_load()

    # Phase 6
    print("===== PHASE 6: FRAUD ANALYTICS =====")
    run_fraud_analysis()

    print("\n" + "=" * 50)
    print("  FULL PIPELINE COMPLETE")
    print("=" * 50 + "\n")

if __name__ == "__main__":
    run_full_pipeline()