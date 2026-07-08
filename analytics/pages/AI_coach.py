import streamlit as st

from analytics import load_data
from ai_summary import generate_ai_summary

st.set_page_config(
    page_title="AI Coach",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Interview Coach")

df = load_data()

if df.empty:

    st.warning("No interview history found.")

    st.stop()


@st.cache_data(ttl=300)
def load_summary(df):

    return generate_ai_summary(df)


with st.spinner("Analyzing interview history..."):

    summary = load_summary(df)


c1, c2, c3 = st.columns(3)

c1.metric(
    "Overall Rating",
    summary["overall_rating"]
)

c2.metric(
    "Interview Readiness",
    summary["interview_readiness"]
)

c3.metric(
    "Overall Score",
    f'{summary["overall_score"]}/10'
)

st.divider()

st.subheader("📚 Personalized Study Plan")

for item in summary["study_plan"]:

    st.success(item)


c1, c2 = st.columns(2)

with c1:

    st.subheader("🏆 Strengths")

    if summary["strengths"]:

        for strength in summary["strengths"]:

            st.success(strength)

    else:

        st.info("No strengths identified yet.")


with c2:

    st.subheader("📉 Weaknesses")

    if summary["weaknesses"]:

        for weakness in summary["weaknesses"]:

            st.error(weakness)

    else:

        st.success("No weaknesses identified.")


st.divider()

st.subheader("🎯 Recommendation")

st.info(summary["recommendation"])

st.divider()

st.subheader("📚 Next Interview Focus")

st.success(summary["next_focus"])