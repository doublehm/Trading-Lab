import streamlit as st
import pandas as pd
import os
import plotly.express as px

def get_sentiment_data(symbol: str = None, limit: int = 100) -> pd.DataFrame:
    query = """
    SELECT source, source_id, symbol, content, sentiment_score, created_utc, url
    FROM `trading_lab_analytics.sentiment_data`
    """
    if symbol:
        query += f" WHERE symbol = '{symbol}'"
    
    query += f" ORDER BY created_utc DESC LIMIT {limit}"
    
    # Use pandas-gbq to read from BigQuery
    df = pd.read_gbq(query, project_id=st.secrets.get("GOOGLE_CLOUD_PROJECT") or os.getenv("GOOGLE_CLOUD_PROJECT"))
    return df

def render_sentiment_section(symbol: str):
    st.markdown(f"### Sentiment Analysis for {symbol}")
    
    # Refresh button
    if st.button("Refresh Data"):
        st.rerun()

    # Fetch data
    # Note: symbol filtering might be loose if we don't have good entity extraction
    # For now, we show all data or filter if symbol matches
    df = get_sentiment_data(symbol=symbol)
    
    if df.empty:
        st.info("No sentiment data found. Run the Sentiment ETL job.")
        return

    # Metrics
    avg_sentiment = df["sentiment_score"].mean()
    st.metric("Average Sentiment Score", f"{avg_sentiment:.2f}")

    # Chart
    fig = px.scatter(
        df, 
        x="created_utc", 
        y="sentiment_score", 
        color="source",
        hover_data=["content"],
        title="Sentiment Over Time"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Data Table
    st.subheader("Recent Mentions")
    st.dataframe(
        df[["created_utc", "source", "sentiment_score", "content", "url"]],
        use_container_width=True
    )
