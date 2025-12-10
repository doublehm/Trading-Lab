import requests
import pandas as pd
from datetime import datetime
import time

class SECClient:
    def __init__(self):
        # SEC requires a User-Agent header with contact info
        self.headers = {
            "User-Agent": "TradingLab/1.0 (hossein@example.com)" 
        }
        self.base_url = "https://data.sec.gov/submissions"

    def fetch_recent_filings(self, cik: str) -> pd.DataFrame:
        """
        Fetch recent filings for a given CIK (Central Index Key).
        Example CIKs: Apple (0000320193), Tesla (0001318605).
        """
        # Pad CIK to 10 digits
        cik_padded = str(cik).zfill(10)
        url = f"{self.base_url}/CIK{cik_padded}.json"
        
        try:
            response = requests.get(url, headers=self.headers)
            if response.status_code == 429:
                print("SEC Rate Limit Exceeded. Sleeping...")
                time.sleep(1)
                return self.fetch_recent_filings(cik)
            
            response.raise_for_status()
            data = response.json()
            
            filings = data.get("filings", {}).get("recent", {})
            if not filings:
                return pd.DataFrame()

            # Convert dictionary of lists to DataFrame
            df = pd.DataFrame(filings)
            
            # Filter for relevant forms (e.g., 8-K, 10-Q, 10-K)
            relevant_forms = ["8-K", "10-Q", "10-K"]
            df = df[df["form"].isin(relevant_forms)].copy()
            
            # Add metadata
            df["cik"] = cik
            df["company_name"] = data.get("name", "Unknown")
            df["source"] = "sec"
            
            # Rename columns for consistency
            df.rename(columns={
                "filingDate": "created_utc",
                "accessionNumber": "id",
                "primaryDocument": "url_slug" # Full URL needs to be constructed
            }, inplace=True)
            
            # Construct full URL (simplified, might need adjustment based on SEC structure)
            # https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{primaryDocument}
            df["url"] = df.apply(lambda row: f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{row['id'].replace('-', '')}/{row['url_slug']}", axis=1)
            
            # Select relevant columns
            cols = ["source", "cik", "company_name", "form", "id", "created_utc", "url"]
            return df[cols].head(10) # Return top 10 recent

        except Exception as e:
            print(f"Error fetching SEC data for CIK {cik}: {e}")
            return pd.DataFrame()

if __name__ == "__main__":
    client = SECClient()
    # Test with Apple CIK
    df = client.fetch_recent_filings("320193")
    print(df.head())
