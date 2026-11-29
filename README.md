# Symptom Checker App

A symptom education and triage tool for CAI 5724 (AI Design Project). It is **educational only** and does not provide a medical diagnosis.

**🔗 Live demo: [symptom-checker-app-9onc.onrender.com](https://symptom-checker-app-9onc.onrender.com)** -- open it in a browser, no setup needed. Available in **English and Spanish**, with a **Light/Dark** theme toggle (both in the top-right corner of every page). Free-tier hosting: if it's been idle a while, the first load can take ~30-60 seconds to wake up.

**📄 [Presentation Script](Presentation%20Script.pdf)** -- the full script, click-by-click demo path, and Q&A prep for our November 4 in-class presentation.

**📄 [Final Report](Final%20Report.pdf)** -- the final written report (problem, system overview, datasets, AI models/tools, development process, results, limitations, and next steps).

## Team

- Ryan Merlino
- Hugo Resendez

## What it does

The live link above opens on a short intro/tutorial page -- the problem, how the tool addresses it, a one-click "see an example result," and a few things worth trying -- before handing off to the real app.

- **Emergency check first.** Red-flag warning signs (chest pain, stroke symptoms, etc.) route straight to a "call 911" message instead of the symptom checker.
- **Adaptive questions.** Which question category comes up next depends on earlier answers -- categories that can't change the outcome get skipped. A free-text box lets you describe things in your own words; a keyword + TF-IDF matcher (see `nlp_lite.py`) picks up on it.
- **Scored against 14 hand-curated conditions** (`knowledge_base.py`), each cited against a specific Mayo Clinic and Johns Hopkins Medicine article, enriched with live official terminology/ICD-10 codes from NIH's free [Clinical Tables API](https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html).
- **Results page:** the top match is visually highlighted, each card's citations/matched-symptom evidence are tucked behind a "show details" toggle instead of cluttering the page, and when the top two matches score closely a callout explains what they share and what sets them apart.
- **Urgency guidance:** a banner (self-care vs. see a doctor within 24 hours vs. emergency), with notes for a child or pregnancy, plus a badge on individual matches that generally need prompt attention.
- **A "How this tool works" page** explaining in plain language that this is rule-based matching, not a trained model or an LLM; exactly what is/isn't stored (nothing server-side -- no account, no database, no logs); a live-computed accuracy score (see "Checking match accuracy" below); and known limitations, including where bias could creep in.
- **English and Spanish**, a Light/Dark toggle that follows your system by default, and an accessibility pass (WCAG AA contrast, skip-link, keyboard-navigable fieldsets, `:focus-visible`).
- No account, no API key, no signup -- free to run and free to use.

**On "real AI" vs. what's actually here:** the original Milestone 2 architecture called for four trained/retrieval-based AI modules (NER symptom extraction, embedding-based retrieval, a trained urgency classifier, an LLM for explanations). We built rule-based, dependency-light stand-ins for all four and ultimately kept them instead of swapping in real models -- the `/how-it-works` page in the live app has the full reasoning (no safe, de-identified dataset existed for the urgency classifier; Mayo/Hopkins both block the automated retrieval the plan called for; an LLM added cost, an API-key dependency, and diagnosis-sounding-output risk for a health tool). The Spanish translations (`translations.py`) are also our own, not reviewed by a native/certified speaker. None of this is hidden -- it's stated plainly in the app itself, and `evaluate.py` tracks real accuracy instead of assuming it.

## Project layout

- `app.py` -- Flask routes: emergency check, questions, results, urgency banner
- `matching.py` -- the core symptom-to-condition scoring function, kept Flask-free so `evaluate.py` can call it directly
- `knowledge_base.py` -- questions, condition data, red flags, free-text synonyms
- `translations.py` -- the Spanish translation layer
- `nlm_client.py` -- NIH Clinical Tables API lookups
- `nlp_lite.py` -- the lightweight free-text matching (see its docstring)
- `evaluate.py` -- offline accuracy check: runs a labeled set of test cases through `matching.py` and reports Top-1/Top-3 accuracy (see "Checking match accuracy" below)
- `templates/`, `static/` -- HTML and styles (`templates/_icons.html` is a small shared macro for the category icons used on the question and conditions pages)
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
- **Colors live in CSS custom properties**, not hardcoded hex, so dark mode stays correct (`static/style.css`'s `:root` block, overridden under `@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]`). If you add a new color, add the variable in both places and check contrast in both themes, not just light.
- Never commit API keys -- use a local `.env` file (already gitignored).

## Credits

Most interface icons (back arrow, print, clipboard-check, etc.) are from [Heroicons](https://github.com/tailwindlabs/heroicons) (MIT License, Tailwind Labs), embedded directly in the templates. The hero/results illustrations, the social-preview image, and the five question-category icons (`templates/_icons.html`) are original, hand-drawn for this project.
