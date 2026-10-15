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


def test_painful_urination_option_exists_and_is_used():
    # Added because UTI and Kidney Infection otherwise had no checkbox for
    # their single most-cited symptom on both Mayo Clinic and Johns
    # Hopkins -- see the top-of-file comment for the audit this came from.
    assert "painful_urination" in SYMPTOM_LABELS
    assert "painful_urination" in CONDITIONS["Urinary Tract Infection"]["symptoms"]
    assert "painful_urination" in CONDITIONS["Kidney Infection"]["symptoms"]


def test_unconfirmed_symptom_links_were_removed():
    # Johns Hopkins lists fatigue as a *trigger* of tension headaches, not
    # a symptom of having one; Mayo's hay fever eye symptoms are
    # itching/redness/tearing, not light sensitivity. Neither link held up
    # under a direct source check, so both were removed.
    assert "fatigue" not in CONDITIONS["Tension Headache"]["symptoms"]
    assert "sensitivity_to_light" not in CONDITIONS["Seasonal Allergies"]["symptoms"]
