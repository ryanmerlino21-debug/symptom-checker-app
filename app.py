import os

from flask import Flask, redirect, render_template, request, session, url_for

import nlm_client
import nlp_lite
from knowledge_base import (
    CONDITIONS,
    HIGH_URGENCY_CONDITIONS,
    QUESTIONS,
    RED_FLAGS,
    SYMPTOM_LABELS,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

# Short phrases appended to a condition's matched-symptom list when the
# duration/severity checkboxes are part of the match, since their labels
# read as full sentences rather than short noun phrases (see build_intro).
LOW_CONFIDENCE_THRESHOLD = 35  # match score (0-100) below which we say so explicitly

DURATION_PHRASES = {
    "under_3_days": "that started in the last few days",
    "3_to_7_days": "that have lasted 3 to 7 days",
    "over_a_week": "that have lasted more than a week",
    "severe_symptoms": "that feel severe or are getting worse",
    "recurring": "that keep coming back",
}


def build_intro(matched_ids, condition_name):
    """Assemble a one-sentence, templated "personalized" lead-in for a
    match card from the user's own matched answers. This is NOT generated
    by an AI model -- it's a fixed sentence template filled in with the
    user's specific symptoms, so it stays free to run. A real generative
    model (module 4 of our Milestone 2 design) is the natural upgrade here
    once the team picks a provider."""
    core_ids = [i for i in matched_ids if i not in DURATION_PHRASES]
    qualifier_ids = [i for i in matched_ids if i in DURATION_PHRASES]

    if core_ids:
        phrase = "Based on the symptoms you reported (" + ", ".join(SYMPTOM_LABELS[i] for i in core_ids) + ")"
    else:
        phrase = "Based on what you reported"
    if qualifier_ids:
        phrase += " " + " and ".join(DURATION_PHRASES[i] for i in qualifier_ids)
    return f"{phrase}, {condition_name} is one of your closest matches."


def assess_urgency(all_selected, top_matches, age_group="", pregnant=False):
    """A simple, rule-based stand-in for the "Urgency Triage" module in our
    Milestone 2 design (there, a real text-classification model). Returns
    one of two non-emergency levels -- true emergencies are already routed
    away by the red-flag check before this ever runs.

    The age_group/pregnant nudges below are our own simple, non-validated
    rules of thumb (children can decline faster, so we bump mild-looking
    cases to "see someone sooner"; UTIs in pregnancy are commonly treated
    promptly even when mild) -- not clinical guidance reviewed by a
    professional, and not a substitute for one."""
    if "severe_symptoms" in all_selected:
        decision = {
            "level": "consultation_24",
            "message": "Your symptoms sound severe or getting worse — consider seeing a doctor within 24 hours.",
        }
    elif any(m["name"] in HIGH_URGENCY_CONDITIONS and m["score"] >= 40 for m in top_matches):
        decision = {
            "level": "consultation_24",
            "message": "What you reported overlaps with a condition that often needs prompt treatment — consider seeing a doctor within 24 hours.",
        }
    elif top_matches and top_matches[0]["score"] >= 70:
        decision = {
            "level": "consultation_24",
            "message": "Your symptoms closely match a specific condition — consider seeing a doctor within 24 hours to confirm and start treatment.",
        }
    else:
        decision = {
            "level": "self_care",
            "message": "Self-care and monitoring at home is often appropriate for what you reported — but contact a doctor if symptoms worsen or don't improve.",
        }

    notes = []
    if age_group == "child":
        notes.append(
            "You indicated this is for a child. Some guidance differs for "
            "children -- trust clinical judgment over this tool, and seek "
            "care sooner than suggested here if you're ever unsure, "
            "especially for a fever in an infant under 3 months or any "
            "trouble breathing."
        )
        if decision["level"] == "self_care":
            decision = {
                "level": "consultation_24",
                "message": "Because this is for a child, we're suggesting a doctor visit within 24 hours even though the symptoms otherwise sound mild — children's conditions can change quickly.",
            }
    if pregnant:
        notes.append(
            "You indicated you're currently pregnant. Some conditions and "
            "medications are evaluated differently during pregnancy, so "
            "please mention this when you contact a healthcare provider."
        )
        if any(m["name"] in {"Urinary Tract Infection", "Kidney Infection"} for m in top_matches):
            notes.append(
                "UTIs during pregnancy are usually treated promptly even "
                "when mild, since they're more likely to involve the "
                "kidneys or lead to complications if untreated — consider "
                "contacting a provider soon rather than waiting."
            )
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


@app.route("/")
def index():
    session["answers"] = {}
    session["description"] = ""
    session["extracted"] = []
    session["red_flags"] = []
    session["emergency"] = False
    session["age_group"] = ""
    session["pregnant"] = False
    return redirect(url_for("emergency_check"))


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
        red_flags=RED_FLAGS,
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
        question=q,
        step=step,
        total=len(QUESTIONS),
        saved=saved,
        description=session.get("description", "") if step == 1 else "",
        back_step=prev_question_step(step, all_selected),
    )


@app.route("/conditions")
def conditions():
    return render_template("conditions.html", conditions=CONDITIONS.items())


@app.route("/result")
def result():
    age_group = session.get("age_group", "")
    pregnant = session.get("pregnant", False)

    if session.get("emergency"):
        red_flag_labels = dict(RED_FLAGS)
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

    scored = []
    for name, info in CONDITIONS.items():
        cond_symptoms = info["symptoms"]
        intersection = all_selected & cond_symptoms
        if not intersection:
            continue
        # Dice coefficient: rewards overlap relative to both selection size
        # and condition profile size, so a couple of vague matches don't
        # outrank a strong, specific match.
        dice = (2 * len(intersection)) / (len(all_selected) + len(cond_symptoms))

        # When the user also typed a free-text description, blend in a
        # small lexical-similarity signal (see nlp_lite.text_similarity).
        # This is a simplified, offline stand-in for the "Sentence
        # Similarity" module in our Milestone 2 design -- a real version
        # would compare against retrieved source text, not our own
        # condition descriptions.
        if description:
            reference = info["description"] + " " + " ".join(SYMPTOM_LABELS[s] for s in cond_symptoms)
            sim = nlp_lite.text_similarity(description, reference)
            blended = (0.8 * dice) + (0.2 * sim)
        else:
            blended = dice

        matched_ids = sorted(intersection)
        # Duration/severity ids are already folded into the intro sentence
        # as a qualifier phrase (see build_intro), so leave them out of
        # this list to avoid repeating the same thing twice on one card.
        matched_symptom_labels = [SYMPTOM_LABELS[i] for i in matched_ids if i not in DURATION_PHRASES]
        scored.append(
            {
                "name": name,
                "score": round(blended * 100),
                "matched": matched_symptom_labels or [SYMPTOM_LABELS[i] for i in matched_ids],
                "intro": build_intro(matched_ids, name),
                "description": info["description"],
                "seek_care": info["seek_care"],
                "mayo_url": info.get("mayo_url"),
                "hopkins_url": info.get("hopkins_url"),
            }
        )

    scored.sort(key=lambda item: item["score"], reverse=True)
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
        triage=assess_urgency(all_selected, top_matches, age_group, pregnant) if all_selected else None,
        detected=sorted(SYMPTOM_LABELS[i] for i in detected_only),
        low_confidence=low_confidence,
    )


if __name__ == "__main__":
    # Port 5000 is taken by AirPlay Receiver on macOS, so default to 5001.
    # Override with e.g. PORT=8000 ./run.sh if that is busy too.
    app.run(debug=False, port=int(os.environ.get("PORT", 5001)))
