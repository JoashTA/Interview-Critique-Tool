import assemblyai as aai
from dotenv import load_dotenv
import os

load_dotenv()

aai.settings.api_key = os.getenv(
    "ASSEMBLYAI_API_KEY"
)

transcriber = aai.Transcriber()


def transcribe_file(audio_path):

    transcript = transcriber.transcribe(
        audio_path
    )

    print("Status:", transcript.status)

    if transcript.error:
        print("Error:", transcript.error)

    print("Text:", transcript.text)

    return transcript.text