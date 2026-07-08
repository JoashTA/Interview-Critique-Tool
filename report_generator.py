from database import (
    get_logs_by_interview_id,
    get_latest_interview_id
)


def generate_report(ended_early=False):

    latest_id = (
        get_latest_interview_id()
    )

    if latest_id is None:
        return "No interview data found."

    logs = get_logs_by_interview_id(
        latest_id
    )

    if not logs:
        return "No interview data found."

    report = ""

    total_score = 0

    weaknesses = []

    for log in logs:

        total_score += log[4]

        if log[5]:
            weaknesses.append(log[5])

    average_score = round(
        total_score / len(logs),
        2
    )

    report += "INTERVIEW REPORT\n"
    report += "=" * 60 + "\n\n"

    if ended_early:
        report += (
            "NOTE: Interview ended early "
            "due to low performance.\n\n"
        )

    report += (
        f"Overall Score: {average_score}/10\n\n"
    )

    report += "Areas For Improvement:\n"

    if weaknesses:

        for weakness in weaknesses:
            report += f"- {weakness}\n"

    else:

        report += "- None\n"

    report += "\n"
    report += "=" * 60 + "\n"
    report += "\nQUESTION-WISE FEEDBACK\n\n"

    for log in logs:

        report += f"Question:\n{log[2]}\n\n"
        report += f"Answer:\n{log[3]}\n\n"
        report += f"Score: {log[4]}/10\n\n"

        if log[5]:
            report += f"Weakness:\n{log[5]}\n\n"

        report += "-" * 60 + "\n\n"

    return report


def save_report(ended_early=False):

    report = generate_report(
        ended_early=ended_early
    )

    latest_id = get_latest_interview_id()

    filename = f"report_interview_{latest_id}.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Report saved to {filename}")

    return filename
