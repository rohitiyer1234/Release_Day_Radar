# Release Day Radar
### Analysing YouTube Trailer Engagement, Audience Sentiment and Box-Office Performance

**Case Study A | Data and Storytelling | Module 1**

---

## 1. Project Overview

**Release Day Radar** is a data analysis project that investigates the relationship between online audience engagement and theatrical box-office performance.

The project examines eight Hindi films released in 2025:

- Chhaava
- Sky Force
- Sikandar
- Jaat
- Kesari Chapter 2
- Housefull 5
- Sitaare Zameen Par
- Saiyaara

The study combines structured box-office records, semi-structured YouTube API responses and unstructured audience comments to understand how trailer engagement and audience sentiment compare with opening three-day India net collections.

### Research Question

> Is current YouTube trailer engagement associated with the opening three-day India net collection of eight selected 2025 films, and what additional context is provided by sampled YouTube comment sentiment?

The objective is to provide a data-backed perspective that could support distribution and promotional decisions.

**Important:** YouTube engagement figures in this project are cumulative snapshots collected after release. They are not historical trailer-week measurements, so the analysis does not claim to predict opening collections or establish causation.

---

## 2. Data Sources

The project integrates three primary data sources.

| Source | Data collected | Format | Purpose |
|---|---|---|---|
| Sacnilk box-office tracker pages | Daily India net collections | HTML / CSV | Opening three-day collections |
| YouTube Data API v3 | Trailer metadata, views, likes and comments | JSON | Engagement and audience sentiment |
| IMDb Large Movie Review Dataset | 50,000 labelled movie reviews | Text | PySpark text-processing exercise |

### Dataset Summary

- 8 selected films
- 8 YouTube trailer records
- 7,750 YouTube comment records before cleaning
- 7,749 cleaned YouTube comments
- 50,000 IMDb practice reviews processed separately

The IMDb dataset is used as a separate large-text practice corpus. It is not joined with the eight-film dataset and is not treated as reviews of the selected films.

---

## 3. Technology Stack

| Technology | Application |
|---|---|
| Python | Data collection and processing |
| Pandas | Data cleaning, transformation and integration |
| Requests | HTTP requests and data acquisition |
| YouTube Data API v3 | Trailer and comment collection |
| VADER Sentiment | Comment sentiment classification |
| PySpark | Large-scale IMDb text processing |
| MySQL | Relational database and SQL analysis |
| MySQL Workbench | Database modelling and query execution |
| Excel | Independent validation of box-office calculations |

---

## 4. Project Architecture

The project follows a multi-stage data pipeline:

```text
       DATA COLLECTION
              |
      +-------+--------+
      |       |        |
   Box Office YouTube  IMDb
      |       |        |
      CSV     JSON    Text
      |       |        |
      +-------+--------+
              |
       DATA CLEANING
              |
       +------+------+
       |             |
    Pandas         PySpark
       |             |
       |       IMDb Practice
       |         Analysis
       |
   CLEANED DATA
       |
   INTEGRATION
       |
   MySQL Database
       |
   SQL Analysis
       |
   Findings and Charts
       |
   Final Report
```

### Processing Stages

1. **Collection:** Acquire box-office data, YouTube trailer metadata and comments, and the IMDb practice corpus.
2. **Cleaning:** Standardise film identifiers, parse dates, convert box-office values into numeric formats and remove unusable comment records.
3. **Text analysis:** Apply VADER sentiment classification to YouTube comments and use PySpark for the separate IMDb review-processing task.
4. **Integration:** Combine the cleaned datasets using consistent identifiers.
5. **Database modelling:** Store the integrated information in MySQL using relational tables and foreign-key relationships.
6. **Analysis:** Execute SQL queries and generate summary datasets for interpretation and visualisation.

---

## 5. Repository Structure

