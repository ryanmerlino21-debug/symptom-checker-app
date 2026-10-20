"""Lightweight, dependency-free stand-ins for two of the four AI modules in
our Milestone 2 architecture: symptom extraction (Named Entity Recognition)
and reference-text matching (Sentence Similarity).

These do NOT call an external AI model or service. They use a hand-built
synonym list and a hand-written TF-IDF + cosine similarity implementation,
so the app keeps its "no signup, no API key, no network dependency beyond
one free NIH lookup" design. Swapping in a real NER model and a real
embedding-based similarity search is the natural next step once the team
picks a model (and, if needed, an API key) for the final build -- these
functions are written so that swap only touches this one file.
"""

import math
import re
from collections import Counter

from knowledge_base import CONDITIONS, SYMPTOM_LABELS, SYMPTOM_SYNONYMS

_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)  # letters only, unicode-aware (handles á/é/í/ó/ú/ñ)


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


def _tokenize(text):
    return _WORD_RE.findall(text.lower())


def _build_corpus_idf():
    """Pre-computes inverse-document-frequency weights from this app's own
    14 condition descriptions (the same reference text app.py blends a
    free-text description against) -- a real corpus, not a guess -- so
    words that show up in most conditions ("symptoms", "medical", ...)
    get automatically down-weighted and words that actually distinguish
    one condition from another get more say. Runs once at import time.

    Uses the same smoothed-IDF formula scikit-learn's TfidfVectorizer
    uses by default: log((1 + n_docs) / (1 + df)) + 1, so a term that
    appears in every document still gets a small positive weight instead
    of being zeroed out.
    """
    doc_term_sets = []
    for info in CONDITIONS.values():
        reference = info["description"] + " " + " ".join(SYMPTOM_LABELS[s] for s in info["symptoms"])
        doc_term_sets.append(set(_tokenize(reference)))

    n_docs = len(doc_term_sets)
    doc_frequency = Counter()
    for terms in doc_term_sets:
        doc_frequency.update(terms)

    return {term: math.log((1 + n_docs) / (1 + df)) + 1 for term, df in doc_frequency.items()}


_IDF = _build_corpus_idf()
_DEFAULT_IDF = 1.0  # a word absent from our 14-condition corpus still counts, just at a neutral weight


def _tfidf_vector(tokens):
    if not tokens:
        return {}
    counts = Counter(tokens)
    total = len(tokens)
    return {term: (count / total) * _IDF.get(term, _DEFAULT_IDF) for term, count in counts.items()}


def text_similarity(a, b):
    """Return a 0-1 similarity score between two strings using TF-IDF +
    cosine similarity -- a standard, well-understood text-similarity
    technique (the same two ideas behind most search engines and the
    scikit-learn `TfidfVectorizer` most intro-NLP courses teach),
    implemented here in plain Python instead of pulling in the
    scikit-learn/numpy/scipy dependency chain.

    We checked: scikit-learn does have wheels for this project's Python
    version, but the full chain is tens of MB for one similarity score,
    and it would slow Render's free-tier cold start (already ~30-60s)
    even further for very little benefit over a ~40-line hand-written
    version. Term weights (IDF) come from this app's own condition
    descriptions -- see `_build_corpus_idf` -- computed once at import
    time, not re-derived from scratch on every call.

    Still a lexical method, not a semantic one: "tummy hurts" and
    "abdominal pain" share no words, so this won't connect them the way
    a real embedding model would -- that gap is real, and it's called
    out on the "How this tool works" page rather than hidden.
    """
    if not a or not b:
        return 0.0
    tokens_a = _tokenize(a)
    tokens_b = _tokenize(b)
    if not tokens_a or not tokens_b:
        return 0.0

    vec_a = _tfidf_vector(tokens_a)
    vec_b = _tfidf_vector(tokens_b)
    common_terms = set(vec_a) & set(vec_b)
    if not common_terms:
        return 0.0

    dot_product = sum(vec_a[term] * vec_b[term] for term in common_terms)
    norm_a = math.sqrt(sum(weight * weight for weight in vec_a.values()))
    norm_b = math.sqrt(sum(weight * weight for weight in vec_b.values()))
    if not norm_a or not norm_b:
        return 0.0

    return dot_product / (norm_a * norm_b)
