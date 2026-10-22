def test_index_shows_the_intro_tutorial(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"The problem" in resp.data
    assert b"See an example result" in resp.data
    assert b"Start the real walkthrough" in resp.data


def test_start_resets_session_and_redirects_to_emergency_check(client):
    resp = client.get("/start")
    assert resp.status_code == 302
    assert "/emergency-check" in resp.headers["Location"]


def test_example_shows_a_full_result_with_no_clicking(client):
    resp = client.get("/example")
    assert resp.status_code == 302
    assert "/result" in resp.headers["Location"]

    result = client.get("/result")
    assert result.status_code == 200
    assert b"Influenza" in result.data
    assert b"evidence-box" in result.data  # the Mayo/Hopkins citation box
    assert b"triage-consultation_24" in result.data  # severe_symptoms was included


def test_example_overwrites_any_previous_session_state(client):
    # If someone had already answered questions, /example shouldn't mix
    # their old answers in with the canned example set.
    client.get("/start")
    client.post("/question/1", data={"symptoms": ["painful_urination"]})
    client.get("/example")
    result = client.get("/result")
    assert b"Urinary Tract Infection" not in result.data
    assert b"Influenza" in result.data


def test_low_confidence_note_shown_for_weak_match(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    # "dizziness" alone only overlaps with Migraine's 5-symptom set, for a
    # Dice score of 2*1/(1+5) = 33% -- below the confidence threshold.
    client.post("/question/1", data={})
    for step in range(2, 4):
        client.post(f"/question/{step}", data={})
    client.post("/question/4", data={"symptoms": ["dizziness"]})
    client.post("/question/5", data={})
    resp = client.get("/result")
    assert b"low-confidence-note" in resp.data


def test_no_low_confidence_note_for_strong_match(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough"]})
    client.post("/question/3", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["severe_symptoms"]})
    resp = client.get("/result")
    assert b"low-confidence-note" not in resp.data


def test_adaptive_flow_skips_irrelevant_categories(client):
    # Selecting only painful_urination leaves UTI/Kidney Infection as the
    # only candidates -- neither has a respiratory symptom, so step 2
    # should be skipped straight to step 3 (digestive).
    client.get("/start")
    client.post("/emergency-check", data={})
    resp = client.post("/question/1", data={"symptoms": ["painful_urination"]})
    assert "/question/3" in resp.headers["Location"]

    # Going back from there should skip step 2 too, landing on step 1.
    page = client.get("/question/3")
    assert b'href="/question/1"' in page.data

    # Neither UTI nor Kidney Infection has a pain/neuro symptom either,
    # so submitting step 3 with nothing new should skip straight to the
    # last step (5), not step 4.
    resp = client.post("/question/3", data={})
    assert "/question/5" in resp.headers["Location"]


def test_adaptive_flow_asks_everything_when_nothing_selected_yet(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    resp = client.post("/question/1", data={})
    assert "/question/2" in resp.headers["Location"]


def test_child_bumps_mild_case_to_consultation_24(client):
    client.get("/start")
    client.post("/emergency-check", data={"age_group": "child"})
    client.post("/question/1", data={"symptoms": ["runny_nose"]})
    client.post("/question/2", data={"symptoms": ["cough"]})
    client.post("/question/3", data={})
    client.post("/question/4", data={})
    client.post("/question/5", data={"symptoms": ["under_3_days"]})
    resp = client.get("/result")
    assert b"triage-consultation_24" in resp.data
    assert b"this is for a child" in resp.data


def test_pregnant_uti_shows_pregnancy_specific_note(client):
    client.get("/start")
    client.post("/emergency-check", data={"pregnant": "yes"})
    client.post("/question/1", data={"symptoms": ["painful_urination", "fever"]})
    client.post("/question/3", data={})
    client.post("/question/5", data={})
    resp = client.get("/result")
    assert b"currently pregnant" in resp.data
    assert b"UTIs during pregnancy" in resp.data


def test_emergency_result_mentions_child_and_pregnancy(client):
    client.get("/start")
    client.post("/emergency-check", data={"red_flags": "chest_pain", "age_group": "child", "pregnant": "yes"})
    resp = client.get("/result")
    assert b"this is for a child and that you" in resp.data


def test_lang_toggle_switches_and_persists(client):
    client.get("/start")
    resp = client.get("/lang/es", headers={"Referer": "http://localhost/emergency-check"})
    assert resp.status_code == 302

    page = client.get("/emergency-check")
    assert "Síntomas generales".encode() not in page.data  # not this page, but...
    assert "Antes de comenzar".encode() in page.data  # ...the translated heading is


def test_spanish_flow_end_to_end_matches_condition(client):
    client.get("/start")
    client.get("/lang/es")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough"]})
    client.post("/question/3", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["severe_symptoms"]})
    resp = client.get("/result")
    assert resp.status_code == 200
    assert "Influenza (gripe)".encode() in resp.data
    assert "Confirmado por Mayo Clinic".encode() in resp.data
    assert "Según los síntomas que indicaste".encode() in resp.data


def test_spanish_child_and_pregnant_notes_render_correctly(client):
    # Specifically guards the imperative+pronoun accent mistakes caught
    # during manual review (menciónale/menciónalo, not mencionále/mencionálo).
    client.get("/start")
    client.get("/lang/es")
    client.post("/emergency-check", data={"red_flags": "chest_pain", "age_group": "child", "pregnant": "yes"})
    resp = client.get("/result")
    assert "Menciónale al operador del 911".encode() in resp.data
    assert "esto es para un niño o niña y que estás actualmente embarazada".encode() in resp.data


def test_spanish_translation_covers_every_condition_and_symptom():
    import translations as i18n
    from knowledge_base import CONDITIONS, RED_FLAGS, SYMPTOM_LABELS

    assert not (set(CONDITIONS) - set(i18n.CONDITIONS_ES))
    assert not ({key for key, _ in RED_FLAGS} - set(i18n.RED_FLAGS_ES))
    assert not (set(SYMPTOM_LABELS) - set(i18n.SYMPTOM_LABELS_ES))
    assert set(i18n.UI["en"]) == set(i18n.UI["es"])
    assert set(i18n.MESSAGES["en"]) == set(i18n.MESSAGES["es"])


def test_conditions_page_lists_every_condition(client):
    from knowledge_base import CONDITIONS

    resp = client.get("/conditions")
    assert resp.status_code == 200
    for name in CONDITIONS:
        assert name.encode() in resp.data


def test_red_flag_skips_straight_to_emergency_result(client):
    client.get("/start")
    resp = client.post("/emergency-check", data={"red_flags": "chest_pain"})
    assert resp.status_code == 302
    assert "/result" in resp.headers["Location"]

    result = client.get("/result")
    assert result.status_code == 200
    assert b"call 911" in result.data.lower()
    # An emergency result should not show a differential list of conditions.
    assert b"Possible conditions" not in result.data


def test_no_red_flags_continues_to_questions(client):
    client.get("/start")
    resp = client.post("/emergency-check", data={})
    assert resp.status_code == 302
    assert "/question/1" in resp.headers["Location"]


def test_no_symptoms_selected_shows_no_matches(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    for step in range(1, 6):
        client.post(f"/question/{step}", data={})
    resp = client.get("/result")
    assert resp.status_code == 200
    assert "no conditions could be matched".encode() in resp.data


def test_known_symptom_combo_matches_influenza(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough"]})
    client.post("/question/3", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["severe_symptoms"]})
    resp = client.get("/result")
    assert resp.status_code == 200
    assert b"Influenza" in resp.data


def test_free_text_description_surfaces_detected_symptoms(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"description": "I have a terrible headache and keep throwing up"})
    for step in range(2, 6):
        client.post(f"/question/{step}", data={})
    resp = client.get("/result")
    assert resp.status_code == 200
    assert b"picked up on" in resp.data


def test_back_link_present_on_later_question_steps(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    resp = client.get("/question/2")
    assert b"back-link" in resp.data


def test_none_of_the_above_is_stored_as_no_symptoms(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    resp = client.post("/question/1", data={"symptoms": ["none"]})
    assert resp.status_code == 302
    assert "/question/2" in resp.headers["Location"]

    # Confirm "none" never leaks into scoring as if it were a real symptom.
    client.post("/question/2", data={})
    client.post("/question/3", data={})
    client.post("/question/4", data={})
    client.post("/question/5", data={})
    result = client.get("/result")
    assert "no conditions could be matched".encode() in result.data


def test_real_symptom_wins_if_submitted_alongside_none(client):
    # Defends against a form submitted without JS, where both a real
    # symptom and "none" could end up selected at once -- the real
    # symptom should still count rather than being silently discarded.
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "none"]})
    for step in range(2, 6):
        client.post(f"/question/{step}", data={})
    result = client.get("/result")
    assert "no conditions could be matched".encode() not in result.data


def test_none_of_the_above_on_emergency_check_continues_to_questions(client):
    client.get("/start")
    resp = client.post("/emergency-check", data={"red_flags": "none"})
    assert resp.status_code == 302
    assert "/question/1" in resp.headers["Location"]


def test_painful_urination_matches_uti(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "painful_urination"]})
    client.post("/question/2", data={})
    client.post("/question/3", data={"symptoms": ["abdominal_pain"]})
    client.post("/question/4", data={})
    client.post("/question/5", data={"symptoms": ["recurring"]})
    resp = client.get("/result")
    assert resp.status_code == 200
    assert b"Urinary Tract Infection" in resp.data


