from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pipelines.config import engine
import pandas as pd

# Feast optional 
try:
    from feast import FeatureStore
    feast_enabled = True
    store = FeatureStore(repo_path="feature_repo")
except Exception:
    feast_enabled = False
    store = None


app = FastAPI(
    title="Personalized Learning Path Recommendation API",
    version="1.1",
    description="Provides learner features + personalized course recommendations"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow UI clients
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# HEALTH CHECK

@app.get("/")
def root():
    return {
        "status": "running",
        "feast_enabled": feast_enabled,
        "message": "Learning Path API is online"
    }


# 
# LIST ALL USERS (helpful for UI)
# 
@app.get("/users")
def list_users():
    df = pd.read_sql("SELECT DISTINCT user_id FROM skill_progress_features", engine)

    return {
        "count": len(df),
        "users": sorted(df.user_id.tolist())
    }


# 
# USER FEATURES
# 
@app.get("/user/{user_id}/features")
def fetch_features(user_id: int):

    # ---------- Preferred: Feast ----------
    if feast_enabled:
        try:
            features = store.get_online_features(
                features=[
                    "skill_progress_features:competency_level",
                    "skill_progress_features:learning_velocity",
                    "skill_progress_features:struggle_score",
                    "skill_progress_features:retention_risk"
                ],
                entity_rows=[{"user_id": user_id}]
            ).to_dict()

            return {
                "source": "feast_online_store",
                "user_id": user_id,
                "features": features
            }

        except Exception as e:
            print("⚠ Feast lookup failed — falling back to DB:", e)

    # ---------- Fallback: SQLite ----------
    query = """
        SELECT *
        FROM skill_progress_features
        WHERE user_id = ?
        ORDER BY last_updated DESC
        LIMIT 1
    """

    df = pd.read_sql(query, engine, params=[user_id])

    if df.empty:
        raise HTTPException(
            status_code=404,
            detail=f"No features found for user {user_id}"
        )

    return {
        "source": "sqlite_feature_store",
        "user_id": user_id,
        "features": df.iloc[0].to_dict()
    }


# 
# USER RECOMMENDATIONS
# 
@app.get("/user/{user_id}/recommendations")
def fetch_recs(user_id: int):

    query = """
        SELECT user_id, course_id, course_title,
               skill_name, reason, confidence, created_at
        FROM learning_recommendations
        WHERE user_id = ?
        ORDER BY confidence DESC, created_at DESC
    """

    df = pd.read_sql(query, engine, params=[user_id])

    if df.empty:
        return {
            "user_id": user_id,
            "recommendations": [],
            "message": "No recommendations generated yet"
        }

    return {
        "user_id": user_id,
        "count": len(df),
        "recommendations": df.to_dict(orient="records")
    }
