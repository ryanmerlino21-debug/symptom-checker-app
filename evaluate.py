"""Offline accuracy evaluation for the symptom-matching logic in app.py.

Our pytest suite checks that the app behaves correctly on specific cases
and never crashes -- it doesn't say anything about how *good* the
matching is in aggregate. This script runs a small, hand-labeled set of
synthetic patient vignettes through the exact same pipeline /result uses
(free-text extraction -> union with checked symptoms -> score_conditions)
and reports Top-1 / Top-3 accuracy, which is the kind of evidence an AI
system's design should come with instead of just "it looked right in
testing."

Run it directly:
    python evaluate.py

Or import CASES / run_evaluation() elsewhere (see tests/test_evaluate.py,
which uses it as an accuracy-regression guard in CI).
"""

import nlp_lite
from matching import score_conditions

# Each case is a synthetic vignette: symptoms a patient might plausibly
# check off (a few also carry a free-text description, to exercise the
# NLP extraction + TF-IDF blending path, not just the checkbox path),
# paired with the condition we'd consider "correct." Built by hand from
# each condition's own symptom profile in knowledge_base.py -- the same
# source of truth the matcher itself reads from -- so this measures
# "does the scoring logic do what the knowledge base says it should,"
# not an independently-verified clinical ground truth; that's a real
# limit of this harness and is called out in the README.
#
# A few cases are deliberately ambiguous -- conditions that genuinely
# share most of their symptom profile with something else -- and are
# marked as such below. They're included on purpose, to be honest about
# where this approach actually struggles instead of only grading it on
# easy wins.
CASES = [
    {
        "name": "Common cold, textbook presentation",
        "symptoms": {"cough", "fatigue", "runny_nose", "sore_throat", "under_3_days"},
        "expected": "Common Cold",
    },
    {
        "name": "Flu with body aches and chills",
        "symptoms": {"fever", "chills", "headache", "muscle_aches", "severe_symptoms"},
        "expected": "Influenza",
    },
    {
        "name": "Flu, described in free text instead of checkboxes",
        "symptoms": {"fever", "chills"},
        "description": "I feel completely exhausted, my whole body aches, and I have a pounding headache",
        "expected": "Influenza",
    },
    {
        "name": "COVID-19 with loss of taste/smell (its one distinguishing symptom)",
        "symptoms": {"fever", "cough", "loss_of_taste_smell", "fatigue", "muscle_aches"},
        "expected": "COVID-19",
    },
    {
        "name": "COVID-19, taste/smell loss mentioned only in free text",
        "symptoms": {"fever", "cough"},
        "description": "I can't taste or smell anything and I'm really tired",
        "expected": "COVID-19",
    },
    {
        "name": "Migraine with light sensitivity",
        "symptoms": {"headache", "nausea", "sensitivity_to_light", "recurring"},
        "expected": "Migraine",
    },
    {
        "name": "Tension headache, full profile",
        "symptoms": {"headache", "muscle_aches", "recurring"},
        "expected": "Tension Headache",
    },
    {
        "name": "Gastroenteritis, classic stomach bug",
        "symptoms": {"abdominal_pain", "diarrhea", "nausea", "vomiting", "fever"},
        "expected": "Gastroenteritis",
    },
    {
        "name": "Gastroenteritis, early/minimal presentation",
        "symptoms": {"vomiting", "diarrhea"},
        "expected": "Gastroenteritis",
    },
    {
        "name": "Strep throat, full profile",
        "symptoms": {"fever", "sore_throat", "headache", "under_3_days"},
        "expected": "Strep Throat",
    },
    {
        "name": "Seasonal allergies, recurring runny nose",
        "symptoms": {"runny_nose", "cough", "recurring", "fatigue"},
        "expected": "Seasonal Allergies",
    },
    {
        "name": "Sinusitis, symptoms dragging on over a week",
        "symptoms": {"headache", "runny_nose", "fatigue", "over_a_week"},
        "expected": "Sinusitis",
    },
    {
        "name": "Bronchitis, full profile",
        "symptoms": {"cough", "sore_throat", "shortness_of_breath", "chills", "fatigue", "over_a_week"},
        "expected": "Bronchitis",
    },
    {
        "name": "Pneumonia, full profile",
        "symptoms": {"fever", "chills", "cough", "shortness_of_breath", "severe_symptoms", "fatigue"},
        "expected": "Pneumonia",
    },
    {
        "name": "UTI, burning urination without systemic symptoms",
        "symptoms": {"painful_urination", "abdominal_pain", "fever"},
        "expected": "Urinary Tract Infection",
    },
    {
        "name": "Kidney infection, UTI symptoms plus systemic illness",
        "symptoms": {"painful_urination", "fever", "chills", "nausea", "vomiting", "severe_symptoms", "abdominal_pain"},
        "expected": "Kidney Infection",
    },
    {
        "name": "Kidney infection, described mostly in free text",
        "symptoms": {"painful_urination", "fever"},
        "description": "Burning when I pee, my lower back and side really hurt, and I feel nauseous",
        "expected": "Kidney Infection",
    },
    {
        "name": "Mononucleosis, night sweats (its one distinguishing symptom)",
        "symptoms": {"fatigue", "fever", "sore_throat", "night_sweats", "over_a_week"},
        "expected": "Mononucleosis",
    },
    {
        "name": "AMBIGUOUS: just fever + cough + fatigue, no distinguishing symptom",
        # Shared by Influenza, COVID-19, and Pneumonia's symptom profiles --
        # nothing here should let the matcher tell them apart, which is the
        # point: this case exists to show that honestly, not to be won.
        "symptoms": {"fever", "cough", "fatigue"},
        "expected": "Influenza",
        "ambiguous": True,
    },
    {
        "name": "AMBIGUOUS: headache + recurring, no light-sensitivity or ache detail",
        # Shared by both Migraine and Tension Headache's symptom profiles.
        "symptoms": {"headache", "recurring"},
        "expected": "Migraine",
        "ambiguous": True,
    },
]


