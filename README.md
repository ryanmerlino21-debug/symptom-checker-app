# Symptom Checker App

A symptom education and triage tool for CAI 5724 (AI Design Project). It is **educational only** and does not provide a medical diagnosis.

**🔗 Live demo: [symptom-checker-app-9onc.onrender.com](https://symptom-checker-app-9onc.onrender.com)** -- open it in a browser, no setup needed. (Free-tier hosting: if it's been idle a while, the first load can take ~30-60 seconds to wake up.)

## Team

- Ryan Merlino
- Hugo Resendez

## Current state (rough draft)

First, the user is asked about emergency warning signs (chest pain, stroke signs, etc.); checking any of these skips straight to a "call 911" message instead of a symptom list. Otherwise, the user checks symptoms across a few question pages (and can optionally describe things in their own words on the first page -- a simple keyword matcher picks out any symptoms it recognizes). The app scores the answers against a hand-curated list of 14 conditions (`knowledge_base.py`), shows a rough urgency banner (self-care vs. see a doctor within 24 hours), and enriches each result with live data from the NIH's free [Clinical Tables API](https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html) (`nlm_client.py`) plus a link to that specific condition's Mayo Clinic and Johns Hopkins Medicine page. No API key or account is needed for any of this.

The free-text matching and urgency banner are simple, offline stand-ins for real AI models (see `nlp_lite.py` for exactly what they do and don't do) -- they keep the app free to run, at the cost of being much less capable than a trained model. Swapping in real models for these is good next-milestone work.

The app also supports Spanish (EN/ES toggle, top right of every page) -- see `translations.py`. **Caveat:** the translations were written by the development team for this class project, not reviewed by a certified medical translator or a native/fluent Spanish speaker. Treat the Spanish medical terminology as unverified, the same way we treat every other simplified piece of this app, and get it reviewed before anyone relies on it for real guidance.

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

- `app.py`: Flask routes (emergency check, questions, results, scoring, urgency banner)
- `knowledge_base.py`: question definitions, condition data, red-flag list, free-text synonym list
- `nlm_client.py`: lookups against the NIH Clinical Tables API
- `nlp_lite.py`: the lightweight, keyless free-text extraction and text-similarity functions (see the module docstring for what these are simplified stand-ins for)
- `translations.py`: the Spanish (es) translation layer -- UI text, questions, conditions, and the dynamic message templates used in `app.py` (see its module docstring, including the translation-accuracy caveat above)
- `templates/`, `static/`: HTML pages and styles
- `run.sh`: one-command launcher for macOS/Linux
- `tests/`: automated tests (see below)
- `Procfile`, `render.yaml`, `requirements-prod.txt`: deployment config (see "Deploying" below) -- not needed for local development

## Deploying

**Already deployed:** [symptom-checker-app-9onc.onrender.com](https://symptom-checker-app-9onc.onrender.com), hosted free on [Render](https://render.com), tracking the `app-improvements` branch -- pushing new commits there auto-redeploys it, nothing else needed.

To set up your own instance from scratch (e.g. a separate Render account, or after merging to `main`):

1. Create a free Render account (GitHub login works) and connect this repo.
2. **New → Web Service**, pick `symptom-checker-app`. Render auto-detects Flask and pre-fills some fields, but **replace them** with:
   - **Branch**: `app-improvements` (or `main`, once this work is merged there)
   - **Build Command**: `pip install -r requirements-prod.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
   - **Instance Type**: Free
   - **Environment Variable**: key `SECRET_KEY`, value -- click the **Generate** link next to it for a random secure one (see the note below on why this matters)
3. Click **Deploy Web Service**. First build takes a few minutes; you'll get a `https://*.onrender.com` URL once it says "Live."

(`render.yaml` and `Procfile` also exist in this repo for Render's **Blueprint** flow, which reads them automatically -- but wasn't offered as an option on this account's dashboard when we actually deployed, so the manual Web Service steps above are what we used and verified.)

**Free tier note:** Render's free web services spin down after periods of inactivity and take ~30-60 seconds to wake back up on the next request. Fine for a demo; not something you'd want for a tool people rely on moment-to-moment.

**About `SECRET_KEY`:** `app.py` falls back to a placeholder (`"dev-secret-key-change-me"`) when the `SECRET_KEY` environment variable isn't set -- fine for local development, but it's what Flask uses to cryptographically sign session cookies, so a public deployment needs a real, random one. `render.yaml`'s `generateValue: true` makes Render generate one automatically; if you deploy somewhere else, set `SECRET_KEY` to a long random string yourself and never commit it.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the scoring logic, the free-text keyword matcher, the adaptive question flow, Spanish translation coverage, and the main page flows (including that checking an emergency warning sign actually skips the condition list). Run them after changing `app.py`, `knowledge_base.py`, `nlp_lite.py`, or `translations.py` to catch accidental breakage before pushing.

## Planned architecture (Milestone 2)

The final design takes free-text answers and runs four AI modules: symptom information extraction (Named Entity Recognition), reference retrieval (Sentence Similarity), urgency triage (Text Classification), and personalized explanation writing (Text-to-Text Generation).

## Security & accessibility

A few things worth knowing if you're changing templates:

- **Content-Security-Policy** (set in `app.py`'s `after_request` hook) only allows same-origin scripts and styles, with no `'unsafe-inline'`. All JS lives in `static/js/app.js` and is loaded via `<script src>` -- an inline `<script>` block or an `onclick=`/`onchange=` attribute will be silently blocked by the browser (no visible error), so don't add one. `tests/test_app.py` has a regression test that fails if one creeps back in.
- Other security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`) are also set there.
- Custom branded 404/500 pages (`templates/error.html`) replace Flask's bare default ones, in both languages.
- A skip-to-content link, `<fieldset>`/`<legend>` grouping on every checkbox/radio group, and `role="alert"` on the emergency banner are there for screen readers. Text colors were checked against their backgrounds for WCAG AA contrast (4.5:1) -- if you add a new color pairing, check it too (e.g. with a tool like [WebAIM's contrast checker](https://webaim.org/resources/contrastchecker/)).

## Secrets

Never commit API keys. If one is added later, keep it in a local `.env` file (already in `.gitignore`) and read it from the environment.

## Credits

Icons are from [Heroicons](https://github.com/tailwindlabs/heroicons) (MIT License, Tailwind Labs), embedded directly in the templates -- no external requests or API key needed.
