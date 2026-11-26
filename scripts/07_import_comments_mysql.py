
from pathlib import Path
import pandas as pd
import mysql.connector

from datetime import datetime
from getpass import getpass

BASE = Path(__file__).resolve().parents[1]
CSV_FILE = BASE / "data" / "mysql_import" / "youtube_comments.csv"

# Read CSV using UTF-8
df = pd.read_csv(CSV_FILE, encoding="utf-8-sig")

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter your MySQL root password: "),
    database="release_day_radar"
)

cursor = conn.cursor()

# Insert comments
sql = """
INSERT INTO youtube_comments
(comment_id, video_id, film_id, comment_text,
 published_at, like_count, reply_count, sentiment)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""

rows = []

for _, row in df.iterrows():
    rows.append((
        str(row["comment_id"]),
        str(row["video_id"]),
        str(row["film_id"]),
        str(row["comment_text"]) if pd.notna(row["comment_text"]) else None,
        pd.to_datetime(row["published_at"], utc=True).tz_convert(None).to_pydatetime()
        if pd.notna(row["published_at"]) else None,
        int(row["like_count"]) if pd.notna(row["like_count"]) else 0,
        int(row["reply_count"]) if pd.notna(row["reply_count"]) else 0,
        str(row["sentiment"])
    ))

cursor.executemany(sql, rows)
conn.commit()

print("Comments imported:", cursor.rowcount)

cursor.execute("SELECT COUNT(*) FROM youtube_comments")
print("Total comments in MySQL:", cursor.fetchone()[0])

cursor.close()
conn.close()
