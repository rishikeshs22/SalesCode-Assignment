# LiveKit Interrupt Handler – Repo

This repo provides:
1) **GitHub-ready layout** (with `.gitignore`, `requirements.txt`, tests)
2) **Demo script** (`sample_agent_demo.py`) that simulates LiveKit-like events
3) **Screen-recording scripts** for macOS/Windows/Linux using `ffmpeg`

## Quickstart
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run unit tests
pytest -q

# Run the demo simulation
python sample_agent_demo.py

# (Optional) Record a 60–90s demo
# macOS (adjust device indexes; see script comments)
bash scripts/record_demo_macos.sh demo.mp4

# Windows (PowerShell as admin may help for audio device listing)
scripts\record_demo_windows.bat demo.mp4

# Linux (X11 + PulseAudio; adjust DISPLAY and audio source)
bash scripts/record_demo_linux.sh demo.mp4
```
During the demo, you'll see logs showing:
- Filler-only speech ignored while TTS is active
- Mixed filler + interrupt keyword triggers immediate `user_interrupt`
- When the agent is silent, even fillers are accepted as `user_speech`

## Git Commands (after you unzip and `cd` into the folder)
```bash
git init
git add .
git commit -m "feat: livekit interrupt handler + demo + recorder scripts"
git branch -M main
git remote add origin <YOUR_GITHUB_REMOTE_URL>
git push -u origin main
```
Replace `<YOUR_GITHUB_REMOTE_URL>` with your repository URL (e.g., `git@github.com:yourname/livekit-interrupt-handler.git`).

## Integrating with a real LiveKit Agent
Wire the middleware callbacks into your LiveKit event loop:
```python
from lk_interrupt_handler.middleware import InterruptMiddleware

intr = InterruptMiddleware()
app.on("tts_start", intr.on_tts_start)
app.on("tts_end", intr.on_tts_end)
app.on("asr_partial", intr.on_asr_partial)
app.on("asr_final", intr.on_asr_final)

intr.events.on("user_interrupt", lambda p: app.stop_tts())
intr.events.on("user_speech", lambda p: route_user_text(p["text"]))
```
Environment variables to tune behavior:
- `LK_IGNORED_WORDS` (comma-separated, e.g., `uh,umm,hmm,haan`)
- `LK_INTERRUPT_KEYWORDS` (comma-separated, e.g., `stop,wait,hold on,no,not that`)
- `LK_ASR_MIN_CONFIDENCE` (default `0.5`)
- `LK_MIN_NONFILLER_RATIO` (default `0.2`)
