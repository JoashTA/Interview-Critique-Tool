from openai import OpenAI
import os
import json
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url=os.getenv("AZURE_OPENAI_LLM_URL")
)


def classify_skill(question):

    prompt = f"""
Classify the interview question into ONE skill.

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

Return JSON only.

Example:

{{
    "skill":"Backend"
}}

Question:

{question}
"""

    response = client.chat.completions.create(

        model="gpt-4.1-mini",

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    result = json.loads(
        response.choices[0].message.content
    )

    return result["skill"]