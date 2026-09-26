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

Then open <http://127.0.0.1:5000>. The first run creates a virtual environment and installs the requirements automatically.

**macOS note:** if you see "Address already in use / Port 5000 is in use", macOS AirPlay Receiver is using that port. Turn it off in System Settings (search "AirPlay Receiver") or change the port in `app.py`.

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
