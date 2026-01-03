-- Expanded table to match Kaggle dataset fields

CREATE TABLE IF NOT EXISTS user_activity_fact (
    user_id INTEGER,
    course_id INTEGER,

    study_time FLOAT,
    attendance FLOAT,

    parental_involvement TEXT,
    access_to_resources TEXT,
    extracurricular_activities TEXT,
    sleep_hours FLOAT,

    past_score FLOAT,
    motivation_level TEXT,
    internet_access TEXT,
    tutoring_sessions FLOAT,

    family_income TEXT,
    teacher_quality TEXT,
    school_type TEXT,
    peer_influence TEXT,

    physical_activity FLOAT,
    learning_disabilities TEXT,
    parental_education_level TEXT,
    distance_from_home TEXT,
    gender TEXT,

    exam_score FLOAT,
    completion_rate FLOAT,

    timestamp TEXT
);

CREATE TABLE IF NOT EXISTS skill_progress_features (
    user_id INTEGER,
    skill_name TEXT,
    competency_level FLOAT,
    learning_velocity FLOAT,
    struggle_score FLOAT,
    retention_risk FLOAT,
    last_updated TEXT
);

CREATE TABLE IF NOT EXISTS learning_recommendations (
    user_id INTEGER,
    course_id INTEGER,
    course_title TEXT,
    reason TEXT,
    confidence FLOAT,
    created_at TEXT
);
