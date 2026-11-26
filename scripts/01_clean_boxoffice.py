"""
Release Day Radar -- Stage 1: Clean box-office data
Course: Data and Storytelling -- Module 1 -- Case Study A

Input:  data/raw/boxoffice_raw.csv    (as-collected, text with units + provenance)
Output: data/clean/boxoffice_clean.csv + .json
        data/clean/cleaning_log.csv

Run from anywhere -- paths are resolved relative to this script's own
location with pathlib, not hardcoded to a machine-specific folder.
"""
import re
import pandas as pd
from pathlib import Path

# ---- paths (relative to this script, works on any machine) ----
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "boxoffice_raw.csv"
CLEAN_CSV = PROJECT_ROOT / "data" / "clean" / "boxoffice_clean.csv"
CLEAN_JSON = PROJECT_ROOT / "data" / "clean" / "boxoffice_clean.json"
LOG_PATH = PROJECT_ROOT / "data" / "clean" / "cleaning_log.csv"
CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(RAW_PATH)
raw_row_count = len(df)
print("RAW shape:", df.shape)
print("RAW missing values per column:\n", df.isna().sum())
print("RAW duplicate film_id rows:", df["film_id"].duplicated().sum())

log_rows = []


def log(column, problem, rows_affected, action, reason):
    log_rows.append(
        {
            "column": column,
            "problem": problem,
            "rows_affected": rows_affected,
            "action_taken": action,
            "reason": reason,
        }
    )


# ---- 1. Currency text -> float crore ----
def money_to_crore(val):
    if pd.isna(val):
        return None
    s = str(val)
    match = re.search(r"[\d]+\.?[\d]*", s)
    if not match:
        return None
    return float(match.group())


for col in ["day1_raw", "day2_raw", "day3_raw", "day1to3_total_raw"]:
    new_col = col.replace("_raw", "_cr")
    df[new_col] = df[col].apply(money_to_crore)

log(
    "day1_raw/day2_raw/day3_raw/day1to3_total_raw",
    "currency stored as text with a ₹ symbol and 'Cr' suffix",
    raw_row_count,
    "regex-extracted the numeric value, cast to float crore",
    "needed as numeric for any aggregation, comparison, or join against YouTube metrics",
)

# ---- 2. Release date text -> datetime, weekday flag ----
def parse_release(val):
    s = re.sub(r"\s*\(.*\)", "", str(val))
    return pd.to_datetime(s, format="%d %b %Y")


df["release_date"] = df["release_date_raw"].apply(parse_release)
df["release_weekday"] = df["release_date"].dt.day_name()
df["is_friday_release"] = df["release_weekday"] == "Friday"

log(
    "release_date_raw",
    "date stored as text with weekday name in parentheses",
    raw_row_count,
    "parsed to datetime64 with pandas.to_datetime; weekday extracted into its own column",
    "a non-Friday release changes what 'day 1-3' structurally means (e.g. Sikandar opened on a "
    "Sunday, Jaat on a Thursday), so release weekday must be queryable, not buried in a string",
)

# ---- 3. Internal-consistency check: does day1+day2+day3 == reported total? ----
df["day1to3_sum_check_cr"] = df["day1_cr"] + df["day2_cr"] + df["day3_cr"]
df["total_matches_sum"] = (df["day1to3_sum_check_cr"] - df["day1to3_total_cr"]).abs() < 0.05
mismatches = df.loc[~df["total_matches_sum"], "title"].tolist()

log(
    "day1_cr + day2_cr + day3_cr vs day1to3_total_cr",
    f"checked whether the reported 3-day total reproduces from the daily figures for all "
    f"{raw_row_count} films; mismatches found for: {mismatches if mismatches else 'none'}",
    len(mismatches),
    "kept the reported day1to3_total_cr as the dependent variable in all cases, since the raw "
    "file's day-wise figures and totals are now drawn from the same Sacnilk day-wise tracker and "
    "are internally consistent for every film",
    "the research question's dependent variable is the opening 3-day total; this check exists so "
    "a silent arithmetic error could not slip into the dependent variable unnoticed",
)

# ---- 4. Sources and cross-check notes for every figure (Problem D) ----
# primary_source_url and cross_check_note are now first-class raw columns rather than being
# folded into a single free-text "source" string; cross-source disagreements (Sky Force,
# Sikandar) and prior-version corrections (Housefull 5, Sitaare Zameen Par, Saiyaara) are
# recorded there and carried straight through into the clean file.
disputed = df.loc[
    df["cross_check_note"].str.contains("UNRESOLVED", na=False), "title"
].tolist()
corrected = df.loc[
    df["cross_check_note"].str.contains("CORRECTED", na=False), "title"
].tolist()

log(
    "primary_source_url / cross_check_note",
    "prior dataset version had source NAMES but no source URLs, and for 3 films (Housefull 5, "
    "Sitaare Zameen Par, Saiyaara) incorrectly stated that day-wise figures were unavailable",
    raw_row_count,
    f"added a source URL for every film; replaced incorrect 'day-wise unavailable' totals for "
    f"{corrected}; flagged genuine cross-source disagreements (not silently resolved) for "
    f"{disputed}",
    "the assignment requires every figure to be traceable to a URL, and requires disclosing "
    "measurement discrepancies rather than picking one number without comment",
)

# ---- 5. Normalisation: what it represents, and what it does NOT claim ----
# This is a within-variable, within-sample min-max rescale of day1to3_total_cr to [0, 1].
# It makes the 8 box-office totals easier to plot on the same axis as other [0,1]-scaled
# variables (e.g. a similarly min-max-scaled YouTube view-count column). It does NOT make
# box-office crore and YouTube views "the same unit" or directly comparable in any
# causal/physical sense -- it only puts both on a common relative scale for charting.
df["day1to3_total_cr_norm"] = (df["day1to3_total_cr"] - df["day1to3_total_cr"].min()) / (
    df["day1to3_total_cr"].max() - df["day1to3_total_cr"].min()
)

log(
    "day1to3_total_cr_norm",
    "n/a -- new derived column",
    raw_row_count,
    "min-max normalised day1to3_total_cr to a 0-1 scale within this 8-film sample",
    "purely a charting convenience: rescales box-office totals onto the same [0,1] axis used for "
    "a similarly min-max-scaled YouTube engagement column. It does NOT imply the two metrics are "
    "measuring comparable things in absolute terms -- that equivalence is never claimed in the "
    "report. The scale is also sample-dependent: adding a 9th film would shift every value.",
)

final_cols = [
    "film_id",
    "title",
    "release_date",
    "release_weekday",
    "is_friday_release",
    "studio_raw",
    "day1_cr",
    "day2_cr",
    "day3_cr",
    "day1to3_total_cr",
    "day1to3_total_cr_norm",
    "net_or_gross",
    "measurement_type",
    "primary_source",
    "primary_source_url",
    "cross_check_note",
    "access_date",
]
clean = df[final_cols].rename(columns={"studio_raw": "studio"})

clean.to_csv(CLEAN_CSV, index=False)
clean.to_json(CLEAN_JSON, orient="records", date_format="iso", indent=2)
pd.DataFrame(log_rows).to_csv(LOG_PATH, index=False)

print("\nCLEAN shape:", clean.shape)
print("CLEAN missing values per column:\n", clean.isna().sum())
print("\nFiles written:")
print(" -", CLEAN_CSV)
print(" -", CLEAN_JSON)
print(" -", LOG_PATH)
