import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Ensure VADER lexicon is downloaded
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon')

class SentimentAnalyzer:
    def __init__(self):
        self.sia = SentimentIntensityAnalyzer()

    def analyze_text(self, text: str) -> float:
        """
        Analyze text and return a compound sentiment score (-1 to 1).
        """
        if not text:
            return 0.0
        
        scores = self.sia.polarity_scores(text)
        return scores['compound']

if __name__ == "__main__":
    analyzer = SentimentAnalyzer()
    print("Test Sentiment:", analyzer.analyze_text("This stock is going to the moon! 🚀"))
    print("Test Sentiment:", analyzer.analyze_text("The market is crashing, sell everything."))
