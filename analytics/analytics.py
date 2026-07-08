import sqlite3
import pandas as pd

DB_PATH = "interview.db"


# ------------------------------------------
# Database Connection
# ------------------------------------------

def get_connection():

    return sqlite3.connect(DB_PATH)


# ------------------------------------------
# Load Question Logs
# ------------------------------------------

def load_data():

    conn = get_connection()

    df = pd.read_sql_query(
        """
        SELECT *
        FROM interview_logs
        ORDER BY created_at
        """,
        conn
    )

    conn.close()

    return df


# ------------------------------------------
# Load Interview Summary
# ------------------------------------------

def load_interviews():

    conn = get_connection()

    df = pd.read_sql_query(
        """
        SELECT *

        FROM interviews

        ORDER BY interview_id DESC
        """,
        conn
    )

    conn.close()

    return df


# ------------------------------------------
# Load One Interview
# ------------------------------------------

def load_interview_details(interview_id):

    conn = get_connection()

    df = pd.read_sql_query(
        """
        SELECT *

        FROM interview_logs

        WHERE interview_id=?

        ORDER BY id
        """,
        conn,
        params=(interview_id,)
    )

    conn.close()

    return df


# ------------------------------------------
# Search Interviews
# ------------------------------------------

def search_interviews(df, search):

    if search == "":
        return df

    search = search.lower()

    return df[
        df["resume_name"]
        .fillna("")
        .str.lower()
        .str.contains(search)
    ]


# ------------------------------------------
# Filter By Score
# ------------------------------------------

def filter_by_score(

        df,

        minimum,

        maximum

):

    return df[
        (df["average_score"] >= minimum)
        &
        (df["average_score"] <= maximum)
    ]


# ------------------------------------------
# Filter By Date
# ------------------------------------------

def filter_by_date(

        df,

        start,

        end

):

    df["started_at"] = pd.to_datetime(
        df["started_at"]
    )

    return df[
        (df["started_at"] >= start)
        &
        (df["started_at"] <= end)
    ]


# ------------------------------------------
# Dashboard Metrics
# ------------------------------------------

def total_interviews(df):

    return len(df)


def total_questions(df):

    return len(load_data())


def average_score(df):

    if len(df) == 0:
        return 0

    score = df["average_score"].fillna(0).mean()

    if pd.isna(score):
        return 0

    return round(score, 2)


def highest_score(df):

    if len(df) == 0:
        return 0

    return round(
        df["average_score"].max(),
        2
    )


def lowest_score(df):

    if len(df) == 0:
        return 0

    return round(
        df["average_score"].min(),
        2
    )


def average_followups(df):

    if len(df) == 0:
        return 0

    return round(
        df["total_followups"].mean(),
        2
    )

def average_skill_scores(df):

    return (

        df.groupby("skill")["score"]

        .mean()

        .sort_values(

            ascending=False

        )

    )

def strongest_skill(df):

    skills = average_skill_scores(df)

    if skills.empty:

        return "-", 0

    return (

        skills.index[0],

        round(skills.iloc[0], 2)

    )

def weakest_skill(df):

    skills = average_skill_scores(df)

    if skills.empty:

        return "-", 0

    return (

        skills.index[-1],

        round(skills.iloc[-1], 2)

    )

def total_skills(df):

    return df["skill"].nunique()

def best_skill_score(df):

    skills = average_skill_scores(df)

    if skills.empty:
        return 0

    return round(skills.max(), 2)

# ------------------------------------------
# Latest Interviews
# ------------------------------------------

def latest_interviews(df):

    return df.head(10)

from collections import Counter


def generate_ai_summary(logs_df, interviews_df):

    if logs_df.empty or interviews_df.empty:
        return [
            "No interview data available yet."
        ]

    summary = []

    # -----------------------------
    # Interview count
    # -----------------------------
    summary.append(
        f"Completed {len(interviews_df)} interview(s)."
    )

    # -----------------------------
    # Average score
    # -----------------------------
    avg = round(logs_df["score"].mean(), 2)

    summary.append(
        f"Overall average score is {avg}/10."
    )

    # -----------------------------
    # Strongest skill
    # -----------------------------
    skill_scores = logs_df.groupby("skill")["score"].mean()

    strongest = skill_scores.idxmax()

    summary.append(
        f"Strongest skill is {strongest}."
    )

    # -----------------------------
    # Weakness frequency
    # -----------------------------
    weakness_counter = Counter()

    for weakness in logs_df["weakness"]:

        if weakness and weakness.strip():

            weakness_counter[weakness.strip()] += 1

    if weakness_counter:

        weak, count = weakness_counter.most_common(1)[0]

        summary.append(
            f'"{weak}" appeared in {count} interview question(s).'
        )

    # -----------------------------
    # Followups
    # -----------------------------
    followups = logs_df["followup"].fillna("")

    followup_count = sum(
        f.strip() != ""
        for f in followups
    )

    summary.append(
        f"{followup_count} follow-up question(s) were generated."
    )

    # -----------------------------
    # Improvement
    # -----------------------------
    interview_scores = (
        logs_df.groupby("interview_id")["score"]
        .mean()
        .sort_index()
    )

    if len(interview_scores) >= 2:

        first = interview_scores.iloc[0]
        last = interview_scores.iloc[-1]

        if last > first:

            summary.append(
                f"Performance improved from {first:.1f} to {last:.1f}."
            )

        elif last < first:

            summary.append(
                f"Performance dropped from {first:.1f} to {last:.1f}."
            )

        else:

            summary.append(
                "Performance has remained consistent."
            )

    return summary