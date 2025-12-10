import os
from google.cloud import bigquery
from google.api_core.exceptions import NotFound

# Configuration
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT")
DATASET_ID = os.environ.get("BIGQUERY_DATASET", "trading_lab_analytics")

if not PROJECT_ID:
    print("Error: GOOGLE_CLOUD_PROJECT environment variable is not set.")
    exit(1)

print(f"Using Project ID: {PROJECT_ID}")
print(f"Dataset ID: {DATASET_ID}")

client = bigquery.Client(project=PROJECT_ID)

def create_dataset():
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    try:
        client.get_dataset(dataset_ref)
        print(f"Dataset {dataset_ref} already exists.")
    except NotFound:
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = "US"
        dataset = client.create_dataset(dataset, timeout=30)
        print(f"Created dataset {dataset_ref}.")

if __name__ == "__main__":
    create_dataset()
    # We can also initialize tables here if we want, but the app does it on startup/usage
    # or we can import the init functions from database.py
    try:
        from src.data_pipeline.database import init_order_book_table, init_klines_table, init_sentiment_table
        print("Initializing tables...")
        init_order_book_table()
        init_klines_table()
        init_sentiment_table()
        print("Tables initialized.")
    except Exception as e:
        print(f"Warning: Could not initialize tables (maybe dependencies missing?): {e}")
