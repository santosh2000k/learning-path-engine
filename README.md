# Personalized Learning Path Recommendation Engine

*Data Engineering • Feature Store • Recommendation System • Analytics
Dashboard*

------------------------------------------------------------------------

## Project Overview

This project implements a **Personalized Learning Path Recommendation
Engine** that transforms learner performance data into:

-   Skill competency metrics
-   Learning behavior insights
-   Risk & retention indicators
-   Tier‑based personalized course recommendations

The solution follows a modern data engineering workflow:

**ETL → Feature Engineering → Gold Layer → Recommender → Dashboard →
API**

Designed as a practical, portfolio‑ready **ed‑tech intelligence
platform**.

------------------------------------------------------------------------

## Architecture

    learning-path-engine/
     ├─ pipelines/
     │   ├─ etl.py
     │   ├─ features.py
     │   ├─ recommender.py
     │   └─ config.py
     ├─ data/
     │   ├─ raw/
     │   ├─ bronze/
     │   ├─ silver/
     │   ├─ gold/
     │   └─ course_catalog.csv
     ├─ dashboard/
     │   └─ streamlit_app.py
     ├─ api/
     │   └─ fastapi_service.py
     ├─ models/
     │   └─ schema.sql
     ├─ feature_repo/
     ├─ learning_engine.db
     └─ README.md

------------------------------------------------------------------------

## Tech Stack

  Layer                      Tools
  -------------------------- --------------------
  Data Processing            Python, Pandas
  Storage                    SQLite, Parquet
  Feature Layer              Gold Feature Store
  API                        FastAPI
  Dashboard                  Streamlit
  (Optional) Feature Store   Feast

------------------------------------------------------------------------

## Environment Setup

    python -m venv env
    env\Scripts\activate
    pip install -r requirements.txt

------------------------------------------------------------------------

## Initialize Database

    python -c "
    import sqlite3, pathlib;
    conn = sqlite3.connect('learning_engine.db');
    sql = pathlib.Path('models/schema.sql').read_text();
    conn.executescript(sql);
    conn.commit(); conn.close();
    print('Database initialized');
    "

------------------------------------------------------------------------

## Pipeline Execution

### ETL → Bronze / Silver Layers

    python pipelines\etl.py

Outputs:

-   `data/bronze/user_activity_bronze.parquet`
-   `data/silver/user_activity_silver.parquet`
-   loads fact table → `user_activity_fact`

------------------------------------------------------------------------

### Feature Engineering → Gold Layer

    python pipelines\features.py

Writes:

-   `data/gold/skill_features_gold.parquet`
-   table → `skill_progress_features`

Computed features:

  Feature             Meaning
  ------------------- ----------------------------
  competency_level    Weighted performance index
  learning_velocity   Trend of improvement
  struggle_score      Effort vs difficulty
  retention_risk      engagement stability

Synthetic `user_id` is auto‑generated.

------------------------------------------------------------------------

### Tier‑Based Recommendation Engine

    python pipelines\recommender.py

Uses:

-   `data/course_catalog.csv`
-   `skill_name` → course mapping

Recommendation tiers:

  Tier   Condition               Purpose
  ------ ----------------------- -------------------
  T1     competency \< 0.65      skill gap support
  T2     struggle_score \> 0.5   reinforcement
  T3     default                 growth guidance

Writes table:

`learning_recommendations`

------------------------------------------------------------------------

## Analytics Dashboard

    streamlit run dashboard\streamlit_app.py

Provides:

-   Learner profile metrics
-   Progress & risk analytics
-   Learning velocity trend visualization
-   Personalized course recommendations

Recommendation cards include:

-   skill tag
-   confidence score
-   reason for recommendation
-   timestamp

------------------------------------------------------------------------

## FastAPI Service

    uvicorn api.fastapi_service:app --reload

Endpoints

  Path                           Description
  ------------------------------ ------------------------
  `/`                            Health check
  `/users`                       List users
  `/user/{id}/features`          Fetch learner features
  `/user/{id}/recommendations`   Fetch recommendations

Supports:

-   Feast (if enabled)
-   SQLite fallback

------------------------------------------------------------------------

## Design Principles

✔ interpretable scoring\
✔ ML‑ready feature store format\
✔ tier‑aware recommendation confidence\
✔ dashboard + API consumption\
✔ clean modular pipeline

------------------------------------------------------------------------

## Future Enhancements

-   Top‑N course ranking
-   Difficulty‑aware sequencing
-   Duplicate‑prevention batching
-   Cohort analytics
-   Learning path timeline export
-   Real‑time scoring (Kafka / Redpanda optional)

------------------------------------------------------------------------

## Project Value

This project demonstrates:

-   Real‑world data engineering workflow
-   Feature computation lifecycle
-   Recommendation intelligence design
-   Analytics‑driven insights platform


------------------------------------------------------------------------
