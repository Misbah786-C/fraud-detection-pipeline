import sys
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

def run_phase1():
    print("\n===== PHASE 1: INGESTION =====\n")
    download_dataset()
    df, prepared_file = prepare_data()
    s3_uri = upload_to_s3(prepared_file)
    print(f"Rows : {len(df):,} | S3 : {s3_uri}\n")

def run_phase2():
    print("\n===== PHASE 2: CLEANING =====\n")
    df, cleaned_file = run_cleaning()
    s3_uri = upload_cleaned_to_s3(cleaned_file)
    print(f"Rows : {len(df):,} | S3 : {s3_uri}\n")

def run_phase3():
    print("\n===== PHASE 3: FEATURE ENGINEERING =====\n")
    df, featured_file = run_feature_engineering()
    s3_uri = upload_featured_to_s3(featured_file)
    print(f"Rows : {len(df):,} | S3 : {s3_uri}\n")

def run_phase4():
    print("\n===== PHASE 4: SNOWFLAKE =====\n")
    setup_snowflake()
    run_snowflake_load()

def run_phase6():
    print("\n===== PHASE 6: ANALYTICS =====\n")
    run_fraud_analysis()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        phase = sys.argv[1]
        if phase == "1":
            run_phase1()
        elif phase == "2":
            run_phase2()
        elif phase == "3":
            run_phase3()
        elif phase == "4":
            run_phase4()
        elif phase == "6":
            run_phase6()
        else:
            print(f"Unknown phase: {phase}")
    else:
        run_phase1()
        run_phase2()
        run_phase3()
        run_phase4()
        run_phase6()