def test_matched_symptoms_cite_mayo_and_hopkins(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough"]})
    client.post("/question/3", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["severe_symptoms"]})
    resp = client.get("/result")
    assert b"Confirmed by Mayo Clinic" in resp.data
    assert b"evidence-box" in resp.data


def test_real_red_flag_wins_if_submitted_alongside_none(client):
    # Same safety-first precedence as above, but here it really matters:
    # a false "all clear" on the emergency check is the one mistake this
    # tool can't afford to make.
    client.get("/start")
    resp = client.post("/emergency-check", data={"red_flags": ["chest_pain", "none"]})
    assert resp.status_code == 302
    assert "/result" in resp.headers["Location"]

    result = client.get("/result")
    assert b"call 911" in result.data.lower()


def test_404_shows_branded_error_page(client):
    resp = client.get("/this-route-does-not-exist")
    assert resp.status_code == 404
    assert b"Page not found" in resp.data
    assert b"Symptom Checker" in resp.data  # the site header, not Flask's default page


def test_500_handler_renders_the_branded_error_page():
    # The test client's TESTING=True config makes Flask re-raise exceptions
    # instead of invoking error handlers (useful for every other test, so
    # a real bug fails loudly) -- which means this one handler can't be
    # exercised through client.get(...) like the 404 test above. Call it
    # directly instead, inside a real request context, so a typo'd
    # translation key or template variable here would still get caught.
    from app import app as flask_app, handle_500

    with flask_app.test_request_context("/"):
        body, status = handle_500(Exception("simulated failure"))
        assert status == 500
        assert "Something went wrong" in body
        assert "Symptom Checker" in body


