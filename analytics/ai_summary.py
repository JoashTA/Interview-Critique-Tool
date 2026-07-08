from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = OpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url=os.getenv("AZURE_OPENAI_LLM_URL")
)


def generate_ai_summary(df):

    history = ""

    for _, row in df.iterrows():

        history += f"""
Question:
{row["question"]}

Skill:
{row["skill"]}

Score:
{row["score"]}

Weakness:
{row["weakness"]}

-------------------------

"""

    prompt = f"""
You are an expert Senior Technical Interview Coach.

Below is the complete interview history of a candidate.

Interview History

{history}

Your task is to analyze the candidate's overall interview performance.

Look for:

• recurring strengths

• recurring weaknesses

• communication quality

• technical depth

• consistency

• confidence

• improvement opportunities

• interview readiness

Return ONLY valid JSON.

Do NOT explain.

Return exactly this structure.

{{
    "overall_rating":"Excellent | Good | Average | Needs Improvement",

    "overall_score":0,

    "interview_readiness":"Ready | Almost Ready | Needs Practice",

    "strengths":[
    ],

    "weaknesses":[
    ],

    "recommendation":"",

    "next_focus":"",

    "practice_questions":[
    ],

    "study_plan":[
    ]
}}
"""

    response = client.responses.create(

        model=os.getenv("AZURE_GPT_DEPLOYMENT"),

        input=prompt

    )

    try:

        return json.loads(
            response.output_text
        )

    except json.JSONDecodeError:

        print(response.output_text)

        return {

            "overall_rating":"Unknown",

            "overall_score":0,

            "interview_readiness":"Unknown",

            "strengths":[],

            "weaknesses":[],

            "recommendation":"",

            "next_focus":"",

            "practice_questions":[],

            "study_plan":[]

        }