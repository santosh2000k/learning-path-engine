import pandas as pd
from datetime import datetime
from config import engine   # keep pipelines.* import path


def build_skill_features():
    print("\n⚙ Loading Silver dataset...")
    df = pd.read_parquet("data/silver/user_activity_silver.parquet")

    print(" Assigning synthetic user_id values...")

    # create user_id if missing
    if "user_id" not in df.columns:
        df["user_id"] = df.reset_index().index + 1

    # single learning domain for now
    df["skill_name"] = "core_academic_skill"

    print(" Computing feature metrics...")

    def compute_features(x):
        # learning velocity trend (safe fallback)
        velocity = x.exam_score.diff().mean()
        if pd.isna(velocity):
            velocity = 0

        return pd.Series({
            "competency_level": (
                x.exam_score.mean() * 0.55 +
                x.completion_rate.mean() * 0.25 +
                (x.study_time.mean() / 10) * 0.20
            ),
            "learning_velocity": velocity,
            "struggle_score": (1 - x.completion_rate.mean()) * x.study_time.mean(),
            "retention_risk": max(0, 1 - (len(x) / 12))
        })

    features = (
        df.groupby(["user_id", "skill_name"])
          .apply(compute_features)
          .reset_index()
    )

    features["last_updated"] = datetime.now()

    print(" Saving Gold layer features...")
    features.to_parquet("data/gold/skill_features_gold.parquet", index=False)

    print(" Writing features to DB → skill_progress_features")
    features.to_sql(
        "skill_progress_features",
        engine,
        if_exists="append",
        index=False
    )

    print(" Features generated successfully")
    return features


if __name__ == "__main__":
    build_skill_features()
