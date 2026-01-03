from sqlalchemy import create_engine

DB_URL = "sqlite:///learning_engine.db"  # easier for local dev
engine = create_engine(DB_URL)
