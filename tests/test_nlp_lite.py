import pytest

from nlp_lite import extract_symptoms, text_similarity


def test_extract_symptoms_finds_known_phrases():
    found = extract_symptoms("I have a bad headache and I keep throwing up")
    assert "headache" in found
    assert "vomiting" in found


def test_extract_symptoms_handles_empty_input():
    assert extract_symptoms("") == set()
    assert extract_symptoms(None) == set()


def test_extract_symptoms_no_match_returns_empty_set():
    assert extract_symptoms("a completely unrelated sentence about the weather") == set()


def test_text_similarity_identical_strings_score_one():
    # pytest.approx: cosine similarity of a vector with itself is 1.0
    # mathematically, but floating-point division lands a hair under it.
    assert text_similarity("fever and chills", "fever and chills") == pytest.approx(1.0)


def test_text_similarity_handles_empty_input():
    assert text_similarity("", "something") == 0.0
    assert text_similarity("something", "") == 0.0


def test_text_similarity_no_shared_words_scores_zero():
    assert text_similarity("completely unrelated sentence", "xyz abc qrs") == 0.0


def test_text_similarity_rewards_real_word_overlap():
    close = text_similarity("I have a pounding headache and feel nauseous", "headache nausea dizziness")
    far = text_similarity("I have a pounding headache and feel nauseous", "rash and joint swelling")
    assert close > far > 0
