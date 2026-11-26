# Release Day Radar

**Case Study A -- Data and Storytelling**

Release Day Radar examines whether current YouTube trailer engagement
and sampled audience-comment sentiment provide useful context for the
opening three-day box-office performance of eight selected 2025 films.

> **Important interpretation note:** YouTube view and like counts are
> cumulative values captured at collection time, after the films'
> releases. They are not historical trailer-launch or opening-week
> measurements. The analysis is descriptive and does not establish
> causation or predictive power.

## Research question

**Is current YouTube trailer engagement associated with the opening
three-day India net collection of eight selected 2025 films, and what
additional context is provided by sampled YouTube comment sentiment?**

## Films covered

  Film ID   Film
  --------- --------------------
  F01       Chhaava
  F02       Sky Force
  F03       Sikandar
  F04       Jaat
  F05       Kesari Chapter 2
  F06       Housefull 5
  F07       Sitaare Zameen Par
  F08       Saiyaara

## Project workflow

1.  **Collect source data**
    -   Box-office day-wise figures and source URLs were compiled into a
        raw CSV.
    -   YouTube trailer metadata and comment-thread data were collected
        using YouTube Data API v3 and retained as raw JSON responses.
    -   The IMDb Large Movie Review Dataset (IMDb 50K) was downloaded as
        a separate, labelled practice corpus.
2.  **Clean and validate**
    -   Box-office currency strings were converted into numeric values
        in ₹ crore.
    -   Release dates were parsed into date values.
    -   YouTube API JSON responses were flattened into analysis-ready
        CSV/JSON files.
    -   Empty/duplicate comment records were removed.
    -   The spreadsheet cleaning operation was repeated in pandas and
        compared. All eight film records' day-wise values and three-day
        totals matched between the Excel and pandas outputs.
3.  **Analyse text**
    -   VADER was used to classify the sampled YouTube comments as
        positive, neutral or negative.
    -   PySpark was used to process the 50,000-row IMDb practice corpus
        and produce review-length and term-frequency summaries.
    -   **The IMDb practice reviews are not reviews of the eight
        selected films. They are kept separate and are not joined to the
        film dataset.**
4.  **Store and query**
    -   MySQL stores three linked tables: `films`, `trailers` and
        `youtube_comments`.
    -   The relationships use `film_id`, `video_id` and `comment_id`
        primary/foreign keys.
    -   SQL queries use sorting, joins and grouped aggregations to
        compare box-office, trailer engagement and comment sentiment.
5.  **Present findings**
    -   Film-level summaries and charts compare opening collections,
        current trailer views, engagement rates and comment sentiment.
    -   The report documents the methodology, source register, 3 Vs,
        cleaning log, findings, limitations and recommendations.

## Key data volumes

  Dataset                                           Records
  ---------------------------------------- ----------------
  Box-office dataset                                8 films
  YouTube trailer metadata                       8 trailers
  YouTube comments before cleaning                    7,750
  YouTube comments after cleaning/import              7,749
  IMDb practice review corpus                50,000 reviews

The YouTube comment sample was collected using relevance ordering. It is
therefore not a random or representative sample of all viewers or all
comments.

## Repository structure

The project uses the following logical structure. Some generated outputs
may be added as the project progresses.

``` text
Release_Day_Radar/
├── README.md
├── requirements.txt
├── scripts/
│   ├── 01_clean_boxoffice.py
│   ├── download_imdb.py
│   ├── collect_youtube.py
│   ├── 03_imdb_pyspark.py
│   ├── 04_youtube_analysis.py
│   ├── 07_import_comments_mysql.py
│   └── 08_import_trailers_mysql.py
├── data/
│   ├── raw/
│   ├── clean/
│   ├── mysql_import/
│   └── summaries/
├── sql/
│   └── release_day_radar_queries.sql
├── documentation/
│   ├── source_register
│   ├── cleaning_log
│   └── report_and_evidence
└── .gitignore
```

The exact filenames in your local folder should be checked before
committing. Keep the SQL script, source register, cleaning log and final
report in the repository even if your local folder names differ.

## Requirements

-   Python 3.11 (the project was run in a Python 3.11 virtual
    environment)
-   Java 17 for the local PySpark run
-   MySQL Server 8.x and MySQL Workbench
-   Python packages listed in `requirements.txt`
-   A YouTube Data API v3 key for re-running YouTube collection

## Setup

Open PowerShell in the project directory:

``` powershell
cd C:\Users\LENOVO\DST\Release_Day_Radar
```

Create and activate a virtual environment:

``` powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the requirements file does not yet list all packages used by the
scripts, install the missing packages:

``` powershell
pip install pandas requests google-api-python-client pyspark mysql-connector-python vaderSentiment openpyxl
```

Set Java for the current PowerShell session (adjust the path if your JDK
is installed elsewhere):

``` powershell
$env:JAVA_HOME = "C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
```

Set the YouTube API key without writing it into source code:

``` powershell
$env:YOUTUBE_API_KEY = Read-Host "Enter your YouTube API key"
```

Do not commit the API key, passwords, `.env` files containing secrets,
or terminal screenshots that expose credentials. Restrict the key to
YouTube Data API v3 in Google Cloud Console.

## Running the pipeline

Run the scripts from the project root. The sequence below reflects the
project workflow; skip collection/download steps if the corresponding
raw files are already present.

``` powershell
# 1. Clean the box-office source file
python scripts/01_clean_boxoffice.py

