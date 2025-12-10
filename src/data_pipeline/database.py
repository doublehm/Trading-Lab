import pandas as pd
from google.cloud import bigquery
from src.data_pipeline.bigquery_client import (
    ensure_dataset_exists,
    create_table_if_not_exists,
    insert_rows_dataframe,
    get_client # exposed for direct access if needed
)
from src.config import BIGQUERY_DATASET

def init_order_book_table() -> None:
    """
    Ensure the order_book_snapshots table exists in BigQuery.
    """
    ensure_dataset_exists()
    
    schema = [
        bigquery.SchemaField("symbol", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("snapshot_time", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("side", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("price", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("volume", "NUMERIC", mode="REQUIRED"),
    ]
    
    create_table_if_not_exists("order_book_snapshots", schema)


def insert_order_book_snapshot(symbol: str, df: pd.DataFrame) -> None:
    """
    Insert a single snapshot (all price levels) into order_book_snapshots.
    df must have columns: ['side', 'price', 'volume'].
    """
    if df.empty:
        return

    snapshot_time = pd.Timestamp.utcnow()

    snapshot_df = df.copy()
    snapshot_df["symbol"] = symbol
    snapshot_df["snapshot_time"] = snapshot_time

    # Reorder/Select columns to match schema
    snapshot_df = snapshot_df[["symbol", "snapshot_time", "side", "price", "volume"]]

    insert_rows_dataframe("order_book_snapshots", snapshot_df)


def init_klines_table() -> None:
    """
    Ensure price_klines table exists in BigQuery.
    """
    ensure_dataset_exists()
    
    schema = [
        bigquery.SchemaField("symbol", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("interval", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("open_time", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("close_time", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("open", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("high", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("low", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("close", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("volume", "NUMERIC", mode="REQUIRED"),
        bigquery.SchemaField("quote_asset_volume", "NUMERIC"),
        bigquery.SchemaField("number_of_trades", "INTEGER"),
        bigquery.SchemaField("taker_buy_base", "NUMERIC"),
        bigquery.SchemaField("taker_buy_quote", "NUMERIC"),
    ]
    
    # Note: BigQuery doesn't enforce UNIQUE constraints in the same way as Postgres.
    # We might need to handle deduplication in queries or using MERGE statements if strict uniqueness is required.
    # For now, we'll just create the table.
    
    create_table_if_not_exists("price_klines", schema)


def insert_klines(symbol: str, interval: str, df: pd.DataFrame) -> None:
    """
    Insert a batch of klines into price_klines.
    """
    if df.empty:
        print("No klines to insert.")
        return

    # Add symbol + interval columns
    df = df.copy()
    df["symbol"] = symbol
    df["interval"] = interval
    
    # Ensure timestamps are datetime objects (pandas-gbq handles this well)
    # The columns should already be correct from klines_to_df, but let's be safe
    
    # Select columns to match schema
    cols = [
        "symbol", "interval", "open_time", "close_time",
        "open", "high", "low", "close", "volume",
        "quote_asset_volume", "number_of_trades",
        "taker_buy_base", "taker_buy_quote"
    ]
    
    df = df[cols]

    insert_rows_dataframe("price_klines", df)


def init_sentiment_table() -> None:
    """
    Ensure sentiment_data table exists in BigQuery.
    """
    ensure_dataset_exists()
    
    schema = [
        bigquery.SchemaField("source", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("source_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("symbol", "STRING"),
        bigquery.SchemaField("content", "STRING"),
        bigquery.SchemaField("sentiment_score", "NUMERIC"),
        bigquery.SchemaField("created_utc", "TIMESTAMP", mode="REQUIRED"),
        bigquery.SchemaField("url", "STRING"),
    ]
    
    create_table_if_not_exists("sentiment_data", schema)


def insert_sentiment_data(df: pd.DataFrame) -> None:
    """
    Insert sentiment data into BigQuery.
    """
    if df.empty:
        return

    # Ensure columns match
    required_cols = ["source", "source_id", "symbol", "content", "sentiment_score", "created_utc", "url"]
    for col in required_cols:
        if col not in df.columns:
            df[col] = None

    df = df[required_cols]

    insert_rows_dataframe("sentiment_data", df)
