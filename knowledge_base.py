# Hand-curated symptom/condition data based on general public medical
# information of the kind published by sources like Mayo Clinic and Johns
# Hopkins Medicine. The matching logic below is our own simple scoring, not
# a licensed diagnostic engine. Results are enriched at display time with
# live, official data from the NIH's free Clinical Tables API (see
# nlm_client.py) -- no signup or API key required for any of this.
#
# Each condition also links out to its own Mayo Clinic and Johns Hopkins
# Medicine patient-education page (mayo_url / hopkins_url) so the result
# screen cites specific, authoritative articles rather than a generic
# homepage link. Every URL below was confirmed via live search, not
# guessed -- a couple of conditions don't have a page with that exact
# name (e.g. Mayo's gastroenteritis article lives under "first aid", and
# the closest Johns Hopkins page for Kidney Infection is their general
# urinary tract infections article, which covers it directly).
#
# Every condition's "symptoms" set was individually checked against what
# Mayo Clinic and/or Johns Hopkins actually list for that condition (not
# just plausible-sounding guesses), so a match on the results page reflects
# a real overlap with those two sources, not just our own assumptions. Two
# links we'd originally included didn't hold up under that check and were
# removed: fatigue for Tension Headache (Johns Hopkins lists fatigue as a
# *trigger* of tension headaches, not a symptom of having one) and
# sensitivity to light for Seasonal Allergies (Mayo's actual eye symptoms
# are itching/redness/tearing, not photophobia). We also added "Pain or
# burning when urinating" as a checkbox, since it's the single symptom
# both Mayo and Johns Hopkins list first for UTI and Kidney Infection, and
# the app previously had no way to capture it at all.

QUESTIONS = [
    {
        "id": "general",
        "title": "General symptoms",
        "subtitle": "Select any that apply",
        "options": [
            ("fever", "Fever"),
            ("chills", "Chills"),
            ("fatigue", "Fatigue / low energy"),
            ("night_sweats", "Night sweats"),
            ("weight_loss", "Unexplained weight loss"),
            ("painful_urination", "Pain or burning when urinating"),
        ],
    },
    {
        "id": "respiratory",
        "title": "Respiratory & throat symptoms",
        "subtitle": "Select any that apply",
        "options": [
            ("cough", "Cough"),
            ("sore_throat", "Sore throat"),
            ("shortness_of_breath", "Shortness of breath"),
            ("runny_nose", "Runny or stuffy nose"),
            ("loss_of_taste_smell", "Loss of taste or smell"),
        ],
    },
    {
        "id": "digestive",
        "title": "Digestive symptoms",
        "subtitle": "Select any that apply",
        "options": [
            ("nausea", "Nausea"),
            ("vomiting", "Vomiting"),
            ("diarrhea", "Diarrhea"),
            ("abdominal_pain", "Abdominal pain"),
            ("loss_of_appetite", "Loss of appetite"),
        ],
    },
    {
        "id": "pain_neuro",
        "title": "Pain & neurological symptoms",
        "subtitle": "Select any that apply",
        "options": [
            ("headache", "Headache"),
            ("muscle_aches", "Muscle aches"),
            ("joint_pain", "Joint pain"),
            ("dizziness", "Dizziness"),
            ("sensitivity_to_light", "Sensitivity to light"),
        ],
    },
    {
        "id": "duration_severity",
        "title": "Duration & severity",
        "subtitle": "Select any that apply",
        "options": [
            ("under_3_days", "Symptoms started less than 3 days ago"),
            ("3_to_7_days", "Symptoms have lasted 3-7 days"),
            ("over_a_week", "Symptoms have lasted more than a week"),
            ("severe_symptoms", "Symptoms feel severe or are getting worse"),
            ("recurring", "Symptoms keep coming back"),
        ],
    },
]