# 2. Download the IMDb 50K practice corpus (only if not already downloaded)
python scripts/download_imdb.py

# 3. Collect YouTube trailer and comment data (requires YOUTUBE_API_KEY)
python scripts/collect_youtube.py

# 4. Run the separate IMDb large-text PySpark analysis
python scripts/03_imdb_pyspark.py

# 5. Clean and analyse the film-specific YouTube comments
python scripts/04_youtube_analysis.py

# 6. Import trailer metadata and comments into MySQL
python scripts/08_import_trailers_mysql.py
python scripts/07_import_comments_mysql.py
```

The MySQL import scripts prompt for the MySQL password. Create/select
the `release_day_radar` database and run the table-creation SQL before
importing data. Import parent records (`films`, then `trailers`) before
child records (`youtube_comments`) so the foreign-key constraints can be
satisfied.

**Note:** Some script filenames and output paths may have changed during
development. Check the `scripts/` directory and use the exact filenames
present in the final repository.

## Database design

The MySQL database contains three related tables:

-   **`films`** --- one row per film; primary key: `film_id`.
-   **`trailers`** --- one row per trailer; primary key: `video_id`;
    `film_id` references `films.film_id`.
-   **`youtube_comments`** --- one row per comment; primary key:
    `comment_id`; `video_id` references `trailers.video_id` and
    `film_id` references `films.film_id`.

The SQL analysis includes: - Opening three-day collections ranked by
film. - A `films`--`trailers` join to compare views, likes and views per
day. - A `films`--`youtube_comments` join with sentiment grouping. - A
combined comparison of box-office and trailer engagement. -
Positive-comment percentages grouped by film.

## Main outputs

The project generates or uses the following outputs (the exact set
depends on which scripts have been run):

-   `data/clean/boxoffice_clean.csv` and `boxoffice_clean.json`
-   `data/clean/cleaning_log.csv`
-   `data/clean/youtube_trailers.csv`
-   `data/clean/youtube_comments.csv` and `youtube_comments.json`
-   `data/clean/imdb_reviews_clean.csv`
-   `data/summaries/youtube_collection_summary.csv`
-   `data/summaries/imdb_sentiment_summary.csv`
-   `data/summaries/imdb_top_words.csv`
-   `data/summaries/imdb_review_length_summary.csv`
-   Film-wise YouTube comment sentiment summaries
-   MySQL schema, SQL query file and EER diagram
-   Final report and selected query-result evidence

## Interpretation and limitations

1.  The analysis includes only eight films; the sample is too small for
    broad generalisation or reliable predictive modelling.
2.  YouTube counts are cumulative point-in-time values retrieved after
    release, while box-office values refer to the opening three days.
    The time windows do not match.
3.  The comment sample was collected using relevance ordering, not
    random sampling. It may overrepresent highly visible or popular
    comments.
4.  VADER is lexicon-based and primarily designed for English
    social-media text. Hindi, transliterated Hindi, mixed-language text,
    sarcasm, slang and context can be misclassified.
5.  YouTube commenters are self-selected and are not representative of
    all viewers or ticket buyers.
6.  Box-office trackers may report different daily values or totals.
    Source URLs and cross-check notes are retained in the raw source
    dataset.
7.  Lifetime-average views per day (`views_per_day`) are calculated as
    current cumulative views divided by video age. This is not a
    historical daily growth series.
8.  The IMDb 50K corpus is a general practice dataset from many films.
    Its sentiment results must not be attributed to the eight selected
    films.

## Data provenance and references

-   Box-office source URLs and cross-check notes are stored in
    `data/raw/boxoffice_raw.csv`.
-   YouTube API documentation:
    <https://developers.google.com/youtube/v3/docs>
-   IMDb Large Movie Review Dataset:
    <https://ai.stanford.edu/~amaas/data/sentiment/>
-   VADER paper: Hutto, C. J. and Gilbert, E. (2014), *VADER: A
    Parsimonious Rule-based Model for Sentiment Analysis of Social Media
    Text*, Proceedings of ICWSM.

Refer to the report's source register for access dates, collection
methods and source-specific notes.

## Team and AI disclosure

Add the actual team-member names, roles and contribution percentages
before submission.

Suggested AI-use disclosure (edit to match actual use):

> Generative AI tools were used to explain technical errors and
> concepts, assist with organising documentation and review report
> wording. The project team executed the data collection, cleaning,
> database, analysis and validation workflows and reviewed the generated
> outputs.

## Reproducibility and submission checklist

-   [ ] Confirm the scripts listed above match the files in `scripts/`.
-   [ ] Confirm `requirements.txt` includes the dependencies used.
-   [ ] Include the SQL schema and query script.
-   [ ] Include the source register and cleaning log.
-   [ ] Include the ER diagram and final report.
-   [ ] Include representative charts and SQL result screenshots.
-   [ ] Add team names and contribution percentages.
-   [ ] Remove API keys, passwords, `.venv`, caches and temporary files
    before pushing.
-   [ ] Do not claim that IMDb reviews belong to the eight selected
    films.
