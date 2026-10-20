"""The core symptom-to-condition scoring logic, pulled out of app.py into
its own module so it has no Flask dependency -- no request, no session,
nothing. That makes it reusable by anything that wants to rank
conditions from a set of symptom ids: the live /result route (app.py,
which adds display text, NIH enrichment, etc. on top of this), and
evaluate.py, our offline accuracy harness, which calls this directly
against a labeled test set without needing to fake a browser session for
each case. Splitting it out here (rather than importing it from app.py)
also avoids a circular import, since evaluate.py needs this logic and
app.py needs evaluate.py's results for the "How this tool works" page.
"""

import nlp_lite
from knowledge_base import CONDITIONS, SYMPTOM_LABELS


def score_conditions(all_selected, description=""):
    """Rank every condition in our knowledge base against a set of
    reported symptom ids, optionally blending in a free-text description.

    Returns a list of {"name", "score" (0-100), "matched_ids"} sorted by
    score descending, including only conditions with at least one matched
    symptom.
    """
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

        scored.append(
            {
                "name": name,  # English key, used for internal lookups (HIGH_URGENCY_CONDITIONS, etc.)
                "score": round(blended * 100),
                "matched_ids": sorted(intersection),
            }
        )

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored
