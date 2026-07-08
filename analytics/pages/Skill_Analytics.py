import streamlit as st
import pandas as pd

from analytics import load_data

import plotly.express as px
from charts import (
    skill_scores_chart,
    skill_distribution,
    score_trend,
    weakness_chart,
    score_distribution,
    skill_radar_chart
)

st.set_page_config(
    page_title="Skill Analytics",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 Skill Analytics")

df = load_data()

if df.empty:
    st.warning("No interview data available.")
    st.stop()

st.divider()

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Skills",
    df["skill"].nunique()
)

skill_avg = (
    df.groupby("skill")["score"]
    .mean()
)

strongest = skill_avg.idxmax()
weakest = skill_avg.idxmin()

c2.metric(
    "Strongest",
    strongest
)

c3.metric(
    "Weakest",
    weakest
)

c4.metric(
    "Best Score",
    int(df["score"].max())
)
st.subheader("🎯 Skill Radar")

st.plotly_chart(

    skill_radar_chart(df),

    use_container_width=True

)
st.subheader("📊 Average Score by Skill")

chart = (
    df.groupby("skill")["score"]
      .mean()
      .reset_index()
)

fig = px.bar(
    chart,
    x="skill",
    y="score",
    text_auto=".2f"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.subheader("📈 Skill Performance")

trend = (
    df.groupby(
        ["interview_id","skill"]
    )["score"]
    .mean()
    .reset_index()
)

fig = px.line(
    trend,
    x="interview_id",
    y="score",
    color="skill",
    markers=True
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.subheader("📋 Skill Summary")

summary = (
    df.groupby("skill")
    .agg(
        Average=("score","mean"),
        Highest=("score","max"),
        Lowest=("score","min"),
        Attempts=("score","count")
    )
    .round(2)
)

st.dataframe(
    summary,
    use_container_width=True
)

st.subheader("🏆 Detailed Skill Analysis")

skills = (
    df["skill"]
    .dropna()          # Remove None values
    .astype(str)       # Ensure everything is a string
    .unique()
)

for skill in sorted(skills):

    skill_df = df[df["skill"] == skill]

    with st.expander(skill):

        c1, c2 = st.columns(2)

        c1.metric(
            "Average",
            round(skill_df["score"].mean(),2)
        )

        c2.metric(
            "Attempts",
            len(skill_df)
        )

        c3, c4 = st.columns(2)

        c3.metric(
            "Highest",
            int(skill_df["score"].max())
        )

        c4.metric(
            "Lowest",
            int(skill_df["score"].min())
        )

        followups = (
            skill_df["followup"]
            .fillna("")
            .astype(str)
        )

        total_followups = (
            followups.str.strip() != ""
        ).sum()

        st.metric(
            "Follow-ups",
            total_followups
        )

        st.progress(
            skill_df["score"].mean()/10
        )

