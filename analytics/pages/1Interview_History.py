import streamlit as st

from analytics import (

    load_interviews

)

from components.interview_card import (

    interview_card

)

st.set_page_config(

    page_title="Interview History",

    layout="wide"

)

st.title(

    "📋 Interview History"

)

df = load_interviews()

search = st.text_input(

    "🔍 Search Resume"

)

if search:

    df = df[

        df["resume_name"]

        .fillna("")

        .str.contains(

            search,

            case=False

        )

    ]

status = st.selectbox(

    "Status",

    [

        "All",

        "Completed",

        "Ended Early",

        "In Progress"

    ]

)

st.divider()

for _, interview in df.iterrows():

    clicked = interview_card(

        interview

    )

    if clicked:

        st.session_state[

            "selected_interview"

        ] = interview["interview_id"]

        st.switch_page(

            "pages/2Interview_Details.py"

        )