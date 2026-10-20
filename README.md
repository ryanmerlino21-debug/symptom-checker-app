# Symptom Checker App

A symptom education and triage tool for CAI 5724 (AI Design Project). It is **educational only** and does not provide a medical diagnosis.

**🔗 Live demo: [symptom-checker-app-9onc.onrender.com](https://symptom-checker-app-9onc.onrender.com)** -- open it in a browser, no setup needed. Available in **English and Spanish** (toggle in the top-right corner of every page). Free-tier hosting: if it's been idle a while, the first load can take ~30-60 seconds to wake up.

## Team

- Ryan Merlino
- Hugo Resendez

## What it does (rough draft)

The live link above opens on a short intro page -- the problem, how the tool addresses it, a one-click "see an example result," and a few specific things worth trying -- before handing off to the real app. First, the user is asked about emergency warning signs (chest pain, stroke signs, etc.); checking any of these skips straight to a "call 911" message instead of a symptom list. Otherwise, the user checks symptoms across a few question pages -- which category comes next adjusts based on earlier answers, skipping ones that can't change the result -- and can optionally describe things in their own words, which a simple keyword matcher picks up on. The app scores the answers against a hand-curated list of 14 conditions (`knowledge_base.py`), shows an urgency banner (self-care vs. see a doctor within 24 hours, with extra notes for a child or pregnancy), and cites each result against a specific Mayo Clinic and Johns Hopkins Medicine page plus live data from the NIH's free [Clinical Tables API](https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html). No API key or account needed for any of it.

The free-text matching, urgency banner, and Spanish translations (`translations.py`) are our own simplified, keyless stand-ins for what the final design calls for (see `nlp_lite.py`'s docstring for specifics) -- not trained AI models, not reviewed by a native Spanish speaker. They keep the app free to run today; swapping in real models is good next-milestone work.

**Planned architecture (Milestone 2):** the final design runs free-text answers through four AI modules -- symptom extraction (Named Entity Recognition), reference retrieval (Sentence Similarity), urgency triage (Text Classification), and personalized explanation writing (Text-to-Text Generation).

## Project layout

- `app.py` -- Flask routes: emergency check, questions, results, urgency banner
- `matching.py` -- the core symptom-to-condition scoring function, kept Flask-free so `evaluate.py` can call it directly
- `knowledge_base.py` -- questions, condition data, red flags, free-text synonyms
- `translations.py` -- the Spanish translation layer
- `nlm_client.py` -- NIH Clinical Tables API lookups
- `nlp_lite.py` -- the lightweight free-text matching (see its docstring)
- `evaluate.py` -- offline accuracy check: runs a labeled set of test cases through `matching.py` and reports Top-1/Top-3 accuracy (see "Checking match accuracy" below)
- `templates/`, `static/` -- HTML and styles
- `tests/` -- automated tests
- `run.sh`, `Procfile`, `render.yaml`, `requirements-prod.txt` -- running/deploying it (below)

## Running it locally

Only needed if you're changing code -- for just viewing the site, use the live demo link above.

Requires [Python 3](https://www.python.org/downloads/).

```bash
git clone https://github.com/ryanmerlino21-debug/symptom-checker-app.git
cd symptom-checker-app
./run.sh          # macOS/Linux -- sets up a virtual environment on first run
```

Windows: `python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt && python app.py`

Then open <http://127.0.0.1:5001>. Control+C stops it; after editing code, stop and rerun to see changes. If port 5001 is busy, set `PORT=8000` (or similar) before running.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

Run these after changing `app.py`, `matching.py`, `knowledge_base.py`, `nlp_lite.py`, or `translations.py`.

## Checking match accuracy

```bash
python evaluate.py
```

Runs a small, hand-labeled set of synthetic patient vignettes (see `evaluate.py`'s `CASES`) through the real scoring logic in `matching.py` and prints Top-1/Top-3 accuracy, plus a per-case pass/fail table. A couple of cases are deliberately ambiguous (two conditions that genuinely share almost the same symptom profile) and are expected to miss, so 100% isn't the goal -- it's there so a change to the scoring logic or the condition data can be checked against something more rigorous than "it looked right when I tried it." The same numbers are also shown live on the app's `/how-it-works` page, computed fresh on every page load. `tests/test_evaluate.py` fails CI if accuracy regresses.

## Deploying

Already live (see the link at the top), hosted free on [Render](https://render.com), tracking the `app-improvements` branch -- push there and it redeploys automatically.

To set up a separate instance: Render dashboard → **New → Web Service** → pick this repo → set **Build Command** to `pip install -r requirements-prod.txt`, **Start Command** to `gunicorn app:app --bind 0.0.0.0:$PORT`, and add a `SECRET_KEY` environment variable (click **Generate** for a random one -- the placeholder in `app.py` is fine locally but not for a public deployment).

## Notes for whoever touches templates/app.py next

- **Content-Security-Policy** (in `app.py`) only allows same-origin scripts/styles -- no inline `<script>` or `onclick=`, or the browser silently blocks it. All JS lives in `static/js/app.js`. There's a regression test for this.
- Checkbox/radio groups are wrapped in `<fieldset>/<legend>`, and there's a skip-to-content link -- for screen readers. Check new text colors for WCAG AA contrast (4.5:1) if you add any.
- Never commit API keys -- use a local `.env` file (already gitignored).

## Credits

Icons: [Heroicons](https://github.com/tailwindlabs/heroicons) (MIT License, Tailwind Labs), embedded directly in the templates.