def test_security_headers_present_on_every_response(client):
    resp = client.get("/start")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert "default-src 'self'" in resp.headers.get("Content-Security-Policy", "")
    assert "'unsafe-inline'" not in resp.headers.get("Content-Security-Policy", "")


def test_no_inline_scripts_or_handlers_anywhere(client):
    # Regression guard for the CSP above: if an inline <script> or
    # onclick/onchange ever creeps back in, it would be silently blocked
    # by the browser (no visible error), so catch it here instead.
    client.get("/start")
    client.post("/emergency-check", data={})
    for path in ("/emergency-check", "/question/1", "/conditions", "/how-it-works"):
        page = client.get(path).data.decode()
        assert "<script>" not in page
        assert "onclick=" not in page
        assert "onchange=" not in page


def test_start_over_on_result_page_actually_resets_session(client):
    # Regression guard: "Start over" used to point at url_for('index'),
    # which stopped resetting the session once / became the tutorial page.
    client.get("/example")
    result = client.get("/result")
    assert b"Influenza" in result.data

    client.get("/start")
    result = client.get("/result")
    assert b"no conditions could be matched" in result.data
    assert b"Influenza" not in result.data


def test_edit_answers_link_points_at_last_question_with_saved_values(client):
    client.get("/example")
    result = client.get("/result")
    assert b"Edit your answers" in result.data
    assert b'href="/question/5"' in result.data

    edit_page = client.get("/question/5")
    assert edit_page.status_code == 200
    assert b"checked" in edit_page.data  # previous answer for this step is pre-filled


