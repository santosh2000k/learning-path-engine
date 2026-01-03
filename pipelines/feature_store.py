from feast import FeatureStore
import pandas as pd

store = FeatureStore(repo_path="feature_repo")


def sync_feature_store():
    df = pd.read_parquet("data/gold/skill_features_gold.parquet")

    store.write_to_online_store(
        "skill_progress_features",
        df[[
            "user_id","skill_name",
            "competency_level","learning_velocity",
            "struggle_score","retention_risk"
        ]]
    )

    return df
