
from pathlib import Path
import pandas as pd

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, lower, regexp_replace, explode, split,
    length, count, avg, desc
)

ROOT = Path(__file__).resolve().parent.parent
INPUT = ROOT / "data/clean/imdb_reviews_clean.csv"
OUTPUT = ROOT / "data/summaries"
OUTPUT.mkdir(parents=True, exist_ok=True)

spark = (
    SparkSession.builder
    .appName("ReleaseDayRadar_IMDbAnalysis")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    # Load IMDb dataset
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(INPUT))
    )

    print("Total IMDb reviews:", df.count())

    # Text cleaning
    cleaned = (
        df.withColumn(
            "clean_text",
            lower(regexp_replace(col("review_text"), "[^a-zA-Z ]", " "))
        )
        .withColumn(
            "clean_text",
            regexp_replace(col("clean_text"), "\\s+", " ")
        )
        .filter(length(col("clean_text")) > 0)
    )

    print("Reviews after cleaning:", cleaned.count())

    # Sentiment distribution using Spark
    sentiment_summary = (
        cleaned.groupBy("sentiment")
        .agg(count("*").alias("review_count"))
    )

    sentiment_summary.show()

    # Word frequency using Spark
    words = (
        cleaned.select(
            explode(split(col("clean_text"), " ")).alias("word")
        )
        .filter(length(col("word")) > 2)
    )

    word_frequency = (
        words.groupBy("word")
        .agg(count("*").alias("frequency"))
        .orderBy(desc("frequency"))
    )

    print("Top 20 words:")
    word_frequency.show(20, truncate=False)

    # Review length analysis using Spark
    length_summary = (
        cleaned.withColumn(
            "review_length",
            length(col("clean_text"))
        )
        .groupBy("sentiment")
        .agg(avg("review_length").alias("average_review_length"))
    )

    length_summary.show()

    # Export small result tables using pandas
    sentiment_summary.toPandas().to_csv(
        OUTPUT / "imdb_sentiment_summary.csv", index=False
    )

    word_frequency.limit(100).toPandas().to_csv(
        OUTPUT / "imdb_top_words.csv", index=False
    )

    length_summary.toPandas().to_csv(
        OUTPUT / "imdb_review_length_summary.csv", index=False
    )

    print("\nPySpark analysis completed successfully.")
    print("Output files saved in:", OUTPUT)

finally:
    spark.stop()
