
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
CLEAN_DIR = DATA_DIR / "clean"
SUMMARY_DIR = DATA_DIR / "summaries"

# Load the three datasets
boxoffice = pd.read_csv(CLEAN_DIR / "boxoffice_clean.csv")
trailers = pd.read_csv(CLEAN_DIR / "youtube_trailers.csv")
sentiment = pd.read_csv(SUMMARY_DIR / "youtube_sentiment_by_film.csv")

# Keep only the useful trailer columns for the master dataset
trailer_columns = [
    "film_id",
    "video_id",
    "channel_title",
    "published_at",
    "video_url",
    "view_count",
    "like_count",
    "comment_count",
    "video_age_days",
    "views_per_day",
    "likes_per_1000_views",
    "comments_per_1000_views"
]

trailers = trailers[trailer_columns]

# Check film IDs before merging
assert boxoffice["film_id"].is_unique
assert trailers["film_id"].is_unique
assert sentiment["film_id"].is_unique

# Merge datasets using film_id
master = boxoffice.merge(
    trailers,
    on="film_id",
    how="inner",
    validate="one_to_one"
)

master = master.merge(
    sentiment,
    on="film_id",
    how="inner",
    validate="one_to_one"
)

# Sort by opening three-day collection
master = master.sort_values(
    "day1to3_total_cr",
    ascending=False
)

# Export integrated dataset
output_file = CLEAN_DIR / "film_master_dataset.csv"
master.to_csv(output_file, index=False)

print("Integration completed successfully.")
print("Master dataset shape:", master.shape)
print("\nFilms included:", master["film_id"].nunique())
print("\nSelected columns:")
print(
    master[
        [
            "title",
            "day1to3_total_cr",
            "view_count",
            "positive_pct",
            "negative_pct"
        ]
    ].to_string(index=False)
)

print("\nSaved to:", output_file)
