"""Live lookups against the NIH National Library of Medicine's free
Clinical Tables API. No signup, no API key, no rate-limit registration --
it's a public government web service.

Docs: https://clinicaltables.nlm.nih.gov/apidoc/conditions/v3/doc.html
"""

import json

import requests

API_URL = "https://clinicaltables.nlm.nih.gov/api/conditions/v3/search"


def lookup_condition(name):
    """Look up a condition name against the NIH's official condition list.
    Returns {consumer_name, primary_name, icd10_code, icd10_name} or None if
    the lookup fails or finds nothing -- callers should treat this as
    optional enrichment, not a required step."""
    params = {
        "terms": name,
        "maxList": 1,
        "df": "primary_name,consumer_name,icd10cm",
    }
    try:
        resp = requests.get(API_URL, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError):
        return None

    rows = data[3] if len(data) > 3 else []
    if not rows:
        return None

    primary_name, consumer_name, icd10_raw = rows[0]
    icd10_code, icd10_name = None, None
    if icd10_raw:
        try:
            icd10 = json.loads(icd10_raw)
            icd10_code = icd10.get("code")
            icd10_name = icd10.get("name")
        except ValueError:
            pass

    return {
        "primary_name": primary_name,
        "consumer_name": consumer_name,
        "icd10_code": icd10_code,
        "icd10_name": icd10_name,
    }
