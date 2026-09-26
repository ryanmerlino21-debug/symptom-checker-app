# Symptom Checker App

A symptom education and triage tool for CAI 5724 (AI Design Project). It is **educational only** and does not provide a medical diagnosis.

## Team

- Ryan Merlino
- Hugo Resendez

## Current state (rough draft)

The user checks symptoms across a few question pages. The app scores their answers against a small hand-curated list of conditions (`knowledge_base.py`) and enriches the results with live data from the NIH National Library of Medicine's free [Clinical Tables API](https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html) (`nlm_client.py`). No API key or account is needed.

## Getting started

### 1. Get the code

You need [Python 3](https://www.python.org/downloads/) installed. Then clone this repo, either with GitHub Desktop (**File → Clone Repository**) or in a terminal:

```bash
git clone https://github.com/ryanmerlino21-debug/symptom-checker-app.git
cd symptom-checker-app
```

### 2. Run it

**macOS / Linux**

```bash
./run.sh
```

The first run creates a virtual environment and installs the requirements automatically.

**Windows** (Command Prompt, from the project folder)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Next time, you only need the `activate` and `python app.py` lines.

### 3. Open it

Go to <http://127.0.0.1:5001> in your browser. Press Control+C in the terminal to stop the app.

After editing Python files or templates, stop the app and run it again, then refresh the browser to see your changes.

**Port note:** the app uses port 5001 because macOS AirPlay Receiver occupies port 5000. If 5001 is busy too, choose another port: `PORT=8000 ./run.sh` on macOS/Linux, or `set PORT=8000` before `python app.py` on Windows. Then open that port in your browser.

## Working together

- Before you start each session, **Pull origin** in GitHub Desktop (or run `git pull`) to get your teammate's latest changes.
- When you finish something, **Commit** with a short summary and **Push origin** so the other person can pull it.
- To avoid stepping on each other's edits, work on a branch (**Current Branch → New Branch**) and merge it when the feature is done, or agree on who edits which files.

## Project layout

- `app.py`: Flask routes (questions, results)
- `knowledge_base.py`: question definitions and condition data
- `nlm_client.py`: lookups against the NIH Clinical Tables API
- `templates/`, `static/`: HTML pages and styles
- `run.sh`: one-command launcher for macOS/Linux

## Planned architecture (Milestone 2)

The final design takes free-text answers and runs four AI modules: symptom information extraction (Named Entity Recognition), reference retrieval (Sentence Similarity), urgency triage (Text Classification), and personalized explanation writing (Text-to-Text Generation).

## Secrets

Never commit API keys. If one is added later, keep it in a local `.env` file (already in `.gitignore`) and read it from the environment.
