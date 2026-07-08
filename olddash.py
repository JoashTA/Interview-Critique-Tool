import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Interview Analytics",
    layout="wide" hhh
)

st.title("Interview Analytics Dashboard")

conn = sqlite3.connect("interview.db")

df = pd.read_sql_query(
    "SELECT * FROM interview_ logs",
    conn
)

st.subheader("Interview Records")

st.dataframe(
    df,
    use_container_width=True
)

if len(df) > 0:

    avg_score = round(
        df["score"].mean(),
        2
    )

    st.metric(
        "Average Score",
        avg_score
    )

    st.subheader("Score Distribution")

    st.bar_chart(
        df["score"]
    )

    st.subheader(
        "Common Weaknesses"
    )

    weaknesses = (
        df["weakness"]
        .value_counts()
        .head(10)
    )

    st.dataframe(
        weaknesses
    )

conn.close()