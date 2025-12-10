import pandas as pd
from google.cloud import bigquery
from src.data_pipeline.bigquery_client import query_to_dataframe
from src.config import BIGQUERY_DATASET

def load_recent_klines_from_db(
    symbol: str,
    interval: str = "1m",
    lookback_minutes: int = 60,  # kept for signature compatibility; not used
) -> pd.DataFrame:
    """
    Load recent OHLCV data from price_klines for a given symbol/interval.
    DEBUG VERSION: ignore time filter and just fetch the last 500 rows.
    """
    
    query = f"""
        SELECT
            open_time,
            close_time,
            open,
            high,
            low,
            close,
            volume,
            quote_asset_volume,
            number_of_trades,
            taker_buy_base,
            taker_buy_quote
        FROM `{BIGQUERY_DATASET}.price_klines`
        WHERE symbol = @symbol
          AND interval = @interval
        ORDER BY open_time DESC
        LIMIT 500
    """

    params = [
        bigquery.ScalarQueryParameter("symbol", "STRING", symbol),
        bigquery.ScalarQueryParameter("interval", "STRING", interval),
    ]

    df = query_to_dataframe(query, params=params)

    # sort oldest → newest for plotting
    df = df.sort_values("open_time").reset_index(drop=True)
    print(f"[DEBUG] Loaded {len(df)} rows from price_klines for {symbol} @ {interval}")
    return df
