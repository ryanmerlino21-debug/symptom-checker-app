# Symptom Checker App

A symptom education and triage tool for CAI 5724 (AI Design Project). It is **educational only** and does not provide a medical diagnosis.

## Team

- Ryan Merlino
- Hugo Resendez

## Current state (rough draft)

The user checks symptoms across a few question pages. The app scores their answers against a small hand-curated list of conditions (`knowledge_base.py`) and enriches the results with live data from the NIH National Library of Medicine's free [Clinical Tables API](https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html) (`nlm_client.py`). No API key or account is needed.

## Running locally

```bash
./run.sh
```

Then open <http://127.0.0.1:5001>. The first run creates a virtual environment and installs the requirements automatically. Press Control+C in the terminal to stop it. After editing Python files or templates, stop and run it again to see the changes.

**Port note:** the app uses port 5001 because macOS AirPlay Receiver occupies port 5000. If 5001 is busy too, pick another with `PORT=8000 ./run.sh` and open that port instead.

## Project layout

- `app.py`: Flask routes (questions, results)
- `knowledge_base.py`: question definitions and condition data
- `nlm_client.py`: lookups against the NIH Clinical Tables API
- `templates/`, `static/`: HTML pages and styles
- `run.sh`: one-command launcher

## Planned architecture (Milestone 2)

The final design takes free-text answers and runs four AI modules: symptom information extraction (Named Entity Recognition), reference retrieval (Sentence Similarity), urgency triage (Text Classification), and personalized explanation writing (Text-to-Text Generation).

## Secrets

Never commit API keys. If one is added later, keep it in a local `.env` file (already in `.gitignore`) and read it from the environment.
