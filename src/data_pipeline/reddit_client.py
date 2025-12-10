import os
import praw
import pandas as pd
from datetime import datetime, timezone

class RedditClient:
    def __init__(self):
        self.client_id = os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.user_agent = os.getenv("REDDIT_USER_AGENT", "trading-lab-bot/0.1")
        
        if not self.client_id or not self.client_secret:
            print("Warning: REDDIT_CLIENT_ID or REDDIT_CLIENT_SECRET not set.")
            self.reddit = None
        else:
            self.reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent
            )

    def fetch_posts(self, subreddits: list[str] = ["wallstreetbets", "investing", "stocks"], limit: int = 50) -> pd.DataFrame:
        """
        Fetch hot posts from specified subreddits.
        """
        if not self.reddit:
            print("Reddit client not initialized.")
            return pd.DataFrame()

        posts_data = []
        for sub in subreddits:
            try:
                subreddit = self.reddit.subreddit(sub)
                # Fetch hot posts
                for post in subreddit.hot(limit=limit):
                    posts_data.append({
                        "source": "reddit",
                        "subreddit": sub,
                        "id": post.id,
                        "title": post.title,
                        "content": post.selftext,
                        "created_utc": datetime.fromtimestamp(post.created_utc, tz=timezone.utc),
                        "score": post.score,
                        "num_comments": post.num_comments,
                        "url": post.url
                    })
            except Exception as e:
                print(f"Error fetching from r/{sub}: {e}")

        df = pd.DataFrame(posts_data)
        return df

if __name__ == "__main__":
    # Simple test
    client = RedditClient()
    if client.reddit:
        df = client.fetch_posts(limit=5)
        print(df.head())
    else:
        print("Skipping Reddit test (no credentials).")
