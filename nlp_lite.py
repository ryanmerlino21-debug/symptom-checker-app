"""Lightweight, dependency-free stand-ins for two of the four AI modules in
our Milestone 2 architecture: symptom extraction (Named Entity Recognition)
and reference-text matching (Sentence Similarity).

These do NOT call an external AI model or service. They use a hand-built
synonym list and Python's built-in text diffing, so the app keeps its
"no signup, no API key, no network dependency beyond one free NIH lookup"
design. Swapping in a real NER model and a real embedding-based similarity
search is the natural next step once the team picks a model (and, if
needed, an API key) for the final build -- these functions are written so
that swap only touches this one file.
"""

from difflib import SequenceMatcher

from knowledge_base import SYMPTOM_SYNONYMS


def extract_symptoms(text):
    """Scan free text for known symptom phrases and return a set of
    symptom ids (the same ids used by the checkbox questions).

    This is simple substring matching against a hand-curated synonym list,
    not a trained NER model: it will miss phrasing we didn't anticipate,
    can't handle negation (e.g. "no fever" still matches "fever"), and
    doesn't understand duration or severity from free text at all -- those
    are left for the checkboxes. Treat it as a convenience that fills in
    checkboxes the user might otherwise forget, not as a diagnostic input.
    """
    if not text:
        return set()
    lowered = text.lower()
    return {symptom_id for phrase, symptom_id in SYMPTOM_SYNONYMS.items() if phrase in lowered}


def text_similarity(a, b):
    """Return a 0-1 lexical similarity score between two strings using
    Python's built-in difflib.

    This is a crude stand-in for real semantic (embedding-based) sentence
    similarity: it compares character sequences, not meaning, so e.g.
    "tummy hurts" won't score well against "abdominal pain" even though a
    person would consider them the same thing. It's useful mainly as a
    small tie-breaker on top of the checkbox-based symptom match, not as a
    standalone matching method.
    """
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()
