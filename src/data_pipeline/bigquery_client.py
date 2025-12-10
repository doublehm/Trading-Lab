from google.cloud import bigquery
from google.api_core.exceptions import NotFound
import pandas as pd
from src.config import GOOGLE_CLOUD_PROJECT, BIGQUERY_DATASET

_client: bigquery.Client | None = None

def get_client() -> bigquery.Client:
    global _client
    if _client is None:
        # If GOOGLE_CLOUD_PROJECT is not set, it will try to infer from environment
        _client = bigquery.Client(project=GOOGLE_CLOUD_PROJECT)
    return _client

def ensure_dataset_exists():
    client = get_client()
    dataset_id = f"{client.project}.{BIGQUERY_DATASET}"
    try:
        client.get_dataset(dataset_id)
        print(f"Dataset {dataset_id} already exists")
    except NotFound:
        dataset = bigquery.Dataset(dataset_id)
        dataset.location = "US"
        dataset = client.create_dataset(dataset, timeout=30)
        print(f"Created dataset {client.project}.{dataset.dataset_id}")

def create_table_if_not_exists(table_name: str, schema: list[bigquery.SchemaField]):
    client = get_client()
    table_id = f"{client.project}.{BIGQUERY_DATASET}.{table_name}"
    
    try:
        client.get_table(table_id)
        print(f"Table {table_id} already exists")
    except NotFound:
        table = bigquery.Table(table_id, schema=schema)
        table = client.create_table(table)
        print(f"Created table {table.project}.{table.dataset_id}.{table.table_id}")

def insert_rows_dataframe(table_name: str, df: pd.DataFrame):
    client = get_client()
    table_id = f"{client.project}.{BIGQUERY_DATASET}.{table_name}"
    
    # pandas-gbq or client.load_table_from_dataframe are options.
    # load_table_from_dataframe is generally better for batch loading.
    
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_APPEND",
    )
    
    job = client.load_table_from_dataframe(
        df, table_id, job_config=job_config
    )
    job.result()  # Wait for the job to complete.
    
    print(f"Loaded {job.output_rows} rows into {table_id}.")

def query_to_dataframe(query: str, params: list[bigquery.ScalarQueryParameter] = None) -> pd.DataFrame:
    client = get_client()
    
    job_config = bigquery.QueryJobConfig(
        query_parameters=params
    )
    
    return client.query(query, job_config=job_config).to_dataframe()
