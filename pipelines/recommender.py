import pandas as pd
from datetime import datetime
from pathlib import Path
from config import engine


FEATURES_PATH = Path("data/gold/skill_features_gold.parquet")
CATALOG_PATH = Path("data/course_catalog.csv")


def generate_recommendations():
    print("\n Loading feature set...")

    if not FEATURES_PATH.exists():
        print(f" Feature file not found at {FEATURES_PATH}")
        print("   Run pipelines/features.py first.")
        return

    features = pd.read_parquet(FEATURES_PATH)

    if features.empty:
        print(" No features available — run features.py first")
        return

    print("Loading course catalog...")

    if not CATALOG_PATH.exists():
        raise FileNotFoundError(
            f"Course catalog not found at {CATALOG_PATH}"
        )

    catalog = pd.read_csv(CATALOG_PATH)

    required_cols = {"course_id", "course_title", "skill_name"}
    missing = required_cols - set(catalog.columns)

    if missing:
        raise ValueError(
            f" Missing required catalog columns: {missing}"
        )

    print(" Applying tiered recommendation rules...")

    # ---------- Tier 1: struggling learners ----------
    tier1 = features[features.competency_level < 0.65]

    # ---------- Tier 2: improvement candidates ----------
    tier2 = features[
        (features.competency_level >= 0.65) &
        (features.struggle_score > 0.5)
    ]

    # ---------- Tier 3: fallback — exploratory growth ----------
    tier3 = features.sample(n=min(10, len(features)), random_state=42)

    # Combine & deduplicate across tiers
    target_users = pd.concat([tier1, tier2, tier3]).drop_duplicates("user_id")

    print(f"""
 Tier1 — struggling learners        : {len(tier1)}
 Tier2 — improvement candidates     : {len(tier2)}
 Tier3 — growth suggestions         : {len(tier3)}
 Final target users selected        : {len(target_users)}
""")

    if target_users.empty:
        print(" No users selected — unexpected dataset condition")
        return

    print(" Matching catalog courses by skill_name...")

    recs = target_users.merge(
        catalog,
        on="skill_name",
        how="inner"
    )

    if recs.empty:
        print(" No matching courses found — verify catalog skill_name values")
        return

    print(" Assigning confidence scores & reasoning...")

    def compute_confidence(row):
        if row.competency_level < 0.65:
            return 0.9  # high urgency
        elif row.struggle_score > 0.5:
            return 0.7  # guided reinforcement
        else:
            return 0.5  # growth exploration

    recs["confidence"] = recs.apply(compute_confidence, axis=1)

    recs["reason"] = recs.apply(
        lambda r:
            "Skill gap support — learner below competency threshold"
            if r.competency_level < 0.65 else
            "Reinforcement — high struggle score detected"
            if r.struggle_score > 0.5 else
            "Growth opportunity — suggested next learning step",
        axis=1
    )

    recs["created_at"] = datetime.now()

    output_cols = [
        "user_id",
        "course_id",
        "course_title",
        "skill_name",
        "reason",
        "confidence",
        "created_at",
    ]

    final_recs = recs[output_cols]

    print(" Writing recommendations to DB...")

    final_recs.to_sql(
        "learning_recommendations",
        engine,
        if_exists="append",
        index=False
    )

    print(f" {len(final_recs)} recommendations stored successfully")
    return final_recs


if __name__ == "__main__":
    generate_recommendations()
