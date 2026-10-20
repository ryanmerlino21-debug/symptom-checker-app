"""Direct, Flask-free unit tests for the core scoring function in
matching.py -- the actual "AI" logic this app is built around deserves
isolated coverage, not just indirect coverage through the web routes."""

from matching import score_conditions


def test_no_overlap_returns_no_matches():
    assert score_conditions(set()) == []
    assert score_conditions({"not_a_real_symptom_id"}) == []


def test_exact_profile_match_scores_100():
    # Tension Headache's full symptom profile is exactly these three ids.
    results = score_conditions({"headache", "muscle_aches", "recurring"})
    top = results[0]
    assert top["name"] == "Tension Headache"
    assert top["score"] == 100


def test_partial_overlap_scores_below_a_full_match():
    full = score_conditions({"headache", "muscle_aches", "recurring"})[0]["score"]
    partial = score_conditions({"headache"})
    tension_headache = next(r for r in partial if r["name"] == "Tension Headache")
    assert tension_headache["score"] < full


def test_results_are_sorted_descending_by_score():
    results = score_conditions({"fever", "cough", "fatigue", "chills", "shortness_of_breath"})
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_matched_ids_only_include_symptoms_actually_in_both_sets():
    results = score_conditions({"headache", "muscle_aches", "nausea"})
    migraine = next(r for r in results if r["name"] == "Migraine")
    # nausea and headache are shared with Migraine's profile; muscle_aches
    # is not in Migraine's symptom set, so it should not show up here.
    assert "nausea" in migraine["matched_ids"]
    assert "headache" in migraine["matched_ids"]
    assert "muscle_aches" not in migraine["matched_ids"]
