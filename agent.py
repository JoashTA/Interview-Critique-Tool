"""
LiveKit-native interview agent.

WHAT CHANGED vs the original agent.py:
  - No more `requests.get/post` polling loop against Flask for questions,
    transcripts, or audio-finished status.
  - The candidate's mic audio comes directly off the LiveKit room track,
    is streamed into an STT engine, and finalized transcripts are awaited
    via an asyncio.Queue instead of `while answer == "": time.sleep(0.5)`.
  - The interviewer's speech is synthesized and published directly into the
    room (so RoomAudioRenderer in the browser plays it) instead of the
    browser fetching an mp3 from Flask.

WHAT DID NOT CHANGE (your business logic, verbatim):
  - process_answer() -> critique_engine.critique_answer()
  - database.save_log() / get_next_interview_id()
  - MAX_FOLLOWUPS, CHECKPOINT_EVERY, EARLY_END_THRESHOLD logic
  - report_generator.save_report()

NOTE ON LIBRARY VERSIONS:
  livekit-agents' low-level STT/TTS streaming API has shifted across
  versions (0.8 -> 0.9 -> 0.10+). The calls below use the commonly-stable
  method names (`stt.stream()`, `.push_frame()`, async iteration for
  events, `tts.synthesize()`). If your installed version differs, the
  fix is almost always a rename of one of these calls — the surrounding
  control flow (your interview logic) does not need to change.
"""

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    AutoSubscribe,
    WorkerOptions,
    cli,
)
from livekit.plugins import assemblyai
from memory.memory_manager import store_memory
import asyncio
import requests
import json
from memory.retrieval import retrieve_memories
from critique_engine import critique_answer
from database import save_log, get_next_interview_id, start_interview, finish_interview
from interview_client import get_questions
from tts import generate_audio  # your existing Azure TTS wrapper
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

load_dotenv()


def process_answer(interview_id, question, answer,skill,memory):

    critique = critique_answer(interview_id, question, answer,memory)
    save_log(
        interview_id,
        question,
        answer,
        critique["score"],
        critique["weakness"],
        critique["followup"],
        skill
    )

    return critique



async def send_transcript(room, speaker, text):

    payload = {
        "speaker": speaker,
        "text": text
    }

    await room.local_participant.publish_data(
        json.dumps(payload).encode(),
        reliable=True,
        topic="transcript"
    )




async def speak_in_room(room: rtc.Room, source: rtc.AudioSource, text: str):
    """Generate TTS audio with your existing Azure pipeline and push the
    resulting PCM into the room's published audio track so the candidate
    hears it through LiveKit (RoomAudioRenderer on the frontend)."""

    mp3_path = generate_audio(text)

    # Decode mp3 -> PCM frames and push into the LiveKit audio source.
    # rtc.AudioSource expects 16-bit PCM frames at a fixed sample rate.
    import av  # PyAV, a transitive dep of livekit-agents, used for decoding

    container = av.open(mp3_path)
    stream = container.streams.audio[0]
    resampler = av.audio.resampler.AudioResampler(
        format="s16", layout="mono", rate=source.sample_rate
    )

    for frame in container.decode(stream):
        for resampled in resampler.resample(frame):
            pcm = resampled.to_ndarray().tobytes()
            audio_frame = rtc.AudioFrame(
                data=pcm,
                sample_rate=source.sample_rate,
                num_channels=1,
                samples_per_channel=len(pcm) // 2,
            )
            await source.capture_frame(audio_frame)

    # small buffer so playback finishes before we move on
    await asyncio.sleep(0.3)


async def listen_for_answer(
    transcript_queue,
    speech_started_event,
    answer_finished_event
):
    while not transcript_queue.empty():

        try:
            transcript_queue.get_nowait()

        except asyncio.QueueEmpty:
            break
    answer_parts = []

    answer_finished_event.clear()

    print("Waiting for candidate to speak...")

    speech_started_event.clear()

    await speech_started_event.wait()

    print("Speech detected.")

    while True:

        try:

            text = await asyncio.wait_for(
                transcript_queue.get(),
                timeout=0.2
            )

            answer_parts.append(text)

        except asyncio.TimeoutError:
            pass

        if answer_finished_event.is_set():

            print("Answer completed.")

            await asyncio.sleep(0.3)

            while not transcript_queue.empty():

                answer_parts.append(
                    transcript_queue.get_nowait()
                )

            answer_finished_event.clear()

            break

    final_answer = " ".join(answer_parts).strip()

    print("\n========== FINAL ANSWER ==========")
    print(final_answer)
    print("==================================")

    return final_answer

