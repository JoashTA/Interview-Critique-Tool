import {
    ControlBar,
    LiveKitRoom,
    RoomAudioRenderer,
    useDataChannel,
    useRoomContext
} from "@livekit/components-react";
import "@livekit/components-styles";
import { ParticipantEvent } from "livekit-client";
import { useEffect, useRef, useState } from "react";


function AutoMute() {

    const room = useRoomContext();

    useEffect(() => {

        if (!room) return;

        room.localParticipant.setMicrophoneEnabled(false).catch((err) => {
            console.error("Failed to set initial mic state:", err);
        });

    }, [room]);

    return null;
}

// Most browsers block autoplaying audio until the user interacts with the
// page. RoomAudioRenderer will silently fail to play the interviewer's
// voice until this happens, so we surface a one-time "enable audio" prompt.
function StartAudioPrompt() {

    const room = useRoomContext();
    const [needsUnlock, setNeedsUnlock] = useState(false);

    useEffect(() => {

        if (!room) return;

        setNeedsUnlock(!room.canPlaybackAudio);

        const handleChange = () => setNeedsUnlock(!room.canPlaybackAudio);

        room.on("audioPlaybackChanged", handleChange);

        return () => {
            room.off("audioPlaybackChanged", handleChange);
        };

    }, [room]);

    if (!needsUnlock) return null;

    return (
        <button
            className="start-btn"
            onClick={async () => {
                try {
                    await room.startAudio();
                    setNeedsUnlock(false);
                } catch (err) {
                    console.error("Failed to start audio playback:", err);
                }
            }}
        >
            Click to enable interviewer audio
        </button>
    );
}

function StartInterviewButton() {

    const room = useRoomContext();

    const [started, setStarted] = useState(false);
    const [agentReady, setAgentReady] = useState(false);
    useDataChannel(
        "control",
        (message) => {

            const decoder = new TextDecoder();

            const payload = JSON.parse(
                decoder.decode(message.payload)
            );

            if (
                payload.type === "system" &&
                payload.status === "ready"
            ) {

                console.log("Agent Ready");

                setAgentReady(true);

            }

        }
    );

    const startInterview = async () => {

        try {

            console.log("Sending start interview...");

            const encoder = new TextEncoder();

            await room.localParticipant.publishData(

                encoder.encode(
                    JSON.stringify({
                        type: "control",
                        action: "start_interview"
                    })
                ),

                {
                    reliable: true,
                    topic: "control"
                }

            );

            console.log("Start interview sent.");

            setStarted(true);

        } catch (err) {

            console.error("Failed to send:", err);

        }

    };

    return (

        <button
            className="start-btn"
            disabled={!agentReady||started}
            onClick={startInterview}
        >

            {
                !agentReady
                    ? "Waiting for Interviewer..."
                    : started
                    ? "Interview Started"
                    : "Start Interview"
            }

        </button>

    );

}
function MicStateListener() {

    const room = useRoomContext();

    useEffect(() => {

        if (!room) return;

        const encoder = new TextEncoder();

        const sendMicState = async (enabled) => {

            try {

                console.log("Sending mic state:", enabled);

                await room.localParticipant.publishData(

                    encoder.encode(
                        JSON.stringify({
                            type: "mic",
                            enabled: enabled
                        })
                    ),

                    {
                        reliable: true,
                        topic: "control"
                    }

                );

            } catch (err) {

                console.error("Mic state send failed:", err);

            }

        };

        const handleTrackMuted = () => {

            sendMicState(false);

        };

        const handleTrackUnmuted = () => {

            sendMicState(true);

        };

        room.localParticipant.on(
            ParticipantEvent.TrackMuted,
            handleTrackMuted
        );

        room.localParticipant.on(
            ParticipantEvent.TrackUnmuted,
            handleTrackUnmuted
        );

        return () => {

            room.localParticipant.off(
                ParticipantEvent.TrackMuted,
                handleTrackMuted
            );

            room.localParticipant.off(
                ParticipantEvent.TrackUnmuted,
                handleTrackUnmuted
            );

        };

    }, [room]);

    return null;
}
function Transcript() {

  const [conversation, setConversation] = useState([]);
  const transcriptEndRef = useRef(null);
useDataChannel(
    "transcript",
    (message) => {
        const decoder = new TextDecoder();
        const payload = JSON.parse(
            decoder.decode(
                message.payload
            )
        );
        setConversation(
            prev => [
                ...prev,
                payload
            ]
        );
    }
);

  useEffect(() => {
    transcriptEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [conversation]);

  const getSpeakerClass = (speaker) => {
    if (speaker === "Interviewer") return "msg-interviewer";
    if (speaker === "Candidate") return "msg-candidate";
    if (speaker === "Critique") return "msg-critique";
    return "";
  };

  return (
    <div className="transcript-box">
      {conversation.length === 0 ? (
        <p style={{ color: "#9ca3af", textAlign: "center" }}>
          Transcript will appear here...
        </p>
      ) : (
        conversation.map((msg, index) => (
          <p key={index} className={getSpeakerClass(msg.speaker)}>
            <strong>{msg.speaker}:</strong> {msg.text}
          </p>
        ))
      )}
      <div ref={transcriptEndRef} />
    </div>
  );
}

function LiveKitRoomComponent({ serverUrl, token }) {
  return (
      <LiveKitRoom
          serverUrl={serverUrl}
          token={token}
          connect={true}
          connectOptions={{
              autoSubscribe: true
          }}
          audio={false}
      >
      <AutoMute />
      <MicStateListener />
      {/* Plays the interviewer's voice automatically as it arrives over the room */}
      <RoomAudioRenderer />
      <StartAudioPrompt />

      <div className="talk-section">
      <h3>Interview Room</h3>
      <StartInterviewButton />
      <Transcript />
      <ControlBar controls={{ camera: false, screenShare: false, chat: false, leave: true }} />
      </div>

    </LiveKitRoom>
  );
}

export default LiveKitRoomComponent;