def run_evaluation(cases=CASES, verbose=True):
    """Scores every case through the real pipeline and returns
    (results, top1_accuracy, top3_accuracy)."""
    results = []
    for case in cases:
        description = case.get("description", "")
        extracted = nlp_lite.extract_symptoms(description)
        all_selected = case["symptoms"] | extracted
        ranked = score_conditions(all_selected, description)
        ranked_names = [item["name"] for item in ranked]
        top1 = ranked_names[0] if ranked_names else None
        results.append(
            {
                "name": case["name"],
                "expected": case["expected"],
                "ambiguous": case.get("ambiguous", False),
                "top1": top1,
                "top1_correct": top1 == case["expected"],
                "top3_correct": case["expected"] in ranked_names[:3],
                "top3": ranked_names[:3],
            }
        )

    top1_accuracy = sum(r["top1_correct"] for r in results) / len(results)
    top3_accuracy = sum(r["top3_correct"] for r in results) / len(results)

    if verbose:
        _print_report(results, top1_accuracy, top3_accuracy)

    return results, top1_accuracy, top3_accuracy


def _print_report(results, top1_accuracy, top3_accuracy):
    print(f"{'Case':62} {'Expected':25} {'Top match':25} Top-1  Top-3")
    print("-" * 128)
    for r in results:
        flag = " (ambiguous)" if r["ambiguous"] else ""
        print(
            f"{r['name'] + flag:62.62} {r['expected']:25.25} {str(r['top1']):25.25} "
            f"{'PASS' if r['top1_correct'] else 'fail':5}  {'PASS' if r['top3_correct'] else 'fail':5}"
        )
    print("-" * 128)
    n = len(results)
    print(f"Top-1 accuracy: {top1_accuracy:.0%} ({sum(r['top1_correct'] for r in results)}/{n})")
    print(f"Top-3 accuracy: {top3_accuracy:.0%} ({sum(r['top3_correct'] for r in results)}/{n})")


if __name__ == "__main__":
    run_evaluation()
