from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv(
        "AZURE_OPENAI_TTS_KEY",
        os.getenv("AZURE_OPENAI_API_KEY")
    ),
    base_url=os.getenv(
        "AZURE_OPENAI_TTS_URL"
    ).rstrip("/") + "/openai/v1/"
)


def speak(text):
     
    print("\nTTS INPUT:")
    print(text)
    print()
    response = client.audio.speech.create(
        model=os.getenv(
            "AZURE_TTS_DEPLOYMENT",
            "gpt-4o-mini-tts"
        ),
        voice="alloy",
        input=text
    )

    with open("out.mp3", "wb") as f:
        f.write(response.content)


    print("Saved out.mp3")


def generate_audio(text):

    response = client.audio.speech.create(
        model=os.getenv(
            "AZURE_TTS_DEPLOYMENT",
            "gpt-4o-mini-tts"
        ),
        voice="alloy",
        input=text
    )

    output_file = "out.mp3"

    with open(output_file, "wb") as f:
        f.write(response.content)
    return output_file

if __name__ == "__main__":

    speak("Hello Joash")