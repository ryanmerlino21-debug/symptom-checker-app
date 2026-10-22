# Working on this repo

Symptom-checker Flask app for CAI 5724 (AI Design Project), UF. See `README.md` for what the app actually does and how to run it -- this file is about *how to work on it*, not what it does.

## Standing workflow (always follow this)

- **Never commit straight to `main`.** All work happens on the `app-improvements` branch.
- Before any commit: run the full test suite (`pytest`) and do a live smoke test (`./run.sh` or `python app.py`, then `curl` the routes you touched) -- don't trust that code "looks right," verify it actually runs.
- Commit in honestly-labeled, file-scoped groups. A commit message should match its diff and explain *why*, not just what -- the git history here is deliberately written as documentation for whoever (including a future AI session) opens this repo cold. Read `git log` before assuming something hasn't been done.
- When a batch of work is ready: open a PR from `app-improvements` into `main`, wait for CI to go green, merge with a real merge commit (`gh pr merge --merge`, not squash -- keeps the full history visible on `main`), then fast-forward `app-improvements` back up to `main`'s tip (`git merge --ff-only origin/main && git push`) so it's clean for the next round.
- `main` should always reflect the real, current state of the app -- it's the branch a grader or teammate sees by default.

## Architecture conventions

- **No server-side storage, ever.** No database, no logging of answers/symptoms, nothing written to disk about a user's session -- only a signed Flask session cookie that vanishes when they close the browser or hit "Start over." This is a deliberate, repeatedly-verified design choice (grep for `session\[` if you need to confirm nothing new leaked in). Don't add a database or a log line without stopping to think about whether it breaks this.
- **Colors are CSS custom properties**, not hardcoded hex, in `static/style.css` -- the `:root` block defines light values, overridden under `@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]` for dark mode. Add new colors as variables in both places, and verify contrast (WCAG AA, 4.5:1 for text, 3:1 for non-text UI) in *both* themes before committing -- there's a simple luminance/contrast formula used throughout this project's history if you need to recompute it.
- **i18n**: `translations.py` holds the `UI` dict (EN/ES). After editing it, always verify key-parity programmatically (`set(UI['en']) == set(UI['es'])`) -- a missing key fails silently in the wrong places otherwise.
- **`matching.py` is kept Flask-free on purpose** so `evaluate.py` (the offline accuracy harness) can call the real scoring logic directly without faking a browser session. Don't move scoring logic back into `app.py`.
- Icons are inline SVG embedded directly in templates (no sprite system) -- `templates/_icons.html` is the one exception, a shared macro for the five category icons reused across two templates.

## Verifying changes (don't skip this)

- `pytest` -- full suite, currently in the high 70s of tests, should stay green.
- `python evaluate.py` -- offline accuracy check against a hand-labeled test set; currently 90% top-1 / 100% top-3. A real regression here means the matching logic got worse, not just "a test needs updating."
- For visual changes: `qlmanage -t -s <px> -o <dir> <file>` renders real local HTML+CSS (not just SVGs) to a PNG you can actually look at -- save a fetched page's HTML locally with `/static/` paths rewritten to relative, copy `static/` alongside it, then render. Useful for dark-mode/light-mode comparisons. Known limitation: `-s` does **not** act as a true CSS viewport width, so this can't verify `@media (max-width: ...)` breakpoints -- those need real device/browser testing, which isn't available in this environment; say so honestly rather than claiming full mobile verification.
- This sandbox has a quirk where a `for ... in ...; do ... done` loop sometimes breaks PATH resolution for `curl`/`rm` inside the loop body (command substitution and plain commands outside a loop work fine). If a loop throws "command not found" for something that definitely exists, unroll it into individual commands rather than debugging the loop.

## Known external flakiness (not code bugs)

- Render's free tier occasionally has a deploy sit stuck for 20+ minutes with no obvious cause. Before assuming it's a code problem, rule it out: clean-room `pip install -r requirements-prod.txt` in a fresh venv, then run the exact `gunicorn app:app` command Render uses, locally. If that boots and serves correctly, the delay is platform-side.
- GitHub Actions has had real platform-wide incidents (check githubstatus.com) that stall CI in a `queued` state for minutes. Don't assume a hung CI run means broken code if the exact same test command just passed locally.

## Course context

CAI 5724 AI Design Project, Ryan Merlino & Hugo Resendez. The original Milestone 2 architecture planned four trained/retrieval AI modules; we deliberately kept rule-based stand-ins for all four instead (no safe dataset for an urgency classifier, Mayo/Hopkins block automated retrieval, an LLM added cost/risk for a health tool) -- see `/how-it-works` in the live app and the README's "On real AI vs. what's actually here" section for the full reasoning. This was a considered pivot, not a shortcut -- don't "fix" it by trying to bolt on a real model without discussing it first.

## Project status

(Last reviewed when this section was written -- if it's been a while, trust `git log` and the actual repo state over anything below that looks stale.)

- **In-class presentation: November 4.** Full script, a 20-step click-by-click demo path (tested against the real app, not improvised), and Q&A prep live in `Presentation Script.pdf` at the repo root -- also linked at the top of the README. Read that before prepping for the presentation instead of starting from scratch.
- **Repo visibility is intentionally private**, by Ryan's explicit choice -- he plans to share it with the instructor at the final submission deadline (Dec 2), not before. This was a deliberate decision after weighing it, not an oversight. Don't re-suggest making it public unless asked.
- **The app/GitHub-facing rubric items** (Final AI Prototype + Final Interactive Demo, 20% of the grade) have been checked against the official AI Design Project Guidelines PDF multiple times as the app evolved, and were strong at every check -- working without error, clearly motivated, appropriately complex, fully on GitHub, with real commit-history evidence of iteration.
- **Not started yet, and worth more to the grade than further app polish at this point:**
  - The **AI Teaming Log** (a required milestone, reflecting on working with an AI agent -- this project's development history is unusually good raw material for it).
  - The **Responsible Deployment Plan** (a required milestone -- the How This Tool Works page's "what this can't do" and "where bias could creep in" sections are a running start).
  - The actual **Final Report** (due at the end of the semester; separate from the Milestone 2/3 Word docs already completed -- needs Abstract/Introduction/Methods/Results/Discussion/Responsible Deployment Plan/AI Teaming Log/contributions sections per the guidelines PDF).
  - Check Canvas for the current, binding due dates on these -- the guidelines PDF's own schedule is explicitly tentative, and it's been known to slip.
- **Weekly Milestones (60% of the overall grade) and the live Presentation itself are tracked on Canvas and happen in person** -- nothing in this repo can verify or substitute for either one.
