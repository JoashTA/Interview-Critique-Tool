from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = OpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    base_url=os.getenv("AZURE_OPENAI_LLM_URL")
)


def validate_resume(document_text):

    prompt = f"""
You are an expert document classifier.

Determine whether the following document is a professional resume or CV.

A valid resume generally contains:
- Contact Information
- Education
- Work Experience
- Skills
- Projects
- Certifications
- Achievements

If it is NOT a resume,
identify what type of document it is.

Return ONLY valid JSON.

Example:

{{
    "is_resume": true,
    "confidence": 0.99,
    "document_type": "Resume",
    "reason": "Contains education, work experience, projects and skills."
}}

Document:

{document_text}
"""

    response = client.responses.create(
        model=os.getenv("AZURE_GPT_DEPLOYMENT"),
        input=prompt
    )

    raw = response.output_text

    print("VALIDATOR OUTPUT:")
    print(raw)

    try:

        return json.loads(raw)

    except json.JSONDecodeError:

        print("Invalid JSON from validator.")

        return {
            "is_resume": False,
            "confidence": 0,
            "document_type": "Unknown",
            "reason": "Validator returned invalid JSON."
        }