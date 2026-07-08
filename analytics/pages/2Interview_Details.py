import streamlit as st
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT))
from ai_detector import detect_ai_answer


@st.cache_data
def analyze_answer(question, answer):
    return detect_ai_answer(question, answer)
from analytics import (

    load_interview_details

)

st.set_page_config(

    page_title="Interview Details",

    layout="wide"

)

if "selected_interview" not in st.session_state:

    st.warning(

        "No interview selected."

    )

    st.stop()

interview_id = st.session_state[

    "selected_interview"

]

logs = load_interview_details(

    interview_id

)

st.title(

    f"📄 Interview #{interview_id}"

)

for _, row in logs.iterrows():

    st.container(border=True)

    st.subheader(

        "❓ Question"

    )

    st.write(

        row["question"]

    )

    st.subheader(

        "🎤 Candidate Answer"

    )

    st.info(

        row["answer"]

    )

    st.metric(
    "Score",
    row["score"]
)

    st.subheader("⚠️ Weakness")

    st.warning(
        row["weakness"]
    )

    if row["followup"]:

        st.subheader("💡 Follow-up Question")

        st.info(row["followup"])
        st.subheader("🤖 AI Assistance Analysis")

    ai_analysis = analyze_answer(
        row["question"],
        row["answer"]
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "🤖 AI Probability",
        f"{ai_analysis['ai_probability']}%"
    )

    col2.metric(
        "🎯 Confidence",
        ai_analysis["confidence"]
    )

    st.info(
        ai_analysis["reason"]
    )

    signals = ai_analysis["signals"]

    st.write("### Signals")

    for key, value in signals.items():

        icon = "✅" if value else "❌"

        st.write(
            f"{icon} {key.replace('_',' ').title()}"
        )

    st.divider()

    st.divider()



