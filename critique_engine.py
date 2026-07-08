"""from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_LLM_URL")
)


def critique_answer(
    interview_id,
    question,
    answer
):

    prompt = f
You are an expert technical interviewer.

Question:
{question}

Candidate Answer:
{answer}

Evaluate the answer.

Rules:

1. Score from 1 to 10.

2. Score the answer relative to the specific question asked.

3. Do not penalize candidates for omitting details that were not required by the question.

4. If the question is about a project:
   - evaluate architecture
   - implementation details
   - technologies used
   - problem solving

5. If the question is technical:
   - evaluate correctness
   - clarity
   - understanding

6. If the question is behavioral:
   - evaluate communication
   - reasoning
   - decision making

7. If score >= 6:
   - followup must be an empty string.

8. If score < 6:
   - weakness must be ONE short sentence.
   - maximum 10 words.
   - no paragraphs.
   - no explanations.
   - generate ONE concise follow-up question.
   - maximum 10 words.

9. Be critical but professional.

10. Return ONLY JSON. No markdown, no backticks, no explanation.

Output format:

{{
    "score": 5,
    "weakness": "Missing implementation details.",
    "followup": "How did you implement it?"
}}


    try:

        response = client.chat.completions.create(
            model="gpt-5",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response_text = (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

        print("-" * 50)
        print("Raw critique response:")
        print(response_text)

        response_text = re.sub(
            r"^```json\s*",
            "",
            response_text,
            flags=re.MULTILINE
        )

        response_text = re.sub(
            r"^```\s*",
            "",
            response_text,
            flags=re.MULTILINE
        )

        response_text = re.sub(
            r"```\s*$",
            "",
            response_text,
            flags=re.MULTILINE
        )

        response_text = response_text.strip()

        result = json.loads(response_text)

        return result

    except Exception as e:

        print(
            f"\nParsing Error: {e}"
        )

        return {
            "score": 0,
            "weakness": "Unable to evaluate answer.",
            "followup": ""
        }"""

from memory.analyzer import analyze_memories
from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

client = OpenAI(
    api_key=os.getenv(
        "AZURE_OPENAI_API_KEY"
    ),
    base_url=os.getenv(
        "AZURE_OPENAI_LLM_URL"
    )
)

