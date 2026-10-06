import os

from flask import Flask, redirect, render_template, request, session, url_for

import nlm_client
from knowledge_base import CONDITIONS, QUESTIONS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")


@app.route("/")
def index():
    session["answers"] = {}
    return redirect(url_for("question", step=1))


@app.route("/question/<int:step>", methods=["GET", "POST"])
def question(step):
    if step < 1 or step > len(QUESTIONS):
        return redirect(url_for("index"))

    q = QUESTIONS[step - 1]

    if request.method == "POST":
        selected = request.form.getlist("symptoms")
        answers = session.get("answers", {})
        answers[q["id"]] = selected
        session["answers"] = answers

        if step == len(QUESTIONS):
            return redirect(url_for("result"))
        return redirect(url_for("question", step=step + 1))

    saved = session.get("answers", {}).get(q["id"], [])
    return render_template(
        "question.html",
        question=q,
        step=step,
        total=len(QUESTIONS),
        saved=saved,
    )


@app.route("/result")
def result():
    answers = session.get("answers", {})
    all_selected = set()
    for values in answers.values():
        all_selected.update(values)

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
        scored.append(
            {
                "name": name,
                "score": round(dice * 100),
                "matched": sorted(intersection),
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

    return render_template(
        "result.html",
        matches=top_matches,
        selected=sorted(all_selected),
        has_selection=bool(all_selected),
    )


if __name__ == "__main__":
    # Port 5000 is taken by AirPlay Receiver on macOS, so default to 5001.
    # Override with e.g. PORT=8000 ./run.sh if that is busy too.
    app.run(debug=False, port=int(os.environ.get("PORT", 5001)))
