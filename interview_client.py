import requests


def interview_started():

    response = requests.get(
        "http://localhost:5000/interview_status"
    )

    return response.json()["started"]


def get_questions():

    response = requests.get(
        "http://localhost:5000/get_questions"
    )

    return response.json()["questions"]