import { useState } from "react";
import "./App.css";
import LiveKitRoomComponent from "./LiveKitRoomComponent";

const API_BASE = "http://localhost:5000";

function App() {

  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [starting, setStarting] = useState(false);
  const [resumeUploaded, setResumeUploaded] = useState(false);
  const [roomJoined, setRoomJoined] = useState(false);
  const [status, setStatus] = useState(null);
  const [livekitInfo, setLivekitInfo] = useState(null);
  // livekitInfo shape: { token, url, room }

  const uploadResume = async () => {

    if (!file) {
      setStatus({ type: "error", message: "Please select a resume file first." });
      return;
    }

    setUploading(true);
    setStatus({ type: "info", message: "Uploading and parsing resume..." });

    try {

      const formData = new FormData();
      formData.append("resume", file);

      const response = await fetch(`${API_BASE}/upload_resume`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (response.ok) {
        setResumeUploaded(true);
        setStatus({
          type: "success",
          message: "Resume uploaded! Questions generated. Ready to start.",
        });
      } else {
        setStatus({ type: "error", message: data.error || "Upload failed. Please try again." });
      }

    } catch (error) {
      setStatus({ type: "error", message: "Could not reach the server. Is Flask running?" });
    } finally {
      setUploading(false);
    }
  };

  const startInterview = async () => {

    if (!resumeUploaded) {
      setStatus({ type: "error", message: "Please upload your resume first." });
      return;
    }

    setStarting(true);
    setStatus({ type: "info", message: "Joining interview room..." });

    try {

      // 1. Tell Flask to mark the interview as started (agent.py is polling this)
    

      // 2. Get a LiveKit token so we can join the room directly — this is
      //    what replaces the separate "open a LiveKit page" step.
      const tokenResponse = await fetch(`${API_BASE}/livekit_token`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ identity: "candidate" }),
      });

      const tokenData = await tokenResponse.json();

      if (!tokenResponse.ok) {
        setStatus({ type: "error", message: tokenData.error || "Could not get LiveKit token." });
        setStarting(false);
        return;
      }

      setLivekitInfo(tokenData);
      setRoomJoined(true);
      
      setStatus({
        type: "success",
        message: "Connected successfully. Click 'Start Interview' inside the interview room.",
      });

    } catch (error) {
      setStatus({ type: "error", message: "Could not reach the server. Is Flask running?" });
    } finally {
      setStarting(false);
    }
  };

  return (
    <div className="container">

      <h1>Interview Critique</h1>

      {/* File picker */}
      <div className="file-row">
        <label className="file-label">
          Choose File
          <input
            type="file"
            accept=".pdf,.txt"
            style={{ display: "none" }}
            onChange={(e) => {
              setFile(e.target.files[0]);
              setResumeUploaded(false);
              setRoomJoined(false);
              setLivekitInfo(null);
              setStatus(null);
            }}
          />
        </label>
        <span className="file-name">{file ? file.name : "No file selected"}</span>
      </div>

      <button className="upload-btn" onClick={uploadResume} disabled={uploading || !file}>
        {uploading ? "Uploading..." : "Upload Resume"}
      </button>

      <button
          className="start-btn"
          onClick={startInterview}
          disabled={starting || !resumeUploaded || roomJoined}
      >
          {
              starting
                  ? "Joining..."
                  : roomJoined
                  ? "Joined"
                  : "Join Interview"
          }
      </button>

      {status && <div className={`status ${status.type}`}>{status.message}</div>}

      {/* Interview happens inline now — no separate LiveKit page */}
      {roomJoined && livekitInfo && (
        <>
          <hr className="divider" />
          <LiveKitRoomComponent
            serverUrl={livekitInfo.url}
            token={livekitInfo.token}
          />
        </>
      )}

    </div>
  );
}

export default App;