```text
Release_Day_Radar/
│
├── data/
│   ├── raw/
│   │   └── boxoffice_raw.csv
│   │
│   ├── clean/
│   │   ├── boxoffice_clean.csv
│   │   ├── boxoffice_clean.json
│   │   ├── boxoffice_excel_cleaned.xlsx
│   │   ├── cleaning_log.csv
│   │   ├── film_master_dataset.csv
│   │   ├── youtube_comments.csv
│   │   ├── youtube_comments.json
│   │   ├── youtube_comments_analysed.csv
│   │   └── youtube_trailers.csv
│   │
│   └── summaries/
│       ├── imdb_review_length_summary.csv
│       ├── imdb_sentiment_summary.csv
│       ├── imdb_top_words.csv
│       ├── youtube_collection_summary.csv
│       ├── youtube_sentiment_by_film.csv
│       └── youtube_sentiment_distribution.csv
│
├── documentation/
│   ├── release_day_radar.mwb
│   └── release_day_radar_erd.png
│
├── scripts/
│   ├── 01_clean_boxoffice.py
│   ├── 03_imdb_pyspark.py
│   ├── 04_youtube_analysis.py
│   ├── 05_integrate_data.py
│   ├── 06_prepare_mysql_data.py
│   ├── 07_import_comments_mysql.py
│   ├── 08_import_trailers_mysql.py
│   ├── collect_boxoffice.py
│   ├── collect_youtube.py
│   └── download_imdb.py
│
├── sql/
│   └── release_day_radar_queries.sql
│
├── requirements.txt
├── README.md
└── .gitignore
```

**Note:** Large raw datasets, API response dumps, virtual environments and intermediate files are excluded from version control. The instructions below explain how to obtain the external datasets required for the relevant processing stages.

---

## 6. Database Design

The MySQL database uses three primary relational tables:

| Table | Primary Key | Relationship / Purpose |
|---|---|---|
| `films` | `film_id` | Film details and opening three-day collections |
| `trailers` | `video_id` | Trailer metadata and engagement metrics; linked to `films` |
| `youtube_comments` | `comment_id` | Comment text, timestamps and sentiment; linked to `trailers` and `films` |

The entity-relationship diagram is available at:

`documentation/release_day_radar_erd.png`

The editable MySQL Workbench model is available at:

`documentation/release_day_radar.mwb`

### SQL Analysis

The SQL script includes five analyses:

1. Ranking films by opening three-day collections.
2. Joining films and trailers to compare views, likes and views per day.
3. Grouping YouTube comments by film and sentiment.
4. Combining box-office and trailer engagement measures.
5. Calculating positive-comment percentages by film.

SQL queries are available in `sql/release_day_radar_queries.sql`.

---

## 7. Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11
- MySQL Server and MySQL Workbench
- Java runtime compatible with the installed PySpark version
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/rohitiyer1234/Release_Day_Radar.git

cd Release_Day_Radar
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Credentials

The YouTube collection scripts require a valid YouTube Data API v3 key.

Create an API key through the Google Cloud Console and configure it as an environment variable.

For Windows Command Prompt:

```cmd
set YOUTUBE_API_KEY=your_api_key_here
```

For PowerShell:

```powershell
$env:YOUTUBE_API_KEY="your_api_key_here"
```

For Git Bash:

```bash
export YOUTUBE_API_KEY="your_api_key_here"
```

Do not hardcode API keys, database passwords or other credentials in the source files. Never commit them to GitHub.

### Step 5: Configure MySQL

Install and start MySQL Server, create the project database and configure the connection details expected by the database import scripts.

Update local database credentials in your environment or local configuration as required. Do not commit private credentials.

---

## 8. Data Acquisition and Execution

Run the scripts from the project root directory.

### Stage 1: Collect Box-Office Data

```bash
python scripts/collect_boxoffice.py
```

This script collects or prepares the box-office source data for the selected films.

### Stage 2: Clean Box-Office Data

```bash
python scripts/01_clean_boxoffice.py
```

This performs data cleaning, numeric conversion and preparation of the box-office dataset.

### Stage 3: Download the IMDb Practice Dataset

```bash
python scripts/download_imdb.py
```

The IMDb Large Movie Review Dataset can also be obtained from:

