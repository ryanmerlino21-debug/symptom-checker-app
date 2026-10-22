import os

from flask import Flask, redirect, render_template, request, session, url_for

import evaluate
import nlm_client
import nlp_lite
import translations as i18n
from knowledge_base import (
    CONDITIONS,
    HIGH_URGENCY_CONDITIONS,
    QUESTIONS,
    SYMPTOM_LABELS,
)
from matching import score_conditions

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")


@app.context_processor
def inject_i18n():
    """Makes `lang`, `theme`, and `t(key)` available in every template
    without passing them from every route -- see translations.py."""
    lang = session.get("lang", "en")
    theme = session.get("theme", "")  # "", "light", or "dark" -- "" lets the stylesheet follow the OS/browser preference
    return {"lang": lang, "theme": theme, "t": lambda key: i18n.t(key, lang)}


@app.route("/lang/<code>")
def set_lang(code):
    if code in ("en", "es"):
        session["lang"] = code
    return redirect(request.referrer or url_for("index"))


@app.route("/theme/<mode>")
def set_theme(mode):
    if mode in ("light", "dark"):
        session["theme"] = mode
    return redirect(request.referrer or url_for("index"))


@app.after_request
def set_security_headers(response):
    """Baseline hardening headers. The CSP only allows same-origin
    scripts/styles/images (no 'unsafe-inline') -- the two previously-
    inline <script> blocks and the print button's onclick were moved
    into static/js/app.js specifically so this could be strict. This
    matters now that the app has a real path to a public Render URL,
    not just localhost."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    )
    return response


@app.errorhandler(404)
def handle_404(error):
    lang = session.get("lang", "en")
    return (
        render_template(
            "error.html",
            heading=i18n.t("error_404_heading", lang),
            text=i18n.t("error_404_text", lang),
        ),
        404,
    )


@app.errorhandler(500)
def handle_500(error):
    lang = session.get("lang", "en")
    return (
        render_template(
            "error.html",
            heading=i18n.t("error_500_heading", lang),
            text=i18n.t("error_500_text", lang),
        ),
        500,
    )


# Short phrases appended to a condition's matched-symptom list when the
# duration/severity checkboxes are part of the match, since their labels
# read as full sentences rather than short noun phrases (see build_intro).
LOW_CONFIDENCE_THRESHOLD = 35  # match score (0-100) below which we say so explicitly
CLOSE_MATCH_GAP = 15  # point gap at/below which the top two matches get a comparison callout

DURATION_PHRASES = {
    "under_3_days": "that started in the last few days",
    "3_to_7_days": "that have lasted 3 to 7 days",
    "over_a_week": "that have lasted more than a week",
    "severe_symptoms": "that feel severe or are getting worse",
    "recurring": "that keep coming back",
}


def build_intro(matched_ids, condition_name, lang="en"):
    """Assemble a one-sentence, templated "personalized" lead-in for a
    match card from the user's own matched answers. This is NOT generated
    by an AI model -- it's a fixed sentence template filled in with the
    user's specific symptoms, so it stays free to run. A real generative
    model (module 4 of our Milestone 2 design) is the natural upgrade here
    once the team picks a provider. `condition_name` should already be
    the display name in `lang` (see translations.translated_condition)."""
    core_ids = [i for i in matched_ids if i not in DURATION_PHRASES]
    qualifier_ids = [i for i in matched_ids if i in DURATION_PHRASES]

    if core_ids:
        labels = ", ".join(i18n.translated_symptom_label(i, SYMPTOM_LABELS[i], lang) for i in core_ids)
        phrase = i18n.m("intro_with_symptoms", lang, symptoms=labels)
    else:
        phrase = i18n.m("intro_without_symptoms", lang)
    if qualifier_ids:
        and_word = " y " if lang == "es" else " and "
        phrase += " " + and_word.join(
            i18n.translated_duration_phrase(i, DURATION_PHRASES[i], lang) for i in qualifier_ids
        )
    return phrase + i18n.m("intro_suffix", lang, condition=condition_name)


def build_comparison(top_matches, lang="en"):
    """When the top two matches score within CLOSE_MATCH_GAP points of
    each other, build a shared-vs-distinguishing symptom breakdown so a
    close call reads as "here's why these look alike" instead of just
    two percentages the user has to puzzle over themselves. Returns None
    when there's no second match, the scores aren't close, or the two
    matches don't actually share any of the user's reported symptoms
    (a coincidentally similar score with nothing in common isn't a
    "these look alike" story worth explaining)."""
    if len(top_matches) < 2:
        return None
    a, b = top_matches[0], top_matches[1]
    if a["score"] - b["score"] > CLOSE_MATCH_GAP:
        return None

    ids_a, ids_b = set(a["matched_ids"]), set(b["matched_ids"])
    shared_ids = ids_a & ids_b
    if not shared_ids:
        return None

    def labels(ids):
        return sorted(
            i18n.translated_symptom_label(i, SYMPTOM_LABELS[i], lang) for i in ids if i not in DURATION_PHRASES
        )

    return {
        "name_a": a["display_name"],
        "name_b": b["display_name"],
        "score_a": a["score"],
        "score_b": b["score"],
        "shared": labels(shared_ids),
        "only_a": labels(ids_a - ids_b),
        "only_b": labels(ids_b - ids_a),
    }


def assess_urgency(all_selected, top_matches, age_group="", pregnant=False, lang="en"):
    """A simple, rule-based stand-in for the "Urgency Triage" module in our
    Milestone 2 design (there, a real text-classification model). Returns
    one of two non-emergency levels -- true emergencies are already routed
    away by the red-flag check before this ever runs.

    The age_group/pregnant nudges below are our own simple, non-validated
    rules of thumb (children can decline faster, so we bump mild-looking
    cases to "see someone sooner"; UTIs in pregnancy are commonly treated
    promptly even when mild) -- not clinical guidance reviewed by a
    professional, and not a substitute for one. `top_matches[*]["name"]`
    is matched against the English condition names regardless of `lang`,
    since that comparison is internal and never shown to the user."""
    if "severe_symptoms" in all_selected:
        decision = {"level": "consultation_24", "message": i18n.m("urgency_severe", lang)}
    elif any(match["name"] in HIGH_URGENCY_CONDITIONS and match["score"] >= 40 for match in top_matches):
        decision = {"level": "consultation_24", "message": i18n.m("urgency_high_condition", lang)}
    elif top_matches and top_matches[0]["score"] >= 70:
        decision = {"level": "consultation_24", "message": i18n.m("urgency_strong_match", lang)}
    else:
        decision = {"level": "self_care", "message": i18n.m("urgency_self_care", lang)}

    notes = []
    if age_group == "child":
        notes.append(i18n.m("note_child", lang))
        if decision["level"] == "self_care":
            decision = {"level": "consultation_24", "message": i18n.m("urgency_child_bump", lang)}
    if pregnant:
        notes.append(i18n.m("note_pregnant", lang))
        if any(match["name"] in {"Urinary Tract Infection", "Kidney Infection"} for match in top_matches):
            notes.append(i18n.m("note_pregnant_uti", lang))
    decision["notes"] = notes
    return decision


def session_all_selected():
    """(checkbox_selected, extracted, all_selected) computed from the
    current session -- shared by the adaptive-question skip logic below
    and the final scoring in result(), so both always agree on what's
    been reported so far."""
    answers = session.get("answers", {})
    checkbox_selected = set()
    for values in answers.values():
        checkbox_selected.update(values)
    extracted = set(session.get("extracted", []))
    return checkbox_selected, extracted, checkbox_selected | extracted


def is_category_relevant(category_options, all_selected):
    """A simple, rule-based stand-in for adaptive questioning (not an ML
    model): a question category is worth asking if either nothing has
    been selected yet (we can't rule anything out) or at least one
    condition that still overlaps with what's been selected so far also
    has a symptom in this category -- otherwise answering it can't change
    which conditions are still in the running, so we skip the page."""
    if not all_selected:
        return True
    category_ids = {key for key, _ in category_options}
    candidates = [info for info in CONDITIONS.values() if info["symptoms"] & all_selected]
    if not candidates:
        return True  # nothing has matched yet, so don't rule anything out
    return any(info["symptoms"] & category_ids for info in candidates)


def next_question_step(current_step, all_selected):
    """The next step to show after `current_step` (0 means "before step
    1", used right after the emergency check), skipping categories
    `is_category_relevant` says can't change the outcome. Duration &
    severity (the last step) is never skipped, since it affects the
    urgency banner regardless of which conditions are still in play.
    Returns None when there's nothing left to ask -- go to results."""
    for step in range(current_step + 1, len(QUESTIONS) + 1):
        if step == len(QUESTIONS) or is_category_relevant(QUESTIONS[step - 1]["options"], all_selected):
            return step
    return None


def prev_question_step(current_step, all_selected):
    """Mirror of next_question_step for the Back link. Step 1 (general
    symptoms) is always a valid floor and is never skipped going
    backward, so this only returns None when current_step is already 1,
    meaning "go to the emergency-check page instead."""
    for step in range(current_step - 1, 0, -1):
        if step == 1 or is_category_relevant(QUESTIONS[step - 1]["options"], all_selected):
            return step
    return None


def reset_session():
    session["answers"] = {}
    session["description"] = ""
    session["extracted"] = []
    session["red_flags"] = []
    session["emergency"] = False
    session["age_group"] = ""
    session["pregnant"] = False


@app.route("/")
def index():
    """The landing/tutorial page -- explains the problem and how the tool
    addresses it, and offers either a guided pre-filled example or the
    real walkthrough. This is the entry point a first-time visitor (or a
    grader) actually lands on; the functional flow itself starts at
    /start."""
    return render_template("intro.html")


@app.route("/start")
def start_checker():
    """What "/" used to do directly: reset any previous answers and go
    into the real red-flag check. Its own route now so the homepage can
    be the tutorial instead."""
    reset_session()
    return redirect(url_for("emergency_check"))


@app.route("/example")
def example():
    """One-click demo: runs the real scoring/triage pipeline on a
    realistic, pre-chosen symptom set and jumps straight to the result,
    so a grader (or anyone) can see a full example without inventing
    their own inputs or clicking through five question pages first."""
    reset_session()
    session["answers"] = {
        "general": ["fever", "chills"],
        "respiratory": ["cough"],
        "pain_neuro": ["headache", "muscle_aches"],
        "duration_severity": ["severe_symptoms"],
    }
    return redirect(url_for("result"))


@app.route("/emergency-check", methods=["GET", "POST"])
def emergency_check():
    if request.method == "POST":
        selected = request.form.getlist("red_flags")
        # "none" is a UI-only sentinel (see emergency_check.html), not a
        # real red flag -- drop it before storing. If it was submitted
        # alongside an actual red flag (shouldn't happen with JS enabled,
        # but a no-JS submission could do it), the real flag still wins:
        # for an emergency check, a false "all clear" is the one mistake
        # we can't afford to make.
        selected = [flag for flag in selected if flag != "none"]
        session["red_flags"] = selected
        session["emergency"] = bool(selected)

        age_group = request.form.get("age_group", "")
        session["age_group"] = age_group if age_group in ("child", "adult", "senior") else ""
        session["pregnant"] = bool(request.form.get("pregnant"))

        if session["emergency"]:
            return redirect(url_for("result"))

        _, _, all_selected = session_all_selected()
        nxt = next_question_step(0, all_selected)
        return redirect(url_for("result") if nxt is None else url_for("question", step=nxt))

    return render_template(
        "emergency_check.html",
        red_flags=i18n.translated_red_flags(session.get("lang", "en")),
        total=len(QUESTIONS),
        saved=session.get("red_flags", []),
        saved_age_group=session.get("age_group", ""),
        saved_pregnant=session.get("pregnant", False),
    )


@app.route("/question/<int:step>", methods=["GET", "POST"])
def question(step):
    if step < 1 or step > len(QUESTIONS):
        return redirect(url_for("index"))

    q = QUESTIONS[step - 1]

    if request.method == "POST":
        selected = request.form.getlist("symptoms")
        # "none" is a UI-only sentinel (see question.html), not a real
        # symptom id -- drop it before storing. If a real symptom was
        # also submitted (shouldn't happen with JS enabled, but a no-JS
        # submission could do it), the real symptom wins.
        selected = [symptom for symptom in selected if symptom != "none"]
        answers = session.get("answers", {})
        answers[q["id"]] = selected
        session["answers"] = answers

        if step == 1:
            description = request.form.get("description", "").strip()
            session["description"] = description
            session["extracted"] = sorted(nlp_lite.extract_symptoms(description))

        _, _, all_selected = session_all_selected()
        nxt = next_question_step(step, all_selected)
        return redirect(url_for("result") if nxt is None else url_for("question", step=nxt))

    _, _, all_selected = session_all_selected()
    saved = session.get("answers", {}).get(q["id"], [])
    return render_template(
        "question.html",
        question=i18n.translated_question(q, session.get("lang", "en")),
        step=step,
        total=len(QUESTIONS),
        saved=saved,
        description=session.get("description", "") if step == 1 else "",
        back_step=prev_question_step(step, all_selected),
    )


def primary_category(cond_symptoms):
    """Picks a representative QUESTIONS category for a condition, purely
    to choose an icon on the conditions-browse page -- the category
    whose options overlap the most with the condition's own symptom
    set. Derived entirely from data already in knowledge_base.py, not a
    separate manual label that could drift out of sync with it.

    duration_severity is excluded as a candidate: it describes how long
    or severe something is, not what kind of condition it is, and a
    condition that happens to carry two duration tags (e.g. both
    "3_to_7_days" and "over_a_week") would otherwise out-score every
    real symptom category on a technicality.
    """
    best_id, best_overlap = None, -1
    for cat in QUESTIONS:
        if cat["id"] == "duration_severity":
            continue
        cat_symptom_ids = {key for key, _ in cat["options"]}
        overlap = len(cond_symptoms & cat_symptom_ids)
        if overlap > best_overlap:
            best_overlap = overlap
            best_id = cat["id"]
    return best_id


@app.route("/conditions")
def conditions():
    lang = session.get("lang", "en")
    translated = []
    for name, info in CONDITIONS.items():
        display_name, description, seek_care = i18n.translated_condition(name, info, lang)
        translated.append(
            {
                "display_name": display_name,
                "description": description,
                "seek_care": seek_care,
                "mayo_url": info.get("mayo_url"),
                "hopkins_url": info.get("hopkins_url"),
                "category": primary_category(info["symptoms"]),
            }
        )
    return render_template("conditions.html", conditions=translated)


@app.route("/how-it-works")
def how_it_works():
    # Runs the real accuracy harness (evaluate.py) on every request rather
    # than hardcoding a number here, so this page can never drift out of
    # sync with what the matcher actually does -- if the scoring logic,
    # the knowledge base, or the labeled test cases change, this updates
    # itself. 20 cases is small, so this is cheap (a few ms).
    _, top1_accuracy, top3_accuracy = evaluate.run_evaluation(verbose=False)
    return render_template(
        "how_it_works.html",
        eval_case_count=len(evaluate.CASES),
        top1_accuracy=round(top1_accuracy * 100),
        top3_accuracy=round(top3_accuracy * 100),
    )


@app.route("/result")
def result():
    age_group = session.get("age_group", "")
    pregnant = session.get("pregnant", False)
    lang = session.get("lang", "en")

    if session.get("emergency"):
        red_flag_labels = dict(i18n.translated_red_flags(lang))
        reported = [red_flag_labels[i] for i in session.get("red_flags", []) if i in red_flag_labels]
        return render_template(
            "result.html",
            emergency=True,
            red_flags=reported,
            age_group=age_group,
            pregnant=pregnant,
        )

    checkbox_selected, extracted, all_selected = session_all_selected()
    detected_only = extracted - checkbox_selected
    description = session.get("description", "").strip()

    scored = score_conditions(all_selected, description)
    for item in scored:
        name = item["name"]
        info = CONDITIONS[name]
        matched_ids = item["matched_ids"]
        display_name, display_description, display_seek_care = i18n.translated_condition(name, info, lang)
        # Duration/severity ids are already folded into the intro sentence
        # as a qualifier phrase (see build_intro), so leave them out of
        # this list to avoid repeating the same thing twice on one card.
        matched_symptom_labels = [
            i18n.translated_symptom_label(i, SYMPTOM_LABELS[i], lang)
            for i in matched_ids
            if i not in DURATION_PHRASES
        ]
        if not matched_symptom_labels:
            matched_symptom_labels = [i18n.translated_symptom_label(i, SYMPTOM_LABELS[i], lang) for i in matched_ids]
        item.update(
            {
                "display_name": display_name,
                "matched": matched_symptom_labels,
                "intro": build_intro(matched_ids, display_name, lang),
                "description": display_description,
                "seek_care": display_seek_care,
                "mayo_url": info.get("mayo_url"),
                "hopkins_url": info.get("hopkins_url"),
                # Flags conditions that generally warrant prompt attention
                # regardless of where they land in the ranking, so the
                # results page can surface that visually instead of making
                # someone read every "seek care" line to notice it.
                "high_urgency": name in HIGH_URGENCY_CONDITIONS,
            }
        )

    top_matches = scored[:3]

    # Enrich with live, official NIH data. This is best-effort: if the
    # network call fails, we still show the local match without it.
    for match in top_matches:
        match["nih"] = nlm_client.lookup_condition(match["name"])

    # Our own Milestone 1 problem statement called out that existing tools
    # often give "overly confident answers" without communicating
    # uncertainty -- so when even our best match is weak, say so plainly
    # instead of presenting it with the same confidence as a strong match.
    low_confidence = bool(top_matches) and top_matches[0]["score"] < LOW_CONFIDENCE_THRESHOLD

    return render_template(
        "result.html",
        emergency=False,
        matches=top_matches,
        has_selection=bool(all_selected),
        triage=assess_urgency(all_selected, top_matches, age_group, pregnant, lang) if all_selected else None,
        detected=sorted(i18n.translated_symptom_label(i, SYMPTOM_LABELS[i], lang) for i in detected_only),
        low_confidence=low_confidence,
        comparison=build_comparison(top_matches, lang),
        total_steps=len(QUESTIONS),
    )


if __name__ == "__main__":
    # Port 5000 is taken by AirPlay Receiver on macOS, so default to 5001.
    # Override with e.g. PORT=8000 ./run.sh if that is busy too.
    app.run(debug=False, port=int(os.environ.get("PORT", 5001)))