def evaluate_answer(question, answer):

    prompt = f"""
You are a Senior Technical Interviewer with over 20 years of experience interviewing candidates.

Your task is to evaluate the candidate's answer to the question below.

Base your evaluation only on the question and answer provided in this request.

Do not use any external context.

Focus only on the current interview response.

=========================================================
QUESTION
=========================================================

{question}

=========================================================
CANDIDATE ANSWER
=========================================================

{answer}

=========================================================
GENERAL SCORING PRINCIPLES
=========================================================

Evaluate like an experienced human interviewer.

Reward correct information BEFORE looking for missing details.

A candidate should NOT lose marks simply because they gave a concise answer.

Only deduct marks for information explicitly requested in the question.

Do NOT invent expectations.

Do NOT assume the candidate should mention concepts that were never asked.

Technical correctness is more important than answer length.

Interview answers typically last between 30 seconds and 2 minutes.

Do not expect a complete lecture.

A concise but technically correct answer deserves a good score.

Depth should only affect the Depth category.

Specificity should only affect the Specificity category.

Communication should only affect the Communication category.

Missing examples should NOT reduce Technical Accuracy.

Missing implementation details should NOT reduce Technical Accuracy unless explicitly requested.

Never reduce Technical Accuracy because an answer is short.

Never reduce Completeness because every possible detail was not mentioned.

Only penalize categories directly affected.

=========================================================
SCORING RUBRIC
=========================================================

Relevance
10 Marks

Technical Accuracy
20 Marks

Completeness
15 Marks

Practical Experience
15 Marks

Problem Solving
10 Marks

Specificity
10 Marks

Communication
10 Marks

Confidence
5 Marks

Depth
5 Marks

=========================================================
SCORING GUIDE
=========================================================

9-10
Outstanding.
Accurate.
Complete.
Professional interview answer.

7-8.9
Strong answer.
Technically correct.
Minor improvements possible.

5-6.9
Partially correct.
Important details missing.

3-4.9
Weak answer.
Limited understanding.

0-2.9
Incorrect.
Mostly irrelevant.
No meaningful answer.

Scores below 4 should ONLY be used when the answer is:

• Factually incorrect

• Completely irrelevant

• Extremely incomplete

• Essentially no answer

A technically correct answer should almost never receive below 6.

=========================================================
WEAKNESS GENERATION RULES
=========================================================

Weaknesses should be constructive.

Never insult the candidate.

Never exaggerate mistakes.

Instead of saying:

"No implementation."

Say:

"The explanation is technically correct but would be stronger with implementation details."

Instead of saying:

"No metrics."

Say:

"The answer would be stronger if supported with measurable outcomes."

Weaknesses should describe opportunities for improvement.

=========================================================
FOLLOWUP DECISION
=========================================================

needs_followup = true only if

overall_score < 6

Otherwise

needs_followup = false

Do NOT generate a followup question.

=========================================================
OUTPUT
=========================================================

Return ONLY valid JSON.

{{
    "scores":
    {{
        "relevance":0,
        "technical_accuracy":0,
        "completeness":0,
        "practical_experience":0,
        "problem_solving":0,
        "specificity":0,
        "communication":0,
        "confidence":0,
        "depth":0
    }},

    "overall_score":0.0,

    "strengths":[
        "",
        ""
    ],

    "improvements":[
        "",
        ""
    ],

    "weakness":"",

    "summary":"",

    "needs_followup":true
}}
"""

    response = client.responses.create(
        model=os.getenv("AZURE_GPT_DEPLOYMENT"),
        input=prompt
    )

    response_text = response.output_text.strip()

    response_text = re.sub(r"^```json\s*", "", response_text)
    response_text = re.sub(r"^```\s*", "", response_text)
    response_text = re.sub(r"```\s*$", "", response_text)

    result = json.loads(response_text)

    scores = result["scores"]

    overall = (

        scores["relevance"]

        + scores["technical_accuracy"]

        + scores["completeness"]

        + scores["practical_experience"]

        + scores["problem_solving"]

        + scores["specificity"]

        + scores["communication"]

        + scores["confidence"]

        + scores["depth"]

    )

    result["score"] = round(overall / 10, 2)

    if result["score"] < 6:
        result["needs_followup"] = True
    else:
        result["needs_followup"] = False

    if result.get("improvements"):

        result["weakness"] = result["improvements"][0]

    else:

        result["weakness"] = ""

    return result

def generate_followup(
    question,
    answer,
    weakness,
    memory
):

    profile = analyze_memories(
        memory,
        current_skill=""
    )

    prompt = f"""
You are an experienced interviewer.

The candidate has ALREADY been scored.

DO NOT evaluate again.

DO NOT change the score.

--------------------------------------------------
CURRENT QUESTION
--------------------------------------------------

{question}

--------------------------------------------------
CURRENT ANSWER
--------------------------------------------------

{answer}

--------------------------------------------------
CURRENT WEAKNESS
--------------------------------------------------

{weakness}

--------------------------------------------------
PREVIOUS INTERVIEW HISTORY
--------------------------------------------------

{memory}

--------------------------------------------------
MEMORY ANALYSIS
--------------------------------------------------

{profile}

--------------------------------------------------
YOUR JOB
--------------------------------------------------

1. Identify whether the weakness is recurring.

2. If it is recurring,
mention it naturally.

3. Generate ONE follow-up question.

4. The follow-up should help the candidate
improve their weakest area.

Only generate a follow-up question.

Do not include another evaluation or score.

--------------------------------------------------
OUTPUT
--------------------------------------------------

Return ONLY JSON.

{{
    "recurring_weakness":"",
    "followup":""
}}
"""

    response = client.responses.create(
        model=os.getenv("AZURE_GPT_DEPLOYMENT"),
        input=prompt
    )

    response_text = response.output_text.strip()

    response_text = re.sub(r"^```json\s*", "", response_text)
    response_text = re.sub(r"^```\s*", "", response_text)
    response_text = re.sub(r"```\s*$", "", response_text)

    result = json.loads(response_text)

    return result


def critique_answer(
    interview_id,
    question,
    answer,
    memory
):

    evaluation = evaluate_answer(
        question,
        answer
    )

    followup = {
        "recurring_weakness": "",
        "followup": ""
    }

    if evaluation["score"] < 6:

        followup = generate_followup(
            question,
            answer,
            evaluation["weakness"],
            memory
        )

    evaluation["followup"] = followup["followup"]
    evaluation["recurring_weakness"] = followup["recurring_weakness"]

    return evaluation

    