# id -> display label, built once from QUESTIONS so the rest of the app
# never has to show a raw internal id like "under_3_days" to a user.
SYMPTOM_LABELS = {key: label for q in QUESTIONS for key, label in q["options"]}

# Warning-sign symptoms asked on their own page, before the regular
# questions. These are NOT part of the symptom vocabulary used for
# condition scoring -- checking any one of these sends the user straight
# to an emergency-care message instead of a differential list, which is
# the safer behavior for genuinely serious symptoms.
RED_FLAGS = [
    ("chest_pain", "Chest pain or pressure"),
    ("trouble_breathing", "Severe trouble breathing, or shortness of breath at rest"),
    ("stroke_signs", "Sudden face drooping, arm weakness, or slurred speech"),
    ("severe_bleeding", "Heavy bleeding that won't stop"),
    ("coughing_blood", "Coughing up or vomiting blood"),
    ("allergic_reaction", "Throat swelling or a severe allergic reaction"),
    ("severe_abdominal_pain", "Sudden, severe abdominal pain"),
    ("confusion_fainting", "New confusion, fainting, or unresponsiveness"),
    ("self_harm", "Thoughts of harming yourself or someone else"),
]

# Conditions where even a moderate symptom match should nudge the urgency
# banner toward "see someone sooner," since these are more likely than the
# rest of the list to need prompt treatment.
HIGH_URGENCY_CONDITIONS = {"Pneumonia", "Kidney Infection"}

# Free-text phrase -> symptom id, for the optional "describe your symptoms"
# box. This is a hand-built synonym lookup, not a trained NER model -- it
# does simple substring matching, so it will miss phrasing we didn't
# anticipate and can't handle negation (e.g. "no fever" still matches
# "fever"). See nlp_lite.py for how it's used and what it's a stand-in for.
SYMPTOM_SYNONYMS = {
    "fever": "fever",
    "temperature": "fever",
    "chills": "chills",
    "shivering": "chills",
    "fatigue": "fatigue",
    "tired": "fatigue",
    "exhausted": "fatigue",
    "low energy": "fatigue",
    "no energy": "fatigue",
    "night sweat": "night_sweats",
    "sweating at night": "night_sweats",
    "losing weight": "weight_loss",
    "weight loss": "weight_loss",
    "lost weight": "weight_loss",
    "cough": "cough",
    "coughing": "cough",
    "sore throat": "sore_throat",
    "throat hurts": "sore_throat",
    "scratchy throat": "sore_throat",
    "shortness of breath": "shortness_of_breath",
    "trouble breathing": "shortness_of_breath",
    "can't breathe": "shortness_of_breath",
    "cant breathe": "shortness_of_breath",
    "hard to breathe": "shortness_of_breath",
    "runny nose": "runny_nose",
    "stuffy nose": "runny_nose",
    "congested": "runny_nose",
    "congestion": "runny_nose",
    "loss of taste": "loss_of_taste_smell",
    "loss of smell": "loss_of_taste_smell",
    "can't smell": "loss_of_taste_smell",
    "can't taste": "loss_of_taste_smell",
    "nausea": "nausea",
    "nauseous": "nausea",
    "queasy": "nausea",
    "vomit": "vomiting",
    "throwing up": "vomiting",
    "threw up": "vomiting",
    "diarrhea": "diarrhea",
    "loose stool": "diarrhea",
    "abdominal pain": "abdominal_pain",
    "stomach pain": "abdominal_pain",
    "stomach ache": "abdominal_pain",
    "belly pain": "abdominal_pain",
    "stomach hurts": "abdominal_pain",
    "loss of appetite": "loss_of_appetite",
    "not hungry": "loss_of_appetite",
    "no appetite": "loss_of_appetite",
    "headache": "headache",
    "head hurts": "headache",
    "head ache": "headache",
    "muscle ache": "muscle_aches",
    "body ache": "muscle_aches",
    "sore muscles": "muscle_aches",
    "joint pain": "joint_pain",
    "joints hurt": "joint_pain",
    "achy joints": "joint_pain",
    "dizzy": "dizziness",
    "dizziness": "dizziness",
    "lightheaded": "dizziness",
    "sensitive to light": "sensitivity_to_light",
    "light hurts my eyes": "sensitivity_to_light",
    "bright light bothers": "sensitivity_to_light",
    "burning when i pee": "painful_urination",
    "burns when i pee": "painful_urination",
    "painful urination": "painful_urination",
    "pain when urinating": "painful_urination",
    "pain when i pee": "painful_urination",
    "hurts to pee": "painful_urination",
}

