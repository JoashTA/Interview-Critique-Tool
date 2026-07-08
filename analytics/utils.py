import streamlit as st
from textwrap import dedent
import math

def inject_css():

    st.markdown(
        """
        <style>

        /* Main page */
        .block-container{
            padding-top:2rem;
            padding-bottom:2rem;
            padding-left:2rem;
            padding-right:2rem;
        }

        /* Titles */
        h1{
            font-size:42px !important;
            font-weight:700 !important;
        }

        h2{
            font-size:30px !important;
            font-weight:600 !important;
        }

        h3{
            font-size:24px !important;
            font-weight:600 !important;
        }

        /* Normal text */
        p{
            font-size:18px !important;
        }

        label{
            font-size:17px !important;
        }

        span{
            font-size:17px !important;
        }

        /* Metric cards */
        [data-testid="stMetric"]{

            background-color:#1f2937;

            border-radius:15px;

            padding:20px;

            border:1px solid #374151;

            box-shadow:0px 2px 10px rgba(0,0,0,0.25);
        }

        [data-testid="stMetricLabel"]{

            font-size:18px !important;

            color:#d1d5db !important;

            font-weight:600;
        }

        [data-testid="stMetricValue"]{

            font-size:38px !important;

            color:white !important;

            font-weight:bold;
        }

        /* Tables */

        .stDataFrame{

            font-size:17px;

        }

        /* Sidebar */

        section[data-testid="stSidebar"] *{

            font-size:17px !important;

        }

        /* Buttons */

        .stButton>button{

            width:100%;

            border-radius:10px;

            font-size:17px;

            font-weight:600;

            padding:12px;

        }

        /* Expander */

        details summary{

            font-size:18px;

            font-weight:bold;

        }

        </style>
        """,
        unsafe_allow_html=True
    )
def metric_card(title, value):

    st.markdown(
        f"""
<div style="
background:#1f2937;
padding:20px;
border-radius:15px;
text-align:center;
">

<h4 style="color:white;">{title}</h4>

<h1 style="color:#4ade80;">
{value}
</h1>

</div>
""",
        unsafe_allow_html=True,
    )

def format_duration(seconds):

    if seconds is None:
        return "-"

    try:
        if math.isnan(float(seconds)):
            return "-"
    except (TypeError, ValueError):
        return "-"

    minutes = int(seconds) // 60
    seconds = int(seconds) % 60

    return f"{minutes}m {seconds}s"

def section(title):

    st.markdown(f"""
    <h2 style="
        margin-top:25px;
        margin-bottom:15px;
        color:#4F8BF9;
    ">
    {title}
    </h2>
    """,
    unsafe_allow_html=True)