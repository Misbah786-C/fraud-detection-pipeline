import os
import sys
import boto3
from datetime import datetime, timezone
from botocore.exceptions import ClientError

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import (
    AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY,
    AWS_REGION, S3_BUCKET, S3_PREFIX
)

def upload_to_s3(local_file_path):
    print("=" * 50)
    print("STEP 3: Uploading to AWS S3")
    print("=" * 50)

    # Build S3 client
    s3 = boto3.client(
        "s3",
        region_name           = AWS_REGION,
        aws_access_key_id     = AWS_ACCESS_KEY_ID,
        aws_secret_access_key = AWS_SECRET_ACCESS_KEY
    )

    # Build partitioned S3 key
    now    = datetime.now(tz=timezone.utc)
    s3_key = (
        f"{S3_PREFIX}/"
        f"year={now.year}/"
        f"month={now.month:02d}/"
        f"day={now.day:02d}/"
        f"raw_transactions_{now.strftime('%H%M%S')}.csv"
    )

    print(f"Uploading: {local_file_path}")
    print(f"Destination: s3://{S3_BUCKET}/{s3_key}")

    try:
        s3.upload_file(
            Filename  = local_file_path,
            Bucket    = S3_BUCKET,
            Key       = s3_key,
            ExtraArgs = {"ContentType": "text/csv"}
        )
        s3_uri = f"s3://{S3_BUCKET}/{s3_key}"
        print(f"Upload successful!")
        print(f"S3 URI: {s3_uri}")
        print("STEP 3 COMPLETE\n")
        return s3_uri

    except ClientError as e:
        print(f"ERROR uploading to S3: {e}")
        raise

if __name__ == "__main__":
    upload_to_s3("data/processed/prepared_transactions.csv")