https://ai.stanford.edu/~amaas/data/sentiment/

Extract the downloaded corpus into the expected `data/raw/` location before running the PySpark script.

### Stage 4: Run PySpark Analysis

```bash
python scripts/03_imdb_pyspark.py
```

This processes the 50,000 IMDb practice reviews and generates review-length and word-frequency summaries.

### Stage 5: Collect YouTube Data

Ensure that the YouTube API key is configured, then run:

```bash
python scripts/collect_youtube.py
```

This retrieves trailer metadata and comment-thread data through YouTube Data API v3.

### Stage 6: Analyse YouTube Comments

```bash
python scripts/04_youtube_analysis.py
```

This cleans and analyses the collected YouTube comments using VADER sentiment classification.

### Stage 7: Integrate Datasets

```bash
python scripts/05_integrate_data.py
```

This combines the cleaned datasets into film-level analysis outputs.

### Stage 8: Prepare and Import MySQL Data

```bash
python scripts/06_prepare_mysql_data.py
python scripts/07_import_comments_mysql.py
python scripts/08_import_trailers_mysql.py
```

Run the SQL queries from:

`sql/release_day_radar_queries.sql`

using MySQL Workbench after the database and required tables have been prepared.

**Execution Note:** Scripts may depend on the expected input files, database configuration and API credentials. Run the stages in order and verify the generated files before proceeding to the next stage.

---

## 9. Key Findings

The analysis produced the following observations:

- **Opening collections:** Chhaava recorded the highest opening three-day India net collection in the selected sample at ₹116.50 crore.
- **Trailer engagement:** Sitaare Zameen Par and Saiyaara recorded the highest current cumulative trailer views.
- **Comment sentiment:** Housefull 5 had the highest positive share among sampled YouTube comments at 85.68%, followed by Saiyaara at 80.64%.
- **Engagement normalisation:** Lifetime-average views per day provided additional context when comparing trailers of different ages.

These are descriptive findings from the available snapshot data. They should not be interpreted as proof that online engagement predicts or causes box-office performance.

---

## 10. Limitations

- The study covers only eight selected films.
- YouTube metrics are cumulative post-release snapshots, not historical trailer-week measurements.
- YouTube comments were collected using relevance ordering and may not represent all viewers.
- VADER may misclassify Hindi, transliterated Hindi, mixed-language comments, sarcasm and slang.
- Online engagement can be affected by paid promotion, fan mobilisation, bots and moderation.
- The IMDb 50K corpus is a separate practice dataset and does not represent reviews of the selected films.
- Continuous or hourly data collection was not performed, so buzz acceleration and comments-per-hour cannot be estimated.

---

## 11. Team Members and Contributions

The project was completed collaboratively by the following four team members.

| Team Member | USN | Work Carried Out |
|---|---|---|
| Rohit R Iyer      | 1RV23EC124 | Box-office data collection, data cleaning, preprocessing and Excel validation. |
| Adi Subodh Redkar | 1RV23EC007 | YouTube Data API integration, trailer metadata collection and YouTube comment extraction. |
| Priyansh          | 1RV23AI076 | YouTube comment sentiment analysis, PySpark processing of the IMDb dataset and data integration. |
| Yash Sharma       | 1RV23AI121 | MySQL database design, ER diagram, SQL queries, analysis and project documentation. |

All team members participated in project discussions, validation of results and preparation of the final submission.

---

## 12. References

1. Sacnilk – Box-office tracker pages for the selected films.
2. Google Developers – YouTube Data API v3 documentation: https://developers.google.com/youtube/v3/docs
3. Maas et al. (2011) – *Learning Word Vectors for Sentiment Analysis*. IMDb Large Movie Review Dataset: https://ai.stanford.edu/~amaas/data/sentiment/
4. Hutto and Gilbert (2014) – *VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text*.

---

## 13. Repository

**GitHub:** https://github.com/rohitiyer1234/Release_Day_Radar

---

*Release Day Radar — Turning fragmented audience signals into actionable data insights.*
