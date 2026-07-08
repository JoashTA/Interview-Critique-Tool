# LiveKit Interview Critique System

This project is a full-stack interview practice platform that combines a Flask backend, a LiveKit-powered interview experience, and a React frontend. It can parse a resume, generate interview questions, and run a voice-based interview flow with AI critique.

## Features

- Resume upload and parsing
- AI-generated interview questions
- LiveKit-based real-time interview rooms
- Voice and transcript handling for interview flow
- Analytics dashboard for interview history and insights

## Project Structure

- `app.py` - Flask backend API
- `agent.py` - LiveKit interview agent
- `frontend/` - React + Vite frontend
- `analytics/` - Dashboard and analytics modules
- `memory/` - Memory and retrieval components

## Requirements

- Python 3.10+
- Node.js 18+
- npm

## Setup

1. Create and activate a Python virtual environment
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install Python dependencies
   ```bash
   pip install -r requirements.txt
   ```

3. Install frontend dependencies
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. Create a `.env` file in the project root with your API keys and LiveKit configuration.

## Run the Project

You can start the full stack application with:

```bash
python runproj.py
```

This launches:
- the Flask backend
- the LiveKit agent
- the React frontend

## Notes

- Do not commit your `.env` file.
- The project expects LiveKit and Azure/OpenAI credentials to be configured in your environment.
