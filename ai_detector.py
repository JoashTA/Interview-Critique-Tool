import json
import re
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv(
        "AZURE_OPENAI_API_KEY"
    ),
    base_url=os.getenv(
        "AZURE_OPENAI_LLM_URL"
    )
)


def detect_ai_answer(question, answer):
    prompt = f"""

You are an AI Interview Integrity Analyzer.

Your task is NOT to determine whether an answer is AI-generated.

Instead estimate the likelihood that the answer was assisted by AI.

Question

{question}

Candidate Answer

{answer}

------------------------------------------------

Evaluate the following signals.

1. Generic Language

Does the answer use textbook phrases?

Examples

"It is important..."

"I would..."

"Communication is key..."

without concrete evidence.

Return true or false.

------------------------------------------------

2. Personal Examples

Does the candidate describe

their own experience

their own project

their own mistake

their own achievement

Return true or false.

------------------------------------------------

3. Resume Consistency

Does the answer appear consistent with the resume?

Return true or false.

------------------------------------------------

4. Overly Polished

Is the answer unnaturally perfect?

Perfect grammar

Perfect structure

Perfect transitions

No hesitation

Return true or false.

------------------------------------------------

5. Hallucination

Does the answer contain claims that appear unsupported or inconsistent?

Return true or false.

------------------------------------------------

Estimate

AI Probability

0-100

Return ONLY JSON.

{{
    "ai_probability":0,

    "confidence":"Low",

    "signals":{{

        "generic_language":false,

        "personal_examples":false,

        "resume_consistency":true,

        "overly_polished":false,

        "hallucination":false

    }},

    "reason":""
}}
"""
    response = client.responses.create(
        model=os.getenv("AZURE_GPT_DEPLOYMENT"),
        input=prompt
    )

    response_text = response.output_text.strip()

    response_text = re.sub(r"^```json", "", response_text)
    response_text = re.sub(r"```$", "", response_text)

    return json.loads(response_text)