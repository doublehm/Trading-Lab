import pandas as pd
from datetime import datetime, timezone
from src.data_pipeline.database import init_sentiment_table, insert_sentiment_data, get_engine
from sqlalchemy import text

def verify_sentiment_flow():
    print("1. Initializing table...")
    init_sentiment_table()
    
    print("2. Inserting mock data...")
    mock_data = [
        {
            "source": "reddit",
            "source_id": "test_post_1",
            "symbol": "BTC",
            "content": "Bitcoin is looking bullish today! 🚀",
            "sentiment_score": 0.8,
            "created_utc": datetime.now(timezone.utc),
            "url": "http://reddit.com/test1"
        },
        {
            "source": "sec",
            "source_id": "test_filing_1",
            "symbol": "AAPL",
            "content": "8-K Filing",
            "sentiment_score": 0.0,
            "created_utc": datetime.now(timezone.utc),
            "url": "http://sec.gov/test1"
        }
    ]
    df = pd.DataFrame(mock_data)
    insert_sentiment_data(df)
    
    print("3. Querying data...")
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text("SELECT * FROM sentiment_data ORDER BY id DESC LIMIT 2"))
        rows = result.fetchall()
        
    if len(rows) >= 2:
        print("✅ Verification SUCCESS: Data inserted and retrieved correctly.")
        for row in rows:
            print(f"   - {row.source}: {row.content} (Score: {row.sentiment_score})")
    else:
        print("❌ Verification FAILED: Could not retrieve inserted data.")

if __name__ == "__main__":
    try:
        verify_sentiment_flow()
    except Exception as e:
        print(f"❌ Verification FAILED with error: {e}")
