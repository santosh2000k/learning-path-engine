from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime

from pipelines.etl import run_etl_pipeline
from pipelines.features import build_skill_features
from pipelines.feature_store import sync_feature_store
from pipelines.recommender import generate_recommendations

with DAG(
    dag_id="learning_path_batch_pipeline",
    schedule_interval="@daily",
    start_date=datetime(2025,1,1),
    catchup=False
):

    etl = PythonOperator(
        task_id="run_etl",
        python_callable=run_etl_pipeline
    )

    features = PythonOperator(
        task_id="build_features",
        python_callable=build_skill_features
    )

    sync = PythonOperator(
        task_id="sync_feature_store",
        python_callable=sync_feature_store
    )

    recs = PythonOperator(
        task_id="generate_recommendations",
        python_callable=generate_recommendations
    )

    etl >> features >> sync >> recs
