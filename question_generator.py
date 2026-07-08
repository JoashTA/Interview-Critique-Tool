r"""from openai import OpenAI
from dotenv import load_dotenv
import os
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_LLM_URL")
)


def generate_questions(resume_text):

    prompt = f
Resume:

{resume_text}

Generate 5 interview questions based on this resume.

Rules:
- Return only the questions, nothing else.
- One question per line.
- No numbering, no bullet points, no prefixes.
- No blank lines between questions.


    response = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    raw = (
        response
        .choices[0]
        .message
        .content
    )

    questions = []

    for line in raw.split("\n"):

        line = line.strip()

        if not line:
            continue

        # Strip leading numbering like "1." "1)" "Q1."
        line = re.sub(
            r"^[\d]+[.)]\s*",
            "",
            line
        )

        # Strip leading bullet chars
        line = re.sub(
            r"^[-*•]\s*",
            "",
            line
        )

        line = line.strip()

        if line:
            questions.append(line)

    return questions"""
from openai import OpenAI
from dotenv import load_dotenv
import os
import re
import json

load_dotenv()

client = OpenAI(
    api_key=os.getenv(
        "AZURE_OPENAI_API_KEY"
    ),
    base_url=os.getenv(
        "AZURE_OPENAI_LLM_URL"
    )
)
print(os.getenv("AZURE_OPENAI_LLM_URL"))


def generate_questions(resume_text):

    prompt = f"""
Resume:

{resume_text}

Generate 5 interview questions based on this resume.

For each question, also classify the primary skill being tested.

Possible skills:

- Communication
- Leadership
- Behavioural
- Python
- Java
- C++
- SQL
- Database
- System Design
- Data Structures
- Algorithms
- Backend
- Frontend
- DevOps
- Cloud
- AI/ML
- OOP
- Problem Solving
- Testing
- API Development
- Security

Return ONLY valid JSON.
Do NOT use markdown.

Do NOT wrap the JSON inside ```json blocks.

Return only the JSON array.

Example:

[
    {{
        "question":"Tell me about yourself.",
        "skill":"Behavioural"
    }},
    {{
        "question":"Explain REST APIs.",
        "skill":"Backend"
    }}
]
"""
    response = client.responses.create(
        model=os.getenv("AZURE_GPT_DEPLOYMENT"),
        input=prompt
    )

    print(response)

    raw = response.output_text

    print("RAW OUTPUT:")
    print(raw)

    try:

        questions = json.loads(raw)

        return questions

    except json.JSONDecodeError:

        print("Invalid JSON returned:")
        print(raw)

        return []