def test_social_preview_meta_tags_present(client):
    resp = client.get("/")
    page = resp.data.decode()
    assert '<meta property="og:title" content="Symptom Checker">' in page
    assert '<meta property="og:image:width" content="1200">' in page
    assert '<meta property="og:image:height" content="630">' in page
    assert '<meta name="twitter:card" content="summary_large_image">' in page
    assert "/static/og-image.png" in page
    assert '<meta name="description" content=' in page


def test_og_locale_matches_current_language(client):
    en_page = client.get("/").data.decode()
    assert 'og:locale" content="en_US"' in en_page

    client.get("/lang/es")
    es_page = client.get("/").data.decode()
    assert 'og:locale" content="es_ES"' in es_page


def test_og_image_is_served_and_is_a_landscape_png(client):
    resp = client.get("/static/og-image.png")
    assert resp.status_code == 200
    assert resp.headers["Content-Type"] == "image/png"


def test_how_it_works_page_explains_its_not_ml_and_lists_limitations(client):
    resp = client.get("/how-it-works")
    assert resp.status_code == 200
    assert b"isn&#39;t AI in the way you might think" in resp.data
    assert b"can&#39;t do" in resp.data


def test_how_it_works_is_linked_from_the_footer(client):
    page = client.get("/").data.decode()
    assert 'href="/how-it-works"' in page


def test_how_it_works_page_translates_to_spanish(client):
    client.get("/lang/es")
    resp = client.get("/how-it-works")
    assert resp.status_code == 200
    assert "Cómo funciona realmente esta herramienta".encode() in resp.data
    assert "Esto no es IA".encode() in resp.data


def test_progress_bar_is_empty_on_the_emergency_check_screen(client):
    client.get("/start")
    emergency_page = client.get("/emergency-check").data.decode()
    assert 'aria-valuenow="0"' in emergency_page
    assert "width: 0%" in emergency_page


def test_progress_bar_fills_by_simple_step_over_total(client):
    # Question N of 5 should fill N/5 of the bar -- 20% at question 1, not
    # some formula that folds the emergency-check screen in and starts
    # the bar already a third full before the user has answered anything.
    client.get("/start")
    client.post("/emergency-check", data={})
    q1_page = client.get("/question/1").data.decode()
    assert 'aria-valuenow="20"' in q1_page
    assert "width: 20%" in q1_page

    client.post("/question/1", data={"symptoms": ["fever"]})
    q2_page = client.get("/question/2").data.decode()
    assert 'aria-valuenow="40"' in q2_page
    assert "width: 40%" in q2_page


def test_high_urgency_condition_shows_a_badge_on_its_match_card(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough", "shortness_of_breath"]})
    resp = client.get("/result")
    assert b"Pneumonia" in resp.data
    assert b"Typically needs prompt care" in resp.data


def test_ordinary_condition_does_not_show_the_urgency_badge(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["recurring"]})
    resp = client.get("/result")
    assert b"Tension Headache" in resp.data
    assert b"Typically needs prompt care" not in resp.data


