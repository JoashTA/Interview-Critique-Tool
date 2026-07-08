import subprocess
import threading
import time
import webbrowser
import sys

processes = []


def stream_output(process, name):
    """Print stdout/stderr from a subprocess with a prefix."""
    for line in iter(process.stdout.readline, ""):
        if line:
            print(f"[{name}] {line}", end="")


print("=" * 60)
print("Starting Interview Critique System")
print("=" * 60)

# -----------------------------
# Flask
# -----------------------------
flask = subprocess.Popen(
    ["python", "app.py"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1
)

processes.append(flask)

threading.Thread(
    target=stream_output,
    args=(flask, "FLASK"),
    daemon=True
).start()

time.sleep(3)

# -----------------------------
# LiveKit Agent
# -----------------------------
agent = subprocess.Popen(
    ["python", "agent.py", "dev"],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1
)

processes.append(agent)

threading.Thread(
    target=stream_output,
    args=(agent, "AGENT"),
    daemon=True
).start()

time.sleep(3)

# -----------------------------
# React
# -----------------------------
frontend = subprocess.Popen(
    ["npm", "run", "dev"],
    cwd="frontend",
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    shell=True,
    bufsize=1
)

processes.append(frontend)

threading.Thread(
    target=stream_output,
    args=(frontend, "FRONTEND"),
    daemon=True
).start()

time.sleep(5)

print("\nOpening browser...\n")

webbrowser.open("http://localhost:5173")

print("=" * 60)
print("Everything Started Successfully")
print("=" * 60)

try:
    while True:
        time.sleep(1)

except KeyboardInterrupt:

    print("\nStopping Project...")

    for p in processes:
        try:
            p.terminate()
        except Exception:
            pass

    print("All processes stopped.")

    sys.exit(0)