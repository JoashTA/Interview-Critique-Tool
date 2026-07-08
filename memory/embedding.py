def build_document(

        question,

        answer,

        skill,

        score,

        weakness,

        followup

):

    return f"""
Question:
{question}

Answer:
{answer}

Skill:
{skill}

Score:
{score}

Weakness:
{weakness}

Followup:
{followup}
"""