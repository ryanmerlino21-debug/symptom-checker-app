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
    assert text_similarity("fever and chills", "fever and chills") == 1.0


def test_text_similarity_handles_empty_input():
    assert text_similarity("", "something") == 0.0
    assert text_similarity("something", "") == 0.0
