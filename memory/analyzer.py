import re
from collections import Counter


def analyze_memories(memory_text, current_skill):
    """
    Analyze retrieved interview memories and return a structured profile.
    """

    profile = {

        "history": {
            "previous_attempts": 0,
            "average_score": 0,
            "best_score": 0,
            "worst_score": 0
        },

        "skills": {
            "current_skill": current_skill,
            "skill_attempts": 0
        },

        "weaknesses": {
            "recurring": {},
            "latest": "",
            "most_common": ""
        },

        "followups": {
            "asked_before": [],
            "count": 0
        }

    }

    if memory_text == "No previous interview history.":
        return profile

    # -----------------------------
    # Scores
    # -----------------------------

    scores = [
        int(x)
        for x in re.findall(
            r"Score:\s*(\d+)",
            memory_text
        )
    ]

    if scores:

        profile["history"]["previous_attempts"] = len(scores)

        profile["history"]["average_score"] = round(
            sum(scores) / len(scores),
            2
        )

        profile["history"]["best_score"] = max(scores)

        profile["history"]["worst_score"] = min(scores)

        profile["skills"]["skill_attempts"] = len(scores)

    # -----------------------------
    # Weaknesses
    # -----------------------------

    weaknesses = re.findall(
        r"Weakness:\s*(.*)",
        memory_text
    )

    weaknesses = [
        w.strip()
        for w in weaknesses
        if w.strip()
    ]

    weakness_counter = Counter(weaknesses)

    profile["weaknesses"]["recurring"] = dict(
        weakness_counter
    )

    if weaknesses:

        profile["weaknesses"]["latest"] = weaknesses[-1]

        profile["weaknesses"]["most_common"] = (
            weakness_counter.most_common(1)[0][0]
        )

    # -----------------------------
    # Followups
    # -----------------------------

    followups = re.findall(
        r"Followup:\s*(.*)",
        memory_text
    )

    followups = [
        f.strip()
        for f in followups
        if f.strip()
    ]

    profile["followups"]["asked_before"] = followups

    profile["followups"]["count"] = len(followups)

    return profile