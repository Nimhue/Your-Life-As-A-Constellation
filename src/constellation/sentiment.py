from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def get_sentiment(text: str):
    """
    Analyzes the text and returns Positive, Negative, or Neutral.
    """
    scores = analyzer.polarity_scores(text)
    compound_score = scores["compound"]

    if compound_score >= 0.15:
        return "Positive"
    elif compound_score <= -0.15:
        return "Negative"
    else:
        return "Neutral"