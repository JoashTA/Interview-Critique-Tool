import streamlit as st

from analytics import (
    load_interviews,
    total_interviews,
    total_questions,
    average_score,
    highest_score,
    lowest_score,
    average_followups,
    latest_interviews,
    load_data,
    load_interviews,
    strongest_skill,
    weakest_skill,
    total_skills,
    best_skill_score
)

from charts import (
    skill_scores_chart,
    skill_distribution,
    score_trend,
    weakness_chart,
    score_distribution

)
logs_df = load_data()

# Interview-level data
interviews_df = load_interviews()


from utils import (
    metric_card,
    inject_css,
    section
)

st.set_page_config(
    page_title="Interview Analytics",
    page_icon="📊",
    layout="wide"
)

inject_css()

df = load_interviews()

# ---------------- Sidebar ----------------

st.sidebar.title("📊 Interview Analytics")

st.sidebar.success("Dashboard v1")


st.sidebar.divider()


# ---------------- Header ----------------

st.title("📊 Interview Analytics Dashboard")

st.caption(
    "AI-powered interview performance analytics"
)

st.divider()

# ---------------- KPI Cards ----------------

c1,c2,c3,c4,c5,c6 = st.columns(6)

c1.metric(
    "Interviews",
    total_interviews(interviews_df)
)

c2.metric(
    "Questions",
    total_questions(logs_df)
)

c3.metric(
    "Average Score",
    average_score(interviews_df)
)

c4.metric(
    "Highest Score",
    highest_score(interviews_df)
)

c5.metric(
    "Lowest Score",
    lowest_score(interviews_df)
)

c6.metric(
    "Average Followups",
    average_followups(interviews_df)
)

st.write("")

section("🎯 Skill Analytics")

c1, c2 = st.columns(2)

skill, score = strongest_skill(logs_df)

c1.metric(

    "🏆 Strongest Skill",

    skill,

    score

)

skill, score = weakest_skill(logs_df)

c2.metric(

    "📉 Weakest Skill",

    skill,

    score

)

section("📈 Average Score by Skill")

st.plotly_chart(

    skill_scores_chart(logs_df),

    use_container_width=True

)

section("🥧 Skill Distribution")

st.plotly_chart(
    skill_distribution(logs_df),
    use_container_width=True
)


c1, c2, c3, c4 = st.columns(4)

skill, score = strongest_skill(logs_df)

c1.metric(
    "🏆 Strongest",
    skill,
    score
)

skill, score = weakest_skill(logs_df)

c2.metric(
    "📉 Weakest",
    skill,
    score
)

c3.metric(
    "📚 Skills",
    total_skills(logs_df)
)

c4.metric(
    "⭐ Best Score",
    best_skill_score(logs_df)
)
# ---------------- Progress ----------------

st.subheader("📈 Overall Progress")

import pandas as pd

avg = average_score(df)

if pd.isna(avg):
    avg = 0

st.progress(float(avg) / 10)

st.caption(
    f"Average Interview Score : {avg}/10"
)   

st.write("")

# ---------------- AI Insight ----------------

st.markdown(
"""
<div class="insight">

<b>💡 Performance Insight</b>

<br><br>

You have completed multiple interview sessions.

The dashboard is now tracking your overall
performance across interviews.

As more interviews are completed,
AI-generated coaching and personalized
recommendations will appear here.

</div>
""",
unsafe_allow_html=True
)

st.write("")

# ---------------- Charts ----------------

left,right = st.columns(2)

with left:

    st.plotly_chart(
        score_trend(logs_df),
        use_container_width=True
    )

with right:

    st.plotly_chart(
        score_distribution(logs_df),
        use_container_width=True
    )

st.plotly_chart(

    weakness_chart(logs_df),

    use_container_width=True
)

# ---------------- Recent Interviews ----------------

st.subheader("📋 Recent Interviews")

recent = latest_interviews(interviews_df)

st.dataframe(

    recent,

    use_container_width=True,

    hide_index=True
)

st.divider()

st.caption(
    "Interview Critique Tool Analytics • Version 1.0"
)