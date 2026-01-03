import pandas as pd
from datetime import datetime
from pathlib import Path
from config import engine  # keep this import

RAW = Path("data/raw")
BRONZE = Path("data/bronze")
SILVER = Path("data/silver")
GOLD = Path("data/gold")

for p in [BRONZE, SILVER, GOLD]:
    p.mkdir(exist_ok=True)


def ingest_raw():
    print("\n Reading dataset...")

    path = RAW / "Student_Performance.csv"

    if not path.exists():
        raise FileNotFoundError(f" Dataset not found at: {path}")

    df = pd.read_csv(path)

    df["timestamp"] = datetime.now()

    print(f" Loaded raw dataset → {len(df)} rows")
    return df


def bronze_layer(df):
    print("\n Writing Bronze layer...")

    # normalize column names
    df.columns = [c.lower().replace(" ", "_") for c in df.columns]

    # remove duplicates
    df = df.drop_duplicates()

    out = BRONZE / "user_activity_bronze.parquet"
    df.to_parquet(out, index=False)

    print(f" Bronze saved: {out} ({len(df)} rows)")
    return df


def silver_layer(df):
    print("\n Writing Silver layer (mapping dataset columns)...")

    # expected → dataset column mapping
    column_map = {
        "hours_studied": "study_time",
        "previous_scores": "past_score",
        "exam_score": "exam_score"
    }

    # only rename if column exists
    df = df.rename(columns={k: v for k, v in column_map.items() if k in df.columns})

    # ---- validation checks ----

    if "past_score" not in df.columns:
        raise ValueError(
            " Could not find score column.\n"
            "Expected field: Previous_Scores"
        )

    if "study_time" not in df.columns:
        raise ValueError(
            " Could not find study time column.\n"
            "Expected field: Hours_Studied"
        )

    print(" Column mapping successful")

    # derived metric
    df["completion_rate"] = df["past_score"] / 100

    # write Silver parquet
    out = SILVER / "user_activity_silver.parquet"
    df.to_parquet(out, index=False)

    print(f" Silver saved: {out} ({len(df)} rows)")

    # ---- load into DB ----
    print(" Loading rows into DB table → user_activity_fact...")

    before = pd.read_sql(
        "SELECT COUNT(*) AS c FROM user_activity_fact", engine
    )["c"][0]

    df.to_sql("user_activity_fact", engine, if_exists="append", index=False)

    after = pd.read_sql(
        "SELECT COUNT(*) AS c FROM user_activity_fact", engine
    )["c"][0]

    inserted = after - before

    print(f" DB insert complete → {inserted} new rows (total {after})")

    return df


def run_etl_pipeline():
    print("\n Running ETL pipeline...\n")

    raw = ingest_raw()
    bronze = bronze_layer(raw)
    silver = silver_layer(bronze)

    print("\n ETL completed successfully")
    return silver


if __name__ == "__main__":
    run_etl_pipeline()
