"""
Release Day Radar -- Stanford Large Movie Review Dataset (IMDb 50K) download + verification

Run this LOCALLY -- it needs outbound HTTPS access to ai.stanford.edu, which this chat's
own cloud sandbox does not have (only a short allow-list of package registries, no
general internet access).

SETUP:
    pip install pandas requests

RUN:
    python download_imdb.py

This script:
1. Downloads the real aclImdb_v1.tar.gz (~80 MB) directly from Stanford.
2. Extracts it and reads the actual .txt review files (no row count is assumed).
3. Builds data/raw/imdb_reviews_raw.csv (one row per file, unmodified text) and
   data/clean/imdb_reviews_clean.csv (lightly cleaned: HTML tags removed, whitespace
   normalised).
4. Prints and saves the ACTUAL row count and the ACTUAL positive/negative split --
   it does not assume or hardcode 25,000/25,000; it reports whatever the files contain.
5. Records the source URL, access date, and licence note in the output.

This corpus is Stanford's own, pre-existing reviews -- it is NOT about our 8 selected
films and must never be joined to boxoffice_clean.csv or presented as if it were.
"""
import re
import tarfile
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

SOURCE_URL = "https://ai.stanford.edu/~amaas/data/sentiment/aclImdb_v1.tar.gz"
LICENCE_NOTE = (
    "Maas, A.L., Daly, R.E., Pham, P.T., Huang, D., Ng, A.Y., & Potts, C. (2011). "
    "Learning Word Vectors for Sentiment Analysis. ACL 2011. "
    "Released by Stanford AI Lab for research/academic use; see the dataset page for full terms: "
    + SOURCE_URL
)

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
for d in (RAW_DIR, CLEAN_DIR):
    d.mkdir(parents=True, exist_ok=True)

ARCHIVE_PATH = RAW_DIR / "aclImdb_v1.tar.gz"
EXTRACT_DIR = RAW_DIR / "aclImdb_extracted"
RAW_CSV = RAW_DIR / "imdb_reviews_raw.csv"
CLEAN_CSV = CLEAN_DIR / "imdb_reviews_clean.csv"


def download():
    if ARCHIVE_PATH.exists():
        print(f"Archive already present at {ARCHIVE_PATH}, skipping download.")
        return
    print(f"Downloading {SOURCE_URL} ... (this is ~80 MB, may take a few minutes)")
    urllib.request.urlretrieve(SOURCE_URL, ARCHIVE_PATH)
    print(f"Downloaded to {ARCHIVE_PATH}")


def extract():
    if EXTRACT_DIR.exists() and any(EXTRACT_DIR.iterdir()):
        print(f"Already extracted at {EXTRACT_DIR}, skipping.")
        return
    print("Extracting...")
    with tarfile.open(ARCHIVE_PATH) as tf:
        tf.extractall(EXTRACT_DIR)
    print("Extraction complete.")


def load_reviews():
    rows = []
    base = EXTRACT_DIR / "aclImdb"
    for split in ("train", "test"):
        for label, sentiment in (("pos", 1), ("neg", 0)):
            folder = base / split / label
            if not folder.exists():
                continue
            for file_path in sorted(folder.glob("*.txt")):
                # filename convention: <id>_<rating>.txt
                m = re.match(r"(\d+)_(\d+)\.txt", file_path.name)
                review_id, star_rating = (m.group(1), m.group(2)) if m else (file_path.stem, None)
                text = file_path.read_text(encoding="utf-8")
                rows.append({
                    "review_id": f"{split}_{label}_{review_id}",
                    "split": split,
                    "sentiment": sentiment,
                    "star_rating": star_rating,
                    "review_text": text,
                })
    return pd.DataFrame(rows)


def clean_text(t):
    t = re.sub(r"<br\s*/?>", " ", t)   # the dataset's own line breaks are literal "<br />"
    t = re.sub(r"\s+", " ", t).strip()
    return t


def main():
    download()
    extract()
    df = load_reviews()

    actual_row_count = len(df)
    actual_pos = int((df["sentiment"] == 1).sum())
    actual_neg = int((df["sentiment"] == 0).sum())

    df.to_csv(RAW_CSV, index=False)

    clean_df = df.copy()
    clean_df["review_text"] = clean_df["review_text"].apply(clean_text)
    clean_df["source_url"] = SOURCE_URL
    clean_df["access_date"] = date.today().isoformat()
    clean_df.to_csv(CLEAN_CSV, index=False)

    print("\n==== VERIFICATION (actual, not assumed) ====")
    print(f"Total reviews: {actual_row_count}")
    print(f"Positive (sentiment=1): {actual_pos}")
    print(f"Negative (sentiment=0): {actual_neg}")
    print(f"Meets 'at least 50,000 genuine reviews' requirement: {actual_row_count >= 50000}")
    print(f"\nSource: {SOURCE_URL}")
    print(f"Licence/citation: {LICENCE_NOTE}")
    print(f"\nFiles written:\n - {RAW_CSV}\n - {CLEAN_CSV}")
    print("\nReminder: these are Stanford's own pre-existing reviews, unrelated to the 8 "
          "selected films. Do not join this file to boxoffice_clean.csv or youtube_comments.csv.")


if __name__ == "__main__":
    main()
