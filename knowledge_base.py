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
# homepage link.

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
        "symptoms": {"runny_nose", "sensitivity_to_light", "fatigue", "recurring", "cough"},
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
    "Urinary Tract Infection": {
        "symptoms": {"abdominal_pain", "fever", "fatigue", "recurring"},
        "description": (
            "A bacterial infection anywhere in the urinary system, commonly "
            "causing pain and urinary symptoms."
        ),
        "seek_care": "See a doctor promptly, especially with fever or back pain, since untreated UTIs can spread to the kidneys.",
        "mayo_url": "https://www.mayoclinic.org/diseases-conditions/urinary-tract-infection/symptoms-causes/syc-20353447",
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
