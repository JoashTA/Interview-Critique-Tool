from flask import Flask,jsonify
from flask import request
from flask_cors import CORS
from resume_parser import parse_resume
from question_generator import generate_questions
import os
import time
from livekit import api as lk_api
from resume_validator import validate_resume
app = Flask(__name__)

CORS(app)

# ---------------------------------------------------------------------------
# Existing state (unchanged purpose: resume -> questions -> interview status)
# ---------------------------------------------------------------------------
latest_questions = []
interview_requested = False
conversation_history = []  # kept only so the UI can render a transcript box
answer_started = False
answer_finished = False
current_room = None

@app.route("/")
def home():
    return "Backend Running"


# ---------------------------------------------------------------------------
# Resume upload (unchanged)
# ---------------------------------------------------------------------------
@app.route("/upload_resume", methods=["POST"])
def upload_resume():

    print("UPLOAD START")
    global current_room

    current_room = None

    if "resume" not in request.files:
        return {"error": "No resume file provided"}, 400

    file = request.files["resume"]

    print("FILE RECEIVED")

    original_filename = file.filename
    _, ext = os.path.splitext(original_filename)

    saved_path = f"uploaded_resume{ext}"

    file.save(saved_path)

    print("FILE SAVED")

    resume_text = parse_resume(saved_path)

    print("RESUME PARSED")
    print("VALIDATING DOCUMENT...")

    try:

        validation = validate_resume(resume_text)

        print(validation)

    except Exception as e:

        print("VALIDATION FAILED")

        print(e)

        return {
            "error": str(e)
        }, 500

    global latest_questions

    print("GENERATING QUESTIONS")

    latest_questions = generate_questions(resume_text)

    print(f"QUESTIONS GENERATED: {len(latest_questions)}")

    return {"message": "Resume uploaded"}


@app.route("/get_questions")
def get_questions():
    return {"questions": latest_questions}


# ---------------------------------------------------------------------------
# Interview lifecycle (unchanged) — agent.py still polls /interview_status
# ---------------------------------------------------------------------------
@app.route("/start_interview", methods=["POST"])
def start_interview():

    global interview_requested
    global conversation_history

    interview_requested = True
    conversation_history = []

    return {"message": "started"}


@app.route("/interview_status")
def interview_status():
    return {"started": interview_requested}


@app.route("/reset_interview", methods=["POST"])
def reset_interview_route():

    global interview_requested
    interview_requested = False

    return {"message": "reset"}


# ---------------------------------------------------------------------------
# Transcript log — now just a passive log the agent pushes to so the React
# UI can render a transcript box. No more polling FOR audio/answers; the
# agent talks to the candidate directly over the LiveKit room.
# ---------------------------------------------------------------------------
@app.route("/add_question", methods=["POST"])
def add_question():

    data = request.json
    if not data or "question" not in data:
        return {"error": "Missing question field"}, 400

    conversation_history.append({"speaker": "Interviewer", "text": data["question"]})
    return {"message": "added"}


@app.route("/add_criticism", methods=["POST"])
def add_criticism():

    data = request.json
    if not data or "criticism" not in data:
        return {"error": "Missing criticism field"}, 400

    conversation_history.append({"speaker": "Critique", "text": data["criticism"]})
    return {"message": "added"}


@app.route("/add_answer", methods=["POST"])
def add_answer():
    """New: the agent pushes the candidate's recognized speech here purely
    for transcript-display purposes (no audio flows through Flask anymore)."""

    data = request.json
    if not data or "answer" not in data:
        return {"error": "Missing answer field"}, 400

    conversation_history.append({"speaker": "Candidate", "text": data["answer"]})
    return {"message": "added"}


@app.route("/conversation")
def conversation():
    return {"conversation": conversation_history}


# ---------------------------------------------------------------------------
# NEW: LiveKit token endpoint — this is what replaces the separate LiveKit
# page. The React app calls this once, then joins the room directly.
# ---------------------------------------------------------------------------
current_room = None


@app.route("/livekit_token", methods=["POST"])
def livekit_token():

    global current_room

    data = request.json or {}

    identity = data.get("identity") or "candidate"

    # Create a room only once
    if current_room is None:
        current_room = f"interview-{int(time.time())}"

    room_name = current_room

    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    livekit_url = os.getenv("LIVEKIT_URL")

    token = (
        lk_api.AccessToken(api_key, api_secret)
        .with_identity(identity)
        .with_name(identity)
        .with_grants(
            lk_api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
            )
        )
    )

    return {
        "token": token.to_jwt(),
        "url": livekit_url,
        "room": room_name,
    }
@app.route("/start_answer", methods=["POST"])
def start_answer():

    global answer_started
    global answer_finished

    answer_started = True
    answer_finished = False

    return jsonify({"success": True})


@app.route("/end_answer", methods=["POST"])
def end_answer():

    global answer_finished

    answer_finished = True

    return jsonify({"success": True})

@app.route("/answer_status")
def answer_status():

    return jsonify(
        {
            "started": answer_started,
            "finished": answer_finished
        }
    )

@app.route("/reset_answer", methods=["POST"])
def reset_answer():

    global answer_started
    global answer_finished

    answer_started = False
    answer_finished = False

    return jsonify({"success": True})


if __name__ == "__main__":
    app.run(port=5000, debug=False)
