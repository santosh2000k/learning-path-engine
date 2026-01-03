from feast import Entity, FeatureView, Field
from feast.types import Float32, String

user = Entity(name="user_id")

skill_features = FeatureView(
    name="skill_progress_features",
    entities=[user],
    ttl=None,
    schema=[
        Field(name="skill_name", dtype=String),
        Field(name="competency_level", dtype=Float32),
        Field(name="learning_velocity", dtype=Float32),
        Field(name="struggle_score", dtype=Float32),
        Field(name="retention_risk", dtype=Float32),
    ],
    online=True,
    batch_source=None
)
