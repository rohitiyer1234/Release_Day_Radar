"""
Release Day Radar -- YouTube Data API v3 collection
Run this LOCALLY on your own machine (PowerShell / Windows), not in a cloud sandbox --
it needs outbound HTTPS access to googleapis.com, which this chat's own sandbox does not
have, and it needs YOUR API key, which only your machine's environment variable holds.

SETUP (PowerShell), one time:
    pip install google-api-python-client pandas

SET THE KEY FOR THE CURRENT POWERSHELL SESSION (not saved to disk, not printed):
    $env:YOUTUBE_API_KEY = "paste-your-key-here-only-in-your-own-terminal"

RUN:
    python collect_youtube.py --test        # verifies the API connection on ONE film (Chhaava) only
    python collect_youtube.py                # full collection, all 8 films

The script NEVER prints, logs, or writes the key anywhere. It reads it once via
os.getenv("YOUTUBE_API_KEY") and raises immediately if it is missing.

WHAT THIS SCRIPT DOES NOT DO:
- It does not retry quota-exceeded or server errors in a loop. One retry with backoff for
  transient 5xx errors, then it logs the failure and moves on -- it will not silently burn
  your daily quota.
- It does not invent a trailer, a video ID, a statistic or a comment if the API does not
  return one. Every row in the output traces back to a real API response captured in
  data/raw/youtube_video_responses.json and data/raw/youtube_comment_responses.json.
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    sys.exit(
        "Missing dependency. Run:\n    pip install google-api-python-client pandas"
    )

import pandas as pd

# ---------------------------------------------------------------------------
# Paths (relative to this script -- works from any machine/folder)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = SCRIPT_DIR.parent
RAW_DIR = ROOT / "data" / "raw"
CLEAN_DIR = ROOT / "data" / "clean"
SUMMARY_DIR = ROOT / "data" / "summaries"
for d in (RAW_DIR, CLEAN_DIR, SUMMARY_DIR):
    d.mkdir(parents=True, exist_ok=True)

VIDEO_RAW_PATH = RAW_DIR / "youtube_video_responses.json"
COMMENT_RAW_PATH = RAW_DIR / "youtube_comment_responses.json"
TRAILERS_CSV = CLEAN_DIR / "youtube_trailers.csv"
COMMENTS_CSV = CLEAN_DIR / "youtube_comments.csv"
COMMENTS_JSON = CLEAN_DIR / "youtube_comments.json"
SUMMARY_CSV = SUMMARY_DIR / "youtube_collection_summary.csv"

# ---------------------------------------------------------------------------
# Eight films, with the film_id used to join to boxoffice_clean.csv
# ---------------------------------------------------------------------------
FILMS = [
    {"film_id": "F01", "title": "Chhaava", "search_query": "Chhaava official trailer"},
    {"film_id": "F02", "title": "Sky Force", "search_query": "Sky Force official trailer"},
    {"film_id": "F03", "title": "Sikandar", "search_query": "Sikandar official trailer Salman Khan"},
    {"film_id": "F04", "title": "Jaat", "search_query": "Jaat official trailer"},
    {"film_id": "F05", "title": "Kesari Chapter 2", "search_query": "Kesari Chapter 2 official trailer"},
    {"film_id": "F06", "title": "Housefull 5", "search_query": "Housefull 5 official trailer"},
    {"film_id": "F07", "title": "Sitaare Zameen Par", "search_query": "Sitaare Zameen Par official trailer"},
    {"film_id": "F08", "title": "Saiyaara", "search_query": "Saiyaara official trailer"},
]

TOTAL_COMMENT_TARGET = 10000
PER_FILM_COMMENT_TARGET = TOTAL_COMMENT_TARGET // len(FILMS)  # ~1250/film, a target not a quota

# Words that disqualify a search result from being "the official trailer"
DISQUALIFY_WORDS = ["song", "teaser", "lyrical", "reaction", "spoof", "parody", "review",
                     "explained", "fan made", "fan-made", "cover"]
REQUIRE_WORDS = ["trailer"]


def get_service():
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        sys.exit(
            "YOUTUBE_API_KEY is not set in this session.\n"
            'Set it first:  $env:YOUTUBE_API_KEY = "your-key"\n'
            "Then re-run this script in the SAME PowerShell window."
        )
    return build("youtube", "v3", developerKey=api_key)


def api_call(fn, **kwargs):
    """One retry with backoff for transient errors only; no retry on quota/permission errors."""
    try:
        return fn(**kwargs).execute()
    except HttpError as e:
        reason = ""
        try:
            reason = json.loads(e.content).get("error", {}).get("errors", [{}])[0].get("reason", "")
        except Exception:
            pass
        if reason in ("quotaExceeded", "dailyLimitExceeded"):
            raise  # do not retry quota errors -- surface immediately
        if e.resp.status >= 500:
            time.sleep(2)
            return fn(**kwargs).execute()
        raise


def find_official_trailer(youtube, film, raw_log):
    """search.list to find candidates, then apply title/duration checks to pick the trailer."""
    resp = api_call(
        youtube.search().list,
        q=film["search_query"],
        part="snippet",
        type="video",
        maxResults=10,
        relevanceLanguage="hi",
        order="relevance",
    )
    raw_log.append({"call": "search.list", "film_id": film["film_id"], "query": film["search_query"], "response": resp})

    candidates = resp.get("items", [])
    if not candidates:
        return None, "no_search_results"

    video_ids = [c["id"]["videoId"] for c in candidates]
    details = api_call(
        youtube.videos().list,
        id=",".join(video_ids),
        part="snippet,statistics,contentDetails",
    )
    raw_log.append({"call": "videos.list (candidates)", "film_id": film["film_id"], "video_ids": video_ids, "response": details})

    def iso8601_duration_to_seconds(d):
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
        if not m:
            return 0
        h, mi, s = (int(x) if x else 0 for x in m.groups())
        return h * 3600 + mi * 60 + s

    best = None
    for item in details.get("items", []):
        title_lower = item["snippet"]["title"].lower()
        if any(w in title_lower for w in DISQUALIFY_WORDS):
            continue
        if not any(w in title_lower for w in REQUIRE_WORDS):
            continue
        duration_s = iso8601_duration_to_seconds(item.get("contentDetails", {}).get("duration"))
        if not (30 <= duration_s <= 300):  # official trailers are typically 0:30-5:00
            continue
        best = item
        break  # first match in relevance order that passes the filters

    if best is None:
        return None, "no_candidate_passed_filters"
    return best, None


def collect_comments(youtube, film_id, video_id, limit, raw_log):
    comments = []
    page_token = None
    status = "ok"
    while len(comments) < limit:
        try:
            resp = api_call(
                youtube.commentThreads().list,
                videoId=video_id,
                part="snippet",
                maxResults=100,
                pageToken=page_token,
                textFormat="plainText",
                order="relevance",
            )
        except HttpError as e:
            try:
                reason = json.loads(e.content).get("error", {}).get("errors", [{}])[0].get("reason", "")
            except Exception:
                reason = str(e)
            if reason == "commentsDisabled":
                status = "comments_disabled"
            elif reason in ("quotaExceeded", "dailyLimitExceeded"):
                status = "quota_exceeded"
            else:
                status = f"error:{reason}"
            break

        raw_log.append({"call": "commentThreads.list", "film_id": film_id, "video_id": video_id,
                         "page_token": page_token, "response": resp})

        for item in resp.get("items", []):
            top = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "film_id": film_id,
                "video_id": video_id,
                "comment_id": item["snippet"]["topLevelComment"]["id"],
                "comment_text": top["textDisplay"],
                "published_at": top["publishedAt"],
                "like_count": top.get("likeCount", 0),
                "reply_count": item["snippet"].get("totalReplyCount", 0),
            })
            if len(comments) >= limit:
                break

        page_token = resp.get("nextPageToken")
        if not page_token:
            break

    return comments, status


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Test API connection on Chhaava only")
    args = parser.parse_args()

    youtube = get_service()
    films_to_run = FILMS[:1] if args.test else FILMS

    video_raw_log = []
    comment_raw_log = []
    trailer_rows = []
    all_comments = []
    summary_rows = []
    retrieved_at = datetime.now(timezone.utc).isoformat()

    for film in films_to_run:
        print(f"[{film['film_id']}] {film['title']}: searching for official trailer...")
        video, error = find_official_trailer(youtube, film, video_raw_log)

        if video is None:
            print(f"  -> NOT FOUND ({error}). Skipping statistics/comments for this film.")
            summary_rows.append({
                "film_id": film["film_id"], "film_title": film["title"],
                "trailer_found": False, "video_id": None, "view_count": None,
                "comments_collected": 0, "comment_status": "no_trailer_found", "error": error,
            })
            continue

        snippet = video["snippet"]
        stats = video.get("statistics", {})
        video_id = video["id"]
        published_at = snippet["publishedAt"]
        age_days = (datetime.now(timezone.utc) - datetime.fromisoformat(published_at.replace("Z", "+00:00"))).days
        view_count = int(stats.get("viewCount", 0))
        like_count = int(stats.get("likeCount", 0)) if "likeCount" in stats else None
        comment_count = int(stats.get("commentCount", 0)) if "commentCount" in stats else None

        trailer_rows.append({
            "film_id": film["film_id"],
            "film_title": film["title"],
            "video_id": video_id,
            "video_title": snippet["title"],
            "channel_title": snippet["channelTitle"],
            "channel_id": snippet["channelId"],
            "published_at": published_at,
            "video_url": f"https://www.youtube.com/watch?v={video_id}",
            "view_count": view_count,
            "like_count": like_count,
            "comment_count": comment_count,
            "retrieved_at": retrieved_at,
            "video_age_days": age_days,
            "views_per_day": round(view_count / max(age_days, 1), 2),
            "likes_per_1000_views": round((like_count or 0) / view_count * 1000, 3) if view_count else None,
            "comments_per_1000_views": round((comment_count or 0) / view_count * 1000, 3) if view_count else None,
        })
        print(f"  -> {snippet['title']} ({video_id}), {view_count:,} views")

        print(f"  collecting up to {PER_FILM_COMMENT_TARGET} comments...")
        comments, status = collect_comments(youtube, film["film_id"], video_id, PER_FILM_COMMENT_TARGET, comment_raw_log)
        all_comments.extend(comments)
        print(f"  -> {len(comments)} comments collected (status: {status})")

        summary_rows.append({
            "film_id": film["film_id"], "film_title": film["title"],
            "trailer_found": True, "video_id": video_id, "view_count": view_count,
            "comments_collected": len(comments), "comment_status": status, "error": None,
        })

        if status == "quota_exceeded":
            print("Quota exceeded -- stopping collection here. Already-collected films are saved below.")
            break

    # ---- save raw responses (full traceability) ----
    with open(VIDEO_RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(video_raw_log, f, indent=2)
    with open(COMMENT_RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(comment_raw_log, f, indent=2)

    # ---- clean trailer CSV ----
    if trailer_rows:
        pd.DataFrame(trailer_rows).to_csv(TRAILERS_CSV, index=False)

    # ---- clean comments CSV/JSON (no author names/profile URLs by design -- never collected) ----
    if all_comments:
        comments_df = pd.DataFrame(all_comments)
        comments_df.to_csv(COMMENTS_CSV, index=False)
        comments_df.to_json(COMMENTS_JSON, orient="records", indent=2)

    pd.DataFrame(summary_rows).to_csv(SUMMARY_CSV, index=False)

    print("\n==== COLLECTION SUMMARY ====")
    print(pd.DataFrame(summary_rows).to_string(index=False))
    print(f"\nTotal comments collected: {len(all_comments)}")
    print(f"Files written:\n - {VIDEO_RAW_PATH}\n - {COMMENT_RAW_PATH}\n - {TRAILERS_CSV}\n - {COMMENTS_CSV}\n - {COMMENTS_JSON}\n - {SUMMARY_CSV}")


if __name__ == "__main__":
    main()