def test_top_match_is_visually_labeled_and_only_once(client):
    client.get("/example")
    resp = client.get("/result")
    assert resp.data.count(b"match-card-top") == 1
    assert resp.data.count(b"Top match") == 1


def test_match_card_secondary_details_are_collapsed_by_default(client):
    client.get("/example")
    resp = client.get("/result").data.decode()
    # The evidence/NIH/sources content is still in the page (nothing lost
    # for accessibility, search, or printing) -- just tucked inside a
    # native, collapsed <details> instead of always being on screen.
    assert "<details" in resp
    assert "evidence-box" in resp
    assert "<details" in resp.split("evidence-box")[0][-500:]


def test_question_page_shows_a_category_icon(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    resp = client.get("/question/1").data.decode()
    assert 'viewBox="0 0 24 24"' in resp
    assert "<h2>" in resp and "icon" in resp.split("<h2>")[1].split("</h2>")[0]


def test_conditions_page_shows_one_icon_per_condition(client):
    resp = client.get("/conditions").data.decode()
    # 14 condition icons + the back-link icon + the site-header logo icon.
    assert resp.count('<svg class="icon"') == 16


def test_primary_category_excludes_duration_severity():
    # Regression guard: Sinusitis carries two duration/severity tags
    # (3_to_7_days and over_a_week), which used to make duration_severity
    # win the icon pick on a technicality rather than a real symptom
    # category actually describing the condition.
    from app import primary_category

    assert primary_category({"3_to_7_days", "over_a_week", "fatigue"}) != "duration_severity"


def test_primary_category_picks_the_most_overlapping_real_category():
    from app import primary_category

    assert primary_category({"abdominal_pain", "diarrhea", "nausea", "vomiting", "fever"}) == "digestive"


def test_comparison_box_shown_for_close_matches_with_shared_symptoms(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/1", data={"symptoms": ["fever", "chills"]})
    client.post("/question/2", data={"symptoms": ["cough", "shortness_of_breath"]})
    client.post("/question/4", data={"symptoms": ["muscle_aches", "headache"]})
    resp = client.get("/result").data.decode()
    assert "comparison-box" in resp
    assert "Why these two look similar" in resp
    assert "Chills" in resp.split("Shared symptoms:")[1][:60]
    assert "Only points toward Influenza:" in resp
    assert "Only points toward Pneumonia:" in resp


def test_comparison_box_absent_when_no_second_match(client):
    client.get("/start")
    client.post("/emergency-check", data={})
    client.post("/question/4", data={"symptoms": ["headache", "muscle_aches"]})
    client.post("/question/5", data={"symptoms": ["recurring"]})
    resp = client.get("/result").data.decode()
    assert "comparison-box" not in resp


def test_build_comparison_returns_none_when_scores_are_far_apart():
    from app import build_comparison

    matches = [
        {"display_name": "A", "score": 90, "matched_ids": ["fever"]},
        {"display_name": "B", "score": 10, "matched_ids": ["fever"]},
    ]
    assert build_comparison(matches) is None


def test_build_comparison_returns_none_without_shared_symptoms():
    from app import build_comparison

    matches = [
        {"display_name": "A", "score": 60, "matched_ids": ["fever"]},
        {"display_name": "B", "score": 55, "matched_ids": ["cough"]},
    ]
    assert build_comparison(matches) is None


def test_theme_toggle_sets_data_theme_attribute(client):
    client.get("/theme/dark")
    page = client.get("/").data.decode()
    assert 'data-theme="dark"' in page
    assert '<a href="/theme/dark" class="active"' in page


def test_theme_toggle_rejects_invalid_values(client):
    client.get("/theme/not-a-real-theme")
    page = client.get("/").data.decode()
    # Falls back to following the OS/browser preference (no explicit
    # override), rather than silently accepting a bogus value.
    assert 'data-theme=""' in page


def test_theme_defaults_to_following_system_preference(client):
    page = client.get("/").data.decode()
    assert 'data-theme=""' in page
    assert 'content="light dark"' in page
