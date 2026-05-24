import os
import zipfile
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import KAGGLE_USERNAME, KAGGLE_KEY, RAW_DATA_PATH

def download_dataset():
    print("=" * 50)
    print("STEP 1: Downloading Kaggle Dataset")
    print("=" * 50)

    # Set Kaggle credentials
    os.environ["KAGGLE_USERNAME"] = KAGGLE_USERNAME
    os.environ["KAGGLE_KEY"]      = KAGGLE_KEY

    # Create data/raw folder if not exists
    os.makedirs("data/raw", exist_ok=True)

    # Download dataset
    print("Downloading creditcardfraud dataset from Kaggle...")
    os.system("kaggle datasets download -d mlg-ulb/creditcardfraud --path data/raw/")

    # Unzip
    zip_path = "data/raw/creditcardfraud.zip"
    if os.path.exists(zip_path):
        print("Unzipping dataset...")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall("data/raw/")
        os.remove(zip_path)
        print("Zip file removed after extraction")

    # Verify
    if os.path.exists(RAW_DATA_PATH):
        size_mb = os.path.getsize(RAW_DATA_PATH) / (1024 * 1024)
        print(f"Dataset ready: {RAW_DATA_PATH} ({size_mb:.1f} MB)")
    else:
        print("ERROR: creditcard.csv not found!")

    print("STEP 1 COMPLETE\n")

if __name__ == "__main__":
    download_dataset()