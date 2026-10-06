from knowledge_base import CONDITIONS, QUESTIONS, RED_FLAGS, SYMPTOM_LABELS


def test_every_condition_has_both_source_urls():
    for name, info in CONDITIONS.items():
        assert info.get("mayo_url", "").startswith("https://www.mayoclinic.org/"), name
        assert info.get("hopkins_url", "").startswith("https://www.hopkinsmedicine.org/"), name


def test_every_condition_symptom_is_a_known_id():
    for name, info in CONDITIONS.items():
        for symptom_id in info["symptoms"]:
            assert symptom_id in SYMPTOM_LABELS, f"{name} uses unknown symptom id {symptom_id!r}"


def test_red_flag_ids_dont_collide_with_symptom_ids():
    red_flag_ids = {key for key, _ in RED_FLAGS}
    assert red_flag_ids.isdisjoint(SYMPTOM_LABELS.keys())


def test_question_option_ids_are_unique():
    all_ids = [key for q in QUESTIONS for key, _ in q["options"]]
    assert len(all_ids) == len(set(all_ids))
