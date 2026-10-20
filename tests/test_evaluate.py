"""Regression guard for evaluate.py's accuracy harness -- if a future
change to score_conditions, a condition's symptom list, or the NLP
extraction quietly makes matching worse, this fails loudly in CI instead
of only being noticed by eyeballing the app."""

from evaluate import CASES, run_evaluation


def test_evaluation_cases_cover_every_condition_at_least_once():
    from knowledge_base import CONDITIONS

    covered = {case["expected"] for case in CASES}
    missing = set(CONDITIONS) - covered
    assert not missing, f"evaluate.py has no labeled case for: {missing}"


def test_top1_accuracy_does_not_regress():
    _, top1_accuracy, _ = run_evaluation(verbose=False)
    # Currently 90% (18/20) -- the only two misses are the cases marked
    # "ambiguous" on purpose. A drop below that means something besides
    # inherent ambiguity broke.
    assert top1_accuracy >= 0.85


def test_top3_accuracy_does_not_regress():
    _, _, top3_accuracy = run_evaluation(verbose=False)
    # Currently 100% (20/20).
    assert top3_accuracy >= 0.95


def test_non_ambiguous_cases_all_pass_top1():
    # The cases NOT marked "ambiguous" are ones we expect the matcher to
    # get right every time, since they each include that condition's
    # distinguishing symptom(s) -- a miss on one of these is a real bug,
    # not expected ambiguity.
    results, _, _ = run_evaluation(verbose=False)
    failures = [r["name"] for r in results if not r["ambiguous"] and not r["top1_correct"]]
    assert not failures, f"Unexpected top-1 misses on non-ambiguous cases: {failures}"
