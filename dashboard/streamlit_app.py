import streamlit as st
import pandas as pd
from pathlib import Path
from config import engine
import plotly.graph_objects as go
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Learning Path Intelligence",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
    }
    
    /* Header styling */
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        margin-bottom: 2rem;
        animation: fadeInDown 0.8s ease-out;
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .main-caption {
        color: #6b7280;
        font-size: 1.1rem;
        font-weight: 300;
    }
    
    /* Metric cards */
    .metric-card {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
        animation: fadeInUp 0.6s ease-out;
        border: 1px solid rgba(102, 126, 234, 0.1);
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(102, 126, 234, 0.2);
    }
    
    /* Alert boxes */
    .stAlert {
        border-radius: 12px;
        animation: slideIn 0.5s ease-out;
        border: none;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    /* Recommendation cards */
    .rec-card {
        background: rgba(255, 255, 255, 0.98);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
        border-left: 4px solid #667eea;
        animation: fadeIn 0.8s ease-out;
    }
    
    .rec-card:hover {
        transform: translateX(5px);
        box-shadow: 0 6px 25px rgba(102, 126, 234, 0.15);
    }
    
    .rec-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 0.8rem;
    }
    
    .rec-skill {
        display: inline-block;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        margin-bottom: 0.8rem;
    }
    
    .rec-confidence {
        display: inline-block;
        background: #10b981;
        color: white;
        padding: 0.25rem 0.6rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.5rem;
    }
    
    .rec-reason {
        color: #4b5563;
        font-style: italic;
        line-height: 1.6;
        margin: 0.8rem 0;
    }
    
    .rec-timestamp {
        color: #9ca3af;
        font-size: 0.85rem;
    }
    
    /* Section headers */
    .section-header {
        background: rgba(255, 255, 255, 0.95);
        padding: 1rem 1.5rem;
        border-radius: 12px;
        margin: 2rem 0 1rem 0;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: rgba(255, 255, 255, 0.95);
    }
    
    /* Animations */
    @keyframes fadeIn {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }
    
    @keyframes fadeInDown {
        from {
            opacity: 0;
            transform: translateY(-20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateX(-20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* Chart container */
    .chart-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        animation: fadeIn 0.8s ease-out;
    }
</style>
""", unsafe_allow_html=True)

# HEADER
st.markdown("""
<div class="main-header">
    <div class="main-title">🎯 Learning Path Intelligence</div>
    <div class="main-caption">Insight-driven learner analytics & recommendation intelligence</div>
</div>
""", unsafe_allow_html=True)

# LOAD FEATURE DATA
FEATURE_FILE = Path("data/gold/skill_features_gold.parquet")

if not FEATURE_FILE.exists():
    st.error("❌ Gold feature file not found — run `pipelines/features.py` first.")
    st.stop()

df = pd.read_parquet(FEATURE_FILE)

if df.empty:
    st.warning("⚠ No feature records found yet.")
    st.stop()

# SIDEBAR — USER SELECTION
st.sidebar.markdown("### 👤 Learner Selection")
st.sidebar.markdown("---")

user_id = st.sidebar.selectbox(
    "Select Learner",
    sorted(df.user_id.unique()),
    help="Choose a learner to view their analytics"
)

u = df[df.user_id == user_id]

# METRICS SUMMARY
st.markdown(f'<div class="section-header"><h3>📌 Learner Profile — ID {user_id}</h3></div>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

competency = round(float(u.competency_level.mean()), 3)
velocity = round(float((u.learning_velocity.mean() or 0)), 3)
struggle = round(float(u.struggle_score.mean()), 3)
risk = round(float(u.retention_risk.mean()), 3)

with col1:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("🎓 Competency Level", competency, delta=None)
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("⚡ Learning Velocity", velocity, delta=None)
    st.markdown('</div>', unsafe_allow_html=True)

with col3:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("📊 Struggle Score", struggle, delta=None)
    st.markdown('</div>', unsafe_allow_html=True)

with col4:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric("⚠️ Retention Risk", risk, delta=None)
    st.markdown('</div>', unsafe_allow_html=True)

# RISK INTERPRETATION BANNER
st.markdown("<br>", unsafe_allow_html=True)

if competency < 0.55:
    st.error("🚨 High Skill Gap — learner requires foundational reinforcement")
elif struggle > 0.6:
    st.warning("⚠ High Struggle Score — support intervention recommended")
elif velocity < 0:
    st.warning("⚠ Negative Learning Velocity — declining performance trend")
else:
    st.success("✅ Positive Progress — learner performance improving")

# PROGRESSION TREND VISUAL
st.markdown('<div class="section-header"><h3>📈 Learning Progress Trend</h3></div>', unsafe_allow_html=True)

st.markdown('<div class="chart-container">', unsafe_allow_html=True)

# Create enhanced plotly chart
trend_data = u[["competency_level", "learning_velocity", "struggle_score"]].reset_index(drop=True)
trend_data.index.name = "Session"

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=trend_data.index, y=trend_data["competency_level"],
    mode='lines+markers',
    name='Competency',
    line=dict(color='#667eea', width=3),
    marker=dict(size=8)
))

fig.add_trace(go.Scatter(
    x=trend_data.index, y=trend_data["learning_velocity"],
    mode='lines+markers',
    name='Velocity',
    line=dict(color='#10b981', width=3),
    marker=dict(size=8)
))

fig.add_trace(go.Scatter(
    x=trend_data.index, y=trend_data["struggle_score"],
    mode='lines+markers',
    name='Struggle',
    line=dict(color='#f59e0b', width=3),
    marker=dict(size=8)
))

fig.update_layout(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    xaxis=dict(title="Session", gridcolor='#e5e7eb'),
    yaxis=dict(title="Score", gridcolor='#e5e7eb'),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    hovermode='x unified'
)

st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# RECOMMENDATION SECTION
st.markdown('<div class="section-header"><h3>📚 Personalized Course Recommendations</h3></div>', unsafe_allow_html=True)

# Detect available DB schema
cols = pd.read_sql("PRAGMA table_info(learning_recommendations)", engine)["name"].tolist()

select_cols = ["course_title", "reason", "confidence", "created_at"]
if "skill_name" in cols:
    select_cols.insert(1, "skill_name")

query = f"""
SELECT {", ".join(select_cols)}
FROM learning_recommendations
WHERE user_id = ?
ORDER BY confidence DESC, created_at DESC
"""

recs = pd.read_sql(query, engine, params=(user_id,))

# RENDER RECOMMENDATIONS
if recs.empty:
    st.info("ℹ No recommendations generated yet for this learner.")
else:
    for idx, r in recs.iterrows():
        confidence_color = "#10b981" if r.confidence > 0.7 else "#f59e0b" if r.confidence > 0.5 else "#ef4444"
        
        st.markdown(f"""
        <div class="rec-card">
            <div class="rec-title">🎓 {r.course_title}</div>
            {"<div class='rec-skill'>🧩 " + str(r.skill_name) + "</div>" if "skill_name" in recs.columns else ""}
            <div>
                <span class="rec-confidence" style="background: {confidence_color};">
                    Confidence: {round(float(r.confidence), 3)}
                </span>
                <span class="rec-timestamp">Generated: {r.created_at}</span>
            </div>
            <div class="rec-reason">{r.reason}</div>
        </div>
        """, unsafe_allow_html=True)

# Footer
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: rgba(255,255,255,0.7); padding: 1rem;">
    <small>Powered by Learning Path Intelligence Engine</small>
</div>
""", unsafe_allow_html=True)