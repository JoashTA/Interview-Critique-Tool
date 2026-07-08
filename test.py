from question_generator import generate_questions

resume = """
Software Engineer skilled in Python, Flask,
REST APIs, Docker and SQL.
"""

questions = generate_questions(resume)

print(questions)