import plotly.express as px


def score_trend(df):

    avg = (
        df.groupby("interview_id")["score"]
        .mean()
        .reset_index()
    )

    fig = px.line(
        avg,
        x="interview_id",
        y="score",
        markers=True
    )

    fig.update_traces(
        line_width=4,
        marker_size=10
    )

    fig.update_layout(

        title="📈 Interview Performance",

        template="plotly_white",

        height=420,

        hovermode="x unified",

        xaxis_title="Interview",

        yaxis_title="Average Score",

        font=dict(size=15)
    )

    return fig


def weakness_chart(df):

    weak = (
        df["weakness"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    weak.columns = [
        "Weakness",
        "Count"
    ]

    fig = px.bar(

        weak,

        x="Count",

        y="Weakness",

        orientation="h",

        text="Count"
    )

    fig.update_layout(

        title="🔥 Top Weaknesses",

        template="plotly_white",

        height=420,

        yaxis=dict(
            categoryorder="total ascending"
        )
    )

    return fig

def score_distribution(df):

    fig = px.histogram(

        df,

        x="score",

        nbins=10,

        title="🎯 Score Distribution"
    )

    fig.update_layout(

        template="plotly_white",

        height=420
    )

    return fig

import plotly.express as px


def skill_scores_chart(df):

    scores = (

        df.groupby("skill")["score"]

        .mean()

        .reset_index()

    )

    fig = px.bar(

        scores,

        x="skill",

        y="score",

        text="score",

        title="Average Score by Skill"

    )

    fig.update_layout(

        xaxis_title="Skill",

        yaxis_title="Average Score"

    )

    return fig

def skill_distribution(df):

    counts = (

        df["skill"]

        .value_counts()

        .reset_index()

    )

    counts.columns = [

        "skill",

        "count"

    ]

    fig = px.pie(

        counts,

        names="skill",

        values="count",

        title="Interview Skill Distribution"

    )

    return fig

import plotly.graph_objects as go


def skill_radar_chart(df):

    if df.empty:
        return go.Figure()

    # Average score for each skill
    skills = (
        df.groupby("skill")["score"]
        .mean()
        .round(2)
    )

    categories = skills.index.tolist()
    values = skills.values.tolist()

    # Close the radar chart
    categories.append(categories[0])
    values.append(values[0])

    fig = go.Figure()

    fig.add_trace(
        go.Scatterpolar(
            r=values,
            theta=categories,
            fill="toself",
            name="Average Score"
        )
    )

    fig.update_layout(

        polar=dict(

            radialaxis=dict(

                visible=True,

                range=[0, 10]

            )

        ),

        showlegend=False,

        title="Skill Performance Radar",

        font=dict(
            size=16
        ),

        height=600
    )

    return fig