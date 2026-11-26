
import re
import html
from pathlib import Path

import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = BASE_DIR / "data" / "clean" / "youtube_comments.csv"
OUTPUT_DIR = BASE_DIR / "data" / "summaries"
CLEAN_DIR = BASE_DIR / "data" / "clean"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load comments
df = pd.read_csv(INPUT_FILE)

print("Original comments:", len(df))

# Remove missing and empty comments
df = df.dropna(subset=["comment_text"]).copy()
df["comment_text"] = df["comment_text"].astype(str)
df["comment_text"] = df["comment_text"].apply(
    lambda x: html.unescape(re.sub(r"<[^>]+>", " ", x)).strip()
)
df = df[df["comment_text"] != ""]

# Remove duplicate comment IDs
df = df.drop_duplicates(subset=["comment_id"]).copy()

print("Comments after cleaning:", len(df))

# VADER sentiment analysis
analyzer = SentimentIntensityAnalyzer()

def classify_sentiment(text):
    score = analyzer.polarity_scores(text)["compound"]

    if score >= 0.05:
        return "Positive"
    elif score <= -0.05:
        return "Negative"
    else:
        return "Neutral"

df["sentiment"] = df["comment_text"].apply(classify_sentiment)

# Export analysed comments
analysed_file = CLEAN_DIR / "youtube_comments_analysed.csv"
df.to_csv(analysed_file, index=False)

# Sentiment counts by film
sentiment_counts = (
    df.groupby(["film_id", "sentiment"])
      .size()
      .unstack(fill_value=0)
      .reset_index()
)

for sentiment in ["Positive", "Neutral", "Negative"]:
    if sentiment not in sentiment_counts.columns:
        sentiment_counts[sentiment] = 0

sentiment_counts["total_comments"] = (
    sentiment_counts["Positive"]
    + sentiment_counts["Neutral"]
    + sentiment_counts["Negative"]
)

for sentiment in ["Positive", "Neutral", "Negative"]:
    sentiment_counts[sentiment.lower() + "_pct"] = (
        sentiment_counts[sentiment]
        / sentiment_counts["total_comments"] * 100
    ).round(2)

sentiment_counts.to_csv(
    OUTPUT_DIR / "youtube_sentiment_by_film.csv",
    index=False
)

# Overall sentiment distribution
distribution = (
    df["sentiment"]
    .value_counts()
    .rename_axis("sentiment")
    .reset_index(name="comment_count")
)

distribution["percentage"] = (
    distribution["comment_count"] / len(df) * 100
).round(2)

distribution.to_csv(
    OUTPUT_DIR / "youtube_sentiment_distribution.csv",
    index=False
)

print("\nOverall sentiment distribution:")
print(distribution.to_string(index=False))

print("\nSentiment by film:")
print(sentiment_counts.to_string(index=False))

print("\nAnalysis completed successfully.")
print("Analysed comments:", analysed_file)
print("Summary files saved in:", OUTPUT_DIR)
