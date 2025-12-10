import os
from dotenv import load_dotenv

# Load .env for local development (has no effect on Render unless you add one there)
load_dotenv()

# --- Google Cloud configuration ---

GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")
BIGQUERY_DATASET = os.getenv("BIGQUERY_DATASET", "trading_lab_analytics")

# --- App configuration ---

# Default symbols to play with
DEFAULT_SYMBOLS = ["BTCUSDT", "ETHUSDT", "AAPL", "SPY"]

# Binance base URL
BINANCE_BASE_URL = "https://api.binance.com"

