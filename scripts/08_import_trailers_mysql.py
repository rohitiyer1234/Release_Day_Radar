
from pathlib import Path
import pandas as pd
import mysql.connector
from getpass import getpass

BASE = Path(__file__).resolve().parents[1]
CSV_FILE = BASE / "data" / "mysql_import" / "trailers.csv"

df = pd.read_csv(CSV_FILE, encoding="utf-8-sig")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("MySQL root password: "),
    database="release_day_radar"
)

cursor = conn.cursor()

sql = """
INSERT INTO trailers (
    video_id, film_id, video_title, channel_title,
    published_at, view_count, like_count, comment_count,
    views_per_day, likes_per_1000_views
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

rows = []

for _, r in df.iterrows():
    published = (
        pd.to_datetime(r["published_at"], utc=True)
        .tz_convert(None).to_pydatetime()
        if pd.notna(r["published_at"]) else None
    )

    rows.append((
        str(r["video_id"]),
        str(r["film_id"]),
        str(r["video_title"]),
        str(r["channel_title"]),
        published,
        int(r["view_count"]),
        int(r["like_count"]),
        int(r["comment_count"]),
        float(r["views_per_day"]),
        float(r["likes_per_1000_views"])
    ))

cursor.executemany(sql, rows)
conn.commit()

cursor.execute("SELECT COUNT(*) FROM trailers")
print("Trailers in MySQL:", cursor.fetchone()[0])

cursor.close()
conn.close()
