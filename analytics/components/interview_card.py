import streamlit as st

from utils import format_duration


def interview_card(interview):

    score = interview["average_score"]

    if score is None:

        score = "-"

        color = "#9ca3af"

    elif score >= 8:

        color = "#22c55e"

    elif score >= 6:

        color = "#f59e0b"

    else:

        color = "#ef4444"

    if interview["ended_early"] == 1:

        status = "🔴 Ended Early"

    elif interview["average_score"] is None:

        status = "🟡 In Progress"

    else:

        status = "🟢 Completed"

    st.container(border=True)

    c1, c2 = st.columns([4,1])

    with c1:

        st.subheader(
            f"📄 Interview #{interview['interview_id']}"
        )

        st.write(
            f"**Resume:** {interview['resume_name']}"
        )

        st.write(
            f"**Status:** {status}"
        )

        st.write(
            f"**Started:** {interview['started_at']}"
        )

    with c2:

        st.markdown(
            f"""
            <h1 style="color:{color};text-align:center;">
            {score}
            </h1>
            """,
            unsafe_allow_html=True
        )

    c3, c4, c5 = st.columns(3)

    c3.metric(
        "Questions",
        interview["total_questions"]
    )

    c4.metric(
        "Followups",
        interview["total_followups"]
    )

    duration = interview.get("duration", None)

    c5.metric(
        "Duration",
        format_duration(duration)
    )

    return st.button(

        "📄 View Details",

        key=interview["interview_id"]
    )