CONDITIONS = {
    "Common Cold": {
        "symptoms": {"runny_nose", "sore_throat", "cough", "under_3_days", "fatigue"},
        "description": (
            "A mild viral infection of the nose and throat that usually "
            "resolves on its own within 7-10 days."
        ),
        "seek_care": "See a doctor if symptoms last more than 10 days or worsen significantly.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/common-cold/symptoms-causes/syc-20351605",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/common-cold",
    },
    "Influenza": {
        "symptoms": {"fever", "chills", "muscle_aches", "fatigue", "cough", "headache", "severe_symptoms"},
        "description": (
            "A contagious respiratory illness caused by influenza viruses, "
            "often with sudden onset and more severe than a cold."
        ),
        "seek_care": "Seek care for difficulty breathing, persistent chest pain, or symptoms that improve then return worse.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/flu/symptoms-causes/syc-20351719",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/influenza",
    },
    "COVID-19": {
        "symptoms": {"fever", "cough", "fatigue", "loss_of_taste_smell", "shortness_of_breath", "sore_throat", "muscle_aches"},
        "description": (
            "An infection caused by the SARS-CoV-2 virus, ranging from mild "
            "to serious respiratory illness."
        ),
        "seek_care": "Seek immediate care for trouble breathing, persistent chest pain, confusion, or bluish lips/face.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/coronavirus/symptoms-causes/syc-20479963",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/coronavirus",
    },
    "Migraine": {
        "symptoms": {"headache", "sensitivity_to_light", "nausea", "dizziness", "recurring"},
        "description": (
            "A neurological condition causing intense, often one-sided "
            "headaches, sometimes with nausea and light sensitivity."
        ),
        "seek_care": "See a doctor if this is the 'worst headache of your life' or comes with confusion, vision loss, or weakness.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/migraine-headache/symptoms-causes/syc-20360201",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/headache/migraine-headaches",
    },
    "Tension Headache": {
        "symptoms": {"headache", "muscle_aches", "recurring"},
        "description": (
            "The most common type of headache: mild to moderate dull pain, "
            "often described as a tight band around the head, usually "
            "linked to stress or muscle tension -- unlike migraine, it "
            "doesn't typically come with nausea or light sensitivity."
        ),
        "seek_care": "See a doctor if headaches become frequent, severe, or come with vision changes, confusion, or weakness.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/tension-headache/symptoms-causes/syc-20353977",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/headache/tension-headaches",
    },
    "Gastroenteritis": {
        "symptoms": {"nausea", "vomiting", "diarrhea", "abdominal_pain", "fever", "loss_of_appetite", "under_3_days"},
        "description": (
            "Inflammation of the stomach and intestines, usually viral, "
            "causing digestive upset."
        ),
        "seek_care": "Seek care for signs of dehydration, blood in stool/vomit, or symptoms lasting more than a few days.",
        "mayo_url": "https://www.mayoclinic.org/first-aid/first-aid-gastroenteritis/basics/art-20056595",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/understanding-viral-gastroenteritis",
    },
    "Strep Throat": {
        "symptoms": {"sore_throat", "fever", "headache", "under_3_days"},
        "description": (
            "A bacterial infection of the throat and tonsils that typically "
            "requires antibiotic treatment."
        ),
        "seek_care": "See a doctor for testing and possible antibiotics, especially with fever and severe throat pain.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/strep-throat/symptoms-causes/syc-20350338",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/strep-throat",
    },
    "Seasonal Allergies": {
        "symptoms": {"runny_nose", "fatigue", "recurring", "cough"},
        "description": (
            "An immune reaction to environmental allergens like pollen, "
            "causing nasal and eye symptoms."
        ),
        "seek_care": "See a doctor if over-the-counter antihistamines don't help or symptoms interfere with daily life.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/hay-fever/symptoms-causes/syc-20373039",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/seasonal-allergies",
    },
    "Sinusitis": {
        "symptoms": {"headache", "runny_nose", "3_to_7_days", "fatigue", "over_a_week"},
        "description": (
            "Inflammation or infection of the sinuses, often following a "
            "cold, causing facial pressure and congestion."
        ),
        "seek_care": "See a doctor if symptoms last more than 10 days or you have severe facial pain and fever.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/acute-sinusitis/symptoms-causes/syc-20351671",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/sinusitis",
    },
    "Bronchitis": {
        "symptoms": {"cough", "sore_throat", "fatigue", "chills", "shortness_of_breath", "over_a_week"},
        "description": (
            "Inflammation of the airways leading to the lungs, usually "
            "following a cold or flu, causing a cough that can linger for "
            "weeks after other symptoms fade."
        ),
        "seek_care": "See a doctor if your cough lasts more than 3 weeks, you cough up blood, or you develop a high fever or shortness of breath.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/bronchitis/symptoms-causes/syc-20355566",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/acute-bronchitis",
    },
    "Pneumonia": {
        "symptoms": {"fever", "chills", "cough", "fatigue", "shortness_of_breath", "severe_symptoms"},
        "description": (
            "A lung infection that can range from mild to serious, causing "
            "cough, fever, chills, and difficulty breathing -- generally "
            "more severe than a typical cold or flu."
        ),
        "seek_care": "Seek prompt medical care for chest pain when breathing, rapid or difficult breathing, confusion, or a fever that doesn't improve -- this can become serious quickly, especially in older adults.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/pneumonia/symptoms-causes/syc-20354204",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/pneumonia",
    },
    "Urinary Tract Infection": {
        "symptoms": {"abdominal_pain", "fever", "painful_urination", "recurring"},
        "description": (
            "A bacterial infection anywhere in the urinary system, commonly "
            "causing pain and urinary symptoms."
        ),
        "seek_care": "See a doctor promptly, especially with fever or back pain, since untreated UTIs can spread to the kidneys.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/urinary-tract-infection/symptoms-causes/syc-20353447",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/urinary-tract-infections",
    },
    "Kidney Infection": {
        "symptoms": {"fever", "chills", "abdominal_pain", "nausea", "vomiting", "severe_symptoms", "painful_urination"},
        "description": (
            "A urinary tract infection that has spread to one or both "
            "kidneys, often causing fever, chills, nausea, and back or "
            "side pain in addition to urinary symptoms."
        ),
        "seek_care": "Seek prompt medical care for fever, chills, persistent vomiting, or back/side pain -- kidney infections usually need antibiotics and can become serious if untreated.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/kidney-infection/symptoms-causes/syc-20353387",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/urinary-tract-infections",
    },
    "Mononucleosis": {
        "symptoms": {"fatigue", "fever", "sore_throat", "over_a_week", "night_sweats"},
        "description": (
            "A viral infection (often Epstein-Barr virus) causing prolonged "
            "fatigue, fever, and swollen lymph nodes."
        ),
        "seek_care": "See a doctor if fatigue is severe or persists for weeks, or if you have upper-left abdominal pain (spleen involvement).",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/mononucleosis/symptoms-causes/syc-20350328",
        "hopkins_url": "https://www.hopkinsmedicine.org/health/conditions-and-diseases/infectious-mononucleosis",
    },
}