async def entrypoint(ctx):
    print("ENTRYPOINT START")

    print("Agent started")

    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    print("CONNECTED TO ROOM")

    room = ctx.room
    print("ROOM OBJECT CREATED")

    interview_started_event = asyncio.Event()
    speech_started_event = asyncio.Event()
    answer_finished_event = asyncio.Event()
    silence_task = None
    candidate_done_event = asyncio.Event()
    current_transcript_queue = None
    # --- Set up an outgoing audio track for the interviewer's voice ---
    source = rtc.AudioSource(sample_rate=24000, num_channels=1)
    track = rtc.LocalAudioTrack.create_audio_track("interviewer-voice", source)
    await room.local_participant.publish_track(track)

    # --- Set up STT on the candidate's incoming audio track ---
    stt_engine = assemblyai.STT()  # uses ASSEMBLYAI_API_KEY from env, same as stt.py
    async def silence_timer():

        await asyncio.sleep(3)

        print("2 seconds of silence detected.")

        answer_finished_event.set()
    async def handle_track(track: rtc.Track, *_):
        if track.kind != rtc.TrackKind.KIND_AUDIO:
            return

        audio_stream = rtc.AudioStream(track)
        stt_stream = stt_engine.stream()

        async def forward_audio():
            async for event in audio_stream:
                stt_stream.push_frame(event.frame)

        latest_transcript = ""

        async def forward_transcripts():
            nonlocal silence_task

            async for stt_event in stt_stream:

                print("STT TYPE:", stt_event.type)
                if str(stt_event.type) == "SpeechEventType.START_OF_SPEECH":

                    print("START OF SPEECH")

                    speech_started_event.set()

                    if silence_task is not None and not silence_task.done():

                        silence_task.cancel()

                        print("Silence timer cancelled.")

                    continue

                # End of speech
                if str(stt_event.type) == "SpeechEventType.END_OF_SPEECH":

                    print("END OF SPEECH")

                    if silence_task is not None and not silence_task.done():

                        silence_task.cancel()

                    silence_task = asyncio.create_task(
                        silence_timer()
                    )

                    continue

                if not stt_event.alternatives:
                    continue

                speech = stt_event.alternatives[0]

                text = speech.text.strip()

                confidence = speech.confidence

                if len(text) < 3:
                    continue

                if confidence < 0.5:
                    continue

                print(f"Transcript: {text}")

                # Only queue FINAL transcripts
                if str(stt_event.type) == "SpeechEventType.FINAL_TRANSCRIPT":

                    print("ADDING TO QUEUE")

                    if current_transcript_queue is not None:
                        await current_transcript_queue.put(text)

        audio_task = asyncio.create_task(forward_audio())
        transcript_task = asyncio.create_task(forward_transcripts())

        await asyncio.gather(
            audio_task,
            transcript_task
        )

    @room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        print(f"Subscribed to track from {participant.identity}: kind={track.kind}")
        asyncio.create_task(handle_track(track))
        
    candidate_has_spoken = False
    @room.on("data_received")
    def on_data_received(packet):


        try:

            if packet.topic != "control":
                return

            payload = json.loads(packet.data.decode())

            print("Topic:", packet.topic)
            print("Payload:", payload)

            msg_type = payload.get("type")

            if msg_type == "control":

                action = payload.get("action")

                if action == "start_interview":

                    print("Interview started")

                    interview_started_event.set()

            elif msg_type == "mic":

                nonlocal candidate_has_spoken

                enabled = payload.get("enabled", False)

                if enabled:

                    print("Candidate unmuted")

                 

                else:

                    print("Candidate muted")

                    # Ignore only if interview hasn't started yet
                    if not speech_started_event.is_set():

                        print("Ignoring initial mute")

                        return

                    print("Candidate finished speaking")

  

        except Exception as e:

            print("Control message error:", e)
    print("DATA CALLBACK REGISTERED")
    import json

    await ctx.room.local_participant.publish_data(
        json.dumps({
            "type": "system",
            "status": "ready"
        }).encode(),
        reliable=True,
        topic="control"
    )

    print("READY sent to frontend")


    print("Checking existing participants...")

    for participant in room.remote_participants.values():

        print(f"Found participant: {participant.identity}")

        for publication in participant.track_publications.values():

            if publication.track:

                print(
                    f"Already subscribed to existing track "
                    f"{publication.track.kind}"
                )

                asyncio.create_task(
                    handle_track(publication.track)
                )

    print("Waiting for interview to start...")

    while True:

        print("Waiting for LiveKit start command...")

        print("WAITING FOR START EVENT")
        await interview_started_event.wait()

        interview_started_event.clear()

        print("Interview started.")

        interview_id = get_next_interview_id()

        start_interview(
            interview_id,
            "uploaded_resume.pdf"
        )
        questions = get_questions()

        MAX_FOLLOWUPS = 2
        CHECKPOINT_EVERY = 2
        EARLY_END_THRESHOLD = 5

        scores_so_far = []
        interview_ended_early = False

        for question_index, item in enumerate(questions):

            question = item["question"]

            skill = item["skill"]

            print("\nQuestion:")
            print(question)

            print("Skill:")
            print(skill)

            await send_transcript(
                room,
                "Interviewer",
                question
            )
            await speak_in_room(room, source, question)
            speech_started_event.clear()
            answer_finished_event.clear()
            current_transcript_queue = asyncio.Queue()
            answer = await listen_for_answer(current_transcript_queue,speech_started_event,answer_finished_event)
            print("ANSWER RECEIVED:", answer)
            print("\n==============================")
            print("ANSWER RECEIVED")
            print(answer)
            print("==============================")

            await send_transcript(
                room,
                "Candidate",
                answer
            )
            requests.post(
                "http://localhost:5000/reset_answer"
            )
            query = f"""
            Question:
            {question}

            Answer:
            {answer}
            """

            memory = retrieve_memories(
                query=query,
                skill=skill,
                current_interview=interview_id
            )

            print("\n========== RETRIEVED MEMORY ==========")
            print(memory)
            print("======================================")
            print("\n========== RETRIEVED SKILL ==========")
            print(skill)
            print("=====================================")
            print("Generating critique...")
            critique = process_answer(interview_id, question, answer, skill, memory)

            store_memory(
                interview_id=interview_id,
                question_number=question_index + 1,
                question=question,
                answer=answer,
                skill=skill,
                score=critique["score"],
                weakness=critique["weakness"],
                followup=critique["followup"]
            )
            scores_so_far.append(critique["score"])

            followup_count = 0

            while (
                critique["score"] < 6
                and critique["followup"]
                and followup_count < MAX_FOLLOWUPS
            ):

                print("\nCriticism:")
                print(
                    "WEAKNESS =",
                    critique["weakness"].encode(
                        "ascii",
                        "replace"
                    ).decode()
                )
                print(
                    "FOLLOWUP =",
                    critique["followup"].encode(
                        "ascii",
                        "replace"
                    ).decode()
                )

                await send_transcript(
                    room,
                    "Critique",
                    critique["weakness"]
                )
                await speak_in_room(room, source, critique["weakness"])

                await send_transcript(
                    room,
                    "Interviewer",
                    critique["followup"]
                )
                await speak_in_room(room, source, critique["followup"])
                answer_finished_event.clear()
                current_transcript_queue = asyncio.Queue()
                followup_answer = await listen_for_answer(current_transcript_queue,speech_started_event,answer_finished_event)
                print("\n==============================")
                print("FOLLOWUP ANSWER")
                print(followup_answer)
                print("==============================")

                await send_transcript(
                    room,
                    "Candidate",
                    followup_answer
                )
                requests.post(
                    "http://localhost:5000/reset_answer"
                )
                query = f"""
  
                Question:
                {critique["followup"]}

                Answer:
                {followup_answer}
                """

                memory = retrieve_memories(
                    query=query,
                    skill=skill,
                    current_interview=interview_id
                )

                print("\n========== RETRIEVED MEMORY ==========")
                print(memory)
                print("======================================")
                print("\n========== RETRIEVED SKILL ==========")
                print(skill)
                print("=====================================")
                critique = process_answer(
                    interview_id, critique["followup"], followup_answer,skill, memory
                )
                store_memory(
                    interview_id=interview_id,
                    question_number=question_index + 1,
                    question=critique["followup"],
                    answer=followup_answer,
                    skill=skill,
                    score=critique["score"],
                    weakness=critique["weakness"],
                    followup=critique["followup"]
                )

                followup_count += 1

            print("\n" + "-" * 50)

            questions_done = question_index + 1
            is_checkpoint = questions_done % CHECKPOINT_EVERY == 0
            is_not_last = questions_done < len(questions)

            if is_checkpoint and is_not_last:

                avg_score = round(sum(scores_so_far) / len(scores_so_far), 2)

                print(f"\nCheckpoint after Q{questions_done}")
                print(f"Average score so far: {avg_score}/10")

                if avg_score < EARLY_END_THRESHOLD:

                    end_message = (
                        "Thank you for your time. "
                        "Unfortunately, based on your responses "
                        "so far, we will be concluding the "
                        "interview at this point. "
                        "We appreciate your effort and wish "
                        "you the best."
                    )

                    print("\nEnding interview early.")
                    print(end_message)

                    await send_transcript(
                        room,
                        "Interviewer",
                        end_message
                    )
                    await speak_in_room(room, source, end_message)

                    interview_ended_early = True
                    break

        requests.post("http://localhost:5000/reset_interview")

        if interview_ended_early:
            print("Interview ended early due to low scores.")
        else:
            print("Interview finished")

        from report_generator import save_report
        from database import get_logs_by_interview_id
        average = round(
            sum(scores_so_far) / len(scores_so_far),
            2
        )

        total_followups = len(
            [
                log
                for log in get_logs_by_interview_id(interview_id)
                if log[6] != ""
            ]
        )
        completion_message = (
            "The interview has now been completed. "
            "Thank you for your time. Your interview report has been generated."
        )

        await send_transcript(
            room,
            "Interviewer",
            completion_message
        )

        await speak_in_room(
            room,
            source,
            completion_message
        )
        finish_interview(
            interview_id,
            average,
            len(questions),
            total_followups,
            interview_ended_early
        )

        save_report(ended_early=interview_ended_early)

        print("Interview Report Saved")


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))