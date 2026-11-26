
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
CLEAN = BASE / "data" / "clean"
SUMMARY = BASE / "data" / "summaries"
OUT = BASE / "data" / "mysql_import"

OUT.mkdir(parents=True, exist_ok=True)

# Films
films = pd.read_csv(CLEAN / "boxoffice_clean.csv")

films = films[
    [
        "film_id", "title", "release_date", "studio",
        "day1_cr", "day2_cr", "day3_cr",
        "day1to3_total_cr", "net_or_gross", "measurement_type"
    ]
]

films.to_csv(OUT / "films.csv", index=False)

# Trailers
trailers = pd.read_csv(CLEAN / "youtube_trailers.csv")

trailers = trailers[
    [
        "video_id", "film_id", "video_title", "channel_title",
        "published_at", "view_count", "like_count", "comment_count",
        "views_per_day", "likes_per_1000_views"
    ]
]

trailers.to_csv(OUT / "trailers.csv", index=False)

# Comments
comments = pd.read_csv(CLEAN / "youtube_comments_analysed.csv")

comments = comments[
    [
        "comment_id", "video_id", "film_id", "comment_text",
        "published_at", "like_count", "reply_count", "sentiment"
    ]
]

comments.to_csv(
    OUT / "youtube_comments.csv",
    index=False,
    encoding="utf-8-sig"
)

print("MySQL import files prepared.")

for filename in ["films.csv", "trailers.csv", "youtube_comments.csv"]:
    df = pd.read_csv(OUT / filename)
    print(filename, ":", len(df), "rows")

print("Files saved in:", OUT)
