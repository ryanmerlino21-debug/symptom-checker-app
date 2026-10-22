"""Spanish (es) translations layered on top of the English data in
knowledge_base.py. English stays the single source of truth for IDs,
scoring logic, and the Mayo/Hopkins source links (neither site's English
article was swapped for a Spanish equivalent -- see the README); this
file only adds an "es" display layer alongside it.

Translated by the development team for a class project using general
Spanish, not reviewed by a certified medical translator or a native/
fluent Spanish speaker -- treat the medical terminology here the same
way we treat every other simplified piece of this app: useful, but
unverified, and due for review before anyone relies on it for real
guidance.
"""

from knowledge_base import QUESTIONS, RED_FLAGS

# ----------------------------------------------------------------------
# Static UI chrome (buttons, labels, headings, disclaimers)
# ----------------------------------------------------------------------
UI = {
    "en": {
        "site_title": "Symptom Checker",
        "tagline": "Educational symptom guidance — not a diagnosis",
        "meta_description": "Check your symptoms, get possible explanations grounded in Mayo Clinic and Johns Hopkins sources, and know when to seek care. Educational only, free, no account needed -- in English and Spanish.",
        "emergency_banner": "If this is a medical emergency, call 911 (or your local emergency number) right away.",
        "browse_conditions_link": "Browse all conditions in this tool",
        "how_it_works_link": "How this tool actually works",
        "how_it_works_heading": "How this tool actually works",
        "how_it_works_subtitle": "A plain-language look at what's really happening behind the scenes.",
        "how_it_works_not_ai_heading": "This isn't AI in the way you might think",
        "how_it_works_not_ai_text": "There's no machine learning model and no language model generating these results. This is a rule-based matcher: when you select symptoms, the app checks them against a small, hand-curated table of symptom sets for each condition, and ranks conditions by how closely your selections overlap with each one's known symptom list. The free-text box works the same way underneath -- it looks for known symptom phrases in what you typed; it doesn't \"understand\" language the way a chatbot does. The emergency red-flag check is the same kind of fixed checklist, not a judgment call -- selecting one of a known list of serious symptoms always takes you straight to the emergency message, every time, with no ambiguity.",
        "how_it_works_limitations_heading": "What this tool can't do",
        "how_it_works_limitations_text": "It can't examine you, ask an open-ended follow-up question, or see anything beyond the fixed set of symptom checkboxes on this site. The match percentages are simple symptom-overlap scores, not calibrated medical probabilities -- a 70% match means 70% of that condition's listed symptoms matched what you picked, nothing more. Because many conditions share overlapping symptoms, the ranking can legitimately be close or ambiguous, which is exactly why a low-confidence warning appears when nothing stands out clearly. None of this replaces a real clinician: a healthcare provider can examine you, order tests, and ask the follow-up questions this tool simply can't.",
        "how_it_works_testing_heading": "How we tested it",
        "how_it_works_testing_text": "We built a small, hand-labeled set of {n} synthetic patient vignettes -- symptom combinations paired with the condition we'd expect the matcher to find -- and run them through the exact same scoring logic as the live app every time this page loads, so this number can't drift out of sync with reality. Right now it finds the single best match {top1}% of the time, and the right condition somewhere in its top three {top3}% of the time. A couple of the test cases are deliberately ambiguous -- two conditions that share almost the same symptom profile, with nothing in the input to tell them apart -- and are expected to miss on purpose, so this isn't a stacked deck of easy wins.",
        "how_it_works_bias_heading": "Where bias could creep in",
        "how_it_works_bias_text": "The symptom lists, condition write-ups, and source links behind this tool were written in English first and translated afterward by our own team -- not drawn from a broad or demographically representative dataset, and not reviewed by a certified medical translator. That means presentations more common in groups or age ranges we didn't specifically think of, or phrasing that doesn't map cleanly between English and Spanish, are more likely to be missed or to feel less natural. None of this has been audited for fairness across age, language, or background. We'd rather say that plainly than leave it implied.",
        "disclaimer_label": "Disclaimer:",
        "disclaimer_text": "This tool is for general informational purposes only. It uses a small, hand-curated set of common conditions (enriched with live, public data from the NIH) and is not a medical device, diagnosis, or substitute for professional care. Always consult a qualified healthcare provider about your symptoms.",
        "before_we_begin_heading": "Before we begin",
        "before_we_begin_subtitle": "Check anything below that applies to you right now. This helps us catch true emergencies before the regular questions.",
        "none_redflag": "None of the above -- continue to the regular questions",
        "about_you_heading": "About you (optional)",
        "about_you_subtitle": "This helps us tailor the guidance you get -- skip it if you'd rather not say.",
        "age_child": "This is for a child (under 12)",
        "age_adult": "Teen or adult (12-64)",
        "age_senior": "65 or older",
        "pregnant_label": "Currently pregnant",
        "continue_btn": "Continue",
        "back_link": "Back",
        "progress": "Question {step} of {total}",
        "progress_bar_label": "Progress through the symptom checker",
        "description_label": "Describe your symptoms in your own words (optional)",
        "description_placeholder": "e.g. I've had a pounding headache and I feel sick to my stomach since yesterday",
        "description_hint": "We'll pick out any symptoms we recognize and add them to your answers below -- feel free to also just use the checkboxes.",
        "none_symptom": "None of the above",
        "next_btn": "Next",
        "see_results_btn": "See possible conditions",
        "emergency_call": "Based on what you reported ({flags}), please call 911 or go to the nearest emergency room now.",
        "emergency_no_list": "This tool doesn't screen for serious emergencies beyond this point, so we're not showing a list of possible conditions here.",
        "mention_prefix": "Mention to the 911 operator or ER staff that",
        "mention_child_and_pregnant": "this is for a child and that you're currently pregnant.",
        "mention_child": "this is for a child.",
        "mention_pregnant": "you're currently pregnant.",
        "start_over_btn": "Start over",
        "edit_answers_btn": "Edit your answers",
        "possible_conditions_heading": "Possible conditions",
        "detected_note": "From your description, we also picked up on: {items}.",
        "low_confidence_note": "None of the matches below are a strong fit for what you selected — take the percentages as a rough starting point, not a confident answer. A healthcare provider can interpret overlapping or ambiguous symptoms far better than this tool can.",
        "no_selection": "You didn't select any symptoms, so no conditions could be matched.",
        "no_matches": "No matches found in this tool's condition list for the symptoms you selected. That doesn't mean nothing is wrong — please consult a healthcare provider.",
        "ranked_subtitle": "Based on the symptoms you selected, ranked by how closely they match:",
        "match_label": "% match",
        "top_match_label": "Top match",
        "more_details_label": "Evidence & sources",
        "comparison_heading": "Why these two look similar",
        "comparison_intro": "{a} and {b} scored closely ({score_a}% vs {score_b}%).",
        "comparison_shared_label": "Shared symptoms:",
        "comparison_only_label": "Only points toward {name}:",
        "high_urgency_badge": "Typically needs prompt care",
        "seek_care_label": "When to seek care:",
        "evidence_header": "Confirmed by Mayo Clinic & Johns Hopkins Medicine",
        "nih_term_label": "Official NIH term:",
        "icd10_label": "ICD-10:",
        "learn_more_label": "Learn more:",
        "mayo_name": "Mayo Clinic",
        "hopkins_name": "Johns Hopkins Medicine",
        "learn_more_trusted_heading": "Learn more from trusted sources",
        "learn_more_trusted_text": "For authoritative information, search your symptoms or the conditions above on:",
        "mayo_symptom_checker_link": "Mayo Clinic Symptom Checker",
        "hopkins_health_library_link": "Johns Hopkins Medicine Health Library",
        "print_btn": "Print / save as PDF",
        "conditions_heading": "All conditions in this tool",
        "conditions_subtitle": "This tool checks your symptoms against {n} common conditions, each sourced from Mayo Clinic and Johns Hopkins Medicine. Browse them here any time -- you don't need to run the symptom checker to look one up.",
        "start_checker_btn": "Start the symptom checker",
        "skip_to_content": "Skip to main content",
        "switch_to_english": "Switch to English",
        "switch_to_spanish": "Switch to Spanish",
        "theme_light_label": "Light",
        "theme_dark_label": "Dark",
        "switch_to_light_theme": "Switch to light theme",
        "switch_to_dark_theme": "Switch to dark theme",
        "error_404_heading": "Page not found",
        "error_404_text": "The page you're looking for doesn't exist. It may have been moved, or the link might be mistyped.",
        "error_500_heading": "Something went wrong",
        "error_500_text": "An unexpected error happened on our end. Nothing you did caused this -- please try again.",
        "go_home_btn": "Go to the start page",
        "intro_time_estimate": "Takes about 5-10 minutes to read through and try",
        "intro_problem_heading": "The problem",
        "intro_problem_text": "When you notice an uncomfortable or concerning symptom, it's often unclear whether it needs immediate care, a routine appointment, or just monitoring at home. Searching online can help, but it tends to dump long lists of possible conditions on you without clearly saying what to actually do next.",
        "intro_solution_heading": "How this tool helps",
        "intro_solution_text": "This tool asks a few simple questions about your symptoms, then explains several possible causes in plain language, flags warning signs that need prompt attention, and recommends a next step -- each one grounded in a specific Mayo Clinic or Johns Hopkins article, not a guess.",
        "intro_steps_heading": "What you'll walk through",
        "intro_step_1": "An emergency check for warning signs like chest pain or stroke symptoms",
        "intro_step_2": "A few quick symptom questions -- which ones you're asked adjusts based on your earlier answers",
        "intro_step_3": "A personalized result: possible explanations, an urgency recommendation, and a source citation for every match",
        "intro_example_btn": "See an example result",
        "intro_example_hint": "Runs the real tool on a realistic symptom set -- no clicking required",
        "intro_start_btn": "Start the real walkthrough",
        "intro_try_heading": "A few things worth trying",
        "intro_try_1": "On the first question page, check only “Pain or burning when urinating” and nothing else -- watch which later pages get skipped",
        "intro_try_2": "Switch to Spanish or try dark mode with the toggles in the top-right corner",
        "intro_try_3": "Check a warning sign like “Chest pain or pressure” to see the emergency path",
        "intro_try_4": "Browse every condition this tool knows, from the link in the footer",
    },
    "es": {
        "site_title": "Verificador de Síntomas",
        "tagline": "Orientación educativa sobre síntomas — no es un diagnóstico",
        "meta_description": "Consulta tus síntomas, obtén posibles explicaciones basadas en fuentes de Mayo Clinic y Johns Hopkins, y sabe cuándo buscar atención médica. Educativo, gratuito y sin necesidad de cuenta -- en inglés y español.",
        "emergency_banner": "Si esto es una emergencia médica, llama al 911 (o al número de emergencias de tu localidad) de inmediato.",
        "browse_conditions_link": "Ver todas las afecciones de esta herramienta",
        "how_it_works_link": "Cómo funciona realmente esta herramienta",
        "how_it_works_heading": "Cómo funciona realmente esta herramienta",
        "how_it_works_subtitle": "Una mirada en lenguaje sencillo a lo que ocurre realmente detrás de escena.",
        "how_it_works_not_ai_heading": "Esto no es IA como tal vez imaginas",
        "how_it_works_not_ai_text": "No hay ningún modelo de aprendizaje automático ni modelo de lenguaje generando estos resultados. Es un sistema basado en reglas: cuando seleccionas síntomas, la aplicación los compara con una tabla pequeña y seleccionada manualmente de conjuntos de síntomas para cada afección, y clasifica las afecciones según cuánto se superponen tus selecciones con la lista de síntomas conocidos de cada una. El cuadro de texto libre funciona de la misma manera por dentro: busca frases de síntomas conocidas en lo que escribiste; no \"entiende\" el lenguaje como lo haría un chatbot. La verificación de señales de alarma de emergencia es el mismo tipo de lista fija, no una decisión con criterio propio -- seleccionar uno de una lista conocida de síntomas graves siempre te lleva directo al mensaje de emergencia, cada vez, sin ambigüedad.",
        "how_it_works_limitations_heading": "Lo que esta herramienta no puede hacer",
        "how_it_works_limitations_text": "No puede examinarte, hacerte una pregunta de seguimiento abierta, ni ver nada más allá del conjunto fijo de casillas de síntomas de este sitio. Los porcentajes de coincidencia son simples puntuaciones de superposición de síntomas, no probabilidades médicas calibradas -- una coincidencia del 70% significa que el 70% de los síntomas enumerados para esa afección coincidieron con lo que elegiste, nada más. Como muchas afecciones comparten síntomas superpuestos, la clasificación puede ser legítimamente cercana o ambigua, por eso aparece una advertencia de baja confianza cuando nada se destaca con claridad. Nada de esto reemplaza a un profesional de la salud real: un proveedor de atención médica puede examinarte, pedir pruebas y hacer las preguntas de seguimiento que esta herramienta simplemente no puede hacer.",
        "how_it_works_testing_heading": "Cómo lo pusimos a prueba",
        "how_it_works_testing_text": "Creamos un conjunto pequeño y etiquetado a mano de {n} casos de pacientes sintéticos -- combinaciones de síntomas emparejadas con la afección que esperaríamos que el sistema encontrara -- y los pasamos por la misma lógica de puntuación que usa la aplicación en vivo cada vez que se carga esta página, para que este número nunca quede desactualizado. Ahora mismo acierta la mejor coincidencia el {top1}% de las veces, y la afección correcta aparece entre sus tres mejores opciones el {top3}% de las veces. Un par de los casos de prueba son deliberadamente ambiguos -- dos afecciones que comparten casi el mismo perfil de síntomas, sin nada en la entrada que permita distinguirlas -- y se espera que fallen a propósito, así que esto no es una selección de casos fáciles.",
        "how_it_works_bias_heading": "Dónde podría colarse un sesgo",
        "how_it_works_bias_text": "Las listas de síntomas, las descripciones de las afecciones y los enlaces de fuentes detrás de esta herramienta se escribieron primero en inglés y luego se tradujeron por nuestro propio equipo -- no provienen de un conjunto de datos amplio o demográficamente representativo, ni fueron revisados por un traductor médico certificado. Eso significa que las presentaciones más comunes en grupos o rangos de edad que no consideramos específicamente, o frases que no se traducen bien entre el inglés y el español, tienen más probabilidades de pasarse por alto o de sonar menos naturales. Nada de esto ha sido auditado en cuanto a equidad por edad, idioma u origen. Preferimos decirlo claramente antes que dejarlo implícito.",
        "disclaimer_label": "Aviso legal:",
        "disclaimer_text": "Esta herramienta tiene fines meramente informativos. Utiliza un conjunto pequeño y seleccionado manualmente de afecciones comunes (complementado con datos públicos en vivo de los NIH) y no es un dispositivo médico, un diagnóstico ni un sustituto de la atención profesional. Consulta siempre a un profesional de la salud calificado sobre tus síntomas.",
        "before_we_begin_heading": "Antes de comenzar",
        "before_we_begin_subtitle": "Marca lo que te esté pasando ahora mismo. Esto nos ayuda a detectar verdaderas emergencias antes de las preguntas habituales.",
        "none_redflag": "Nada de lo anterior -- continuar con las preguntas habituales",
        "about_you_heading": "Sobre ti (opcional)",
        "about_you_subtitle": "Esto nos ayuda a adaptar la orientación que recibes -- puedes omitirlo si prefieres no decirlo.",
        "age_child": "Esto es para un niño o niña (menor de 12 años)",
        "age_adult": "Adolescente o adulto (12-64 años)",
        "age_senior": "65 años o más",
        "pregnant_label": "Actualmente embarazada",
        "continue_btn": "Continuar",
        "back_link": "Atrás",
        "progress": "Pregunta {step} de {total}",
        "progress_bar_label": "Progreso en el verificador de síntomas",
        "description_label": "Describe tus síntomas con tus propias palabras (opcional)",
        "description_placeholder": "por ejemplo: Tengo un dolor de cabeza fuerte y me siento mal del estómago desde ayer",
        "description_hint": "Identificaremos los síntomas que reconozcamos y los añadiremos a tus respuestas de abajo -- también puedes usar solo las casillas.",
        "none_symptom": "Nada de lo anterior",
        "next_btn": "Siguiente",
        "see_results_btn": "Ver posibles afecciones",
        "emergency_call": "Según lo que indicaste ({flags}), llama al 911 o acude a la sala de emergencias más cercana ahora mismo.",
        "emergency_no_list": "Esta herramienta no evalúa emergencias graves más allá de este punto, por lo que no mostramos una lista de posibles afecciones aquí.",
        "mention_prefix": "Menciónale al operador del 911 o al personal de emergencias que",
        "mention_child_and_pregnant": "esto es para un niño o niña y que estás actualmente embarazada.",
        "mention_child": "esto es para un niño o niña.",
        "mention_pregnant": "estás actualmente embarazada.",
        "start_over_btn": "Comenzar de nuevo",
        "edit_answers_btn": "Editar tus respuestas",
        "possible_conditions_heading": "Posibles afecciones",
        "detected_note": "A partir de tu descripción, también detectamos: {items}.",
        "low_confidence_note": "Ninguna de las coincidencias de abajo encaja fuertemente con lo que seleccionaste — toma los porcentajes como un punto de partida aproximado, no como una respuesta segura. Un profesional de la salud puede interpretar síntomas superpuestos o ambiguos mucho mejor que esta herramienta.",
        "no_selection": "No seleccionaste ningún síntoma, así que no se pudo encontrar ninguna coincidencia.",
        "no_matches": "No se encontraron coincidencias en la lista de afecciones de esta herramienta para los síntomas que seleccionaste. Eso no significa que no pase nada — consulta a un profesional de la salud.",
        "ranked_subtitle": "Según los síntomas que seleccionaste, ordenados de mayor a menor coincidencia:",
        "match_label": "% de coincidencia",
        "top_match_label": "Mejor coincidencia",
        "more_details_label": "Evidencia y fuentes",
        "comparison_heading": "Por qué estas dos se parecen",
        "comparison_intro": "{a} y {b} obtuvieron puntuaciones cercanas ({score_a}% frente a {score_b}%).",
        "comparison_shared_label": "Síntomas en común:",
        "comparison_only_label": "Solo apunta hacia {name}:",
        "high_urgency_badge": "Suele requerir atención médica pronta",
        "seek_care_label": "Cuándo buscar atención médica:",
        "evidence_header": "Confirmado por Mayo Clinic y Johns Hopkins Medicine",
        "nih_term_label": "Término oficial del NIH:",
        "icd10_label": "CIE-10:",
        "learn_more_label": "Más información:",
        "mayo_name": "Mayo Clinic",
        "hopkins_name": "Johns Hopkins Medicine",
        "learn_more_trusted_heading": "Más información de fuentes confiables",
        "learn_more_trusted_text": "Para obtener información confiable, busca tus síntomas o las afecciones anteriores en:",
        "mayo_symptom_checker_link": "Verificador de síntomas de Mayo Clinic",
        "hopkins_health_library_link": "Biblioteca de salud de Johns Hopkins Medicine",
        "print_btn": "Imprimir / guardar como PDF",
        "conditions_heading": "Todas las afecciones de esta herramienta",
        "conditions_subtitle": "Esta herramienta compara tus síntomas con {n} afecciones comunes, cada una basada en Mayo Clinic y Johns Hopkins Medicine. Puédes explorarlas aquí en cualquier momento -- no necesitas usar el verificador de síntomas para consultarlas.",
        "start_checker_btn": "Iniciar el verificador de síntomas",
        "skip_to_content": "Saltar al contenido principal",
        "switch_to_english": "Cambiar a inglés",
        "switch_to_spanish": "Cambiar a español",
        "theme_light_label": "Claro",
        "theme_dark_label": "Oscuro",
        "switch_to_light_theme": "Cambiar a tema claro",
        "switch_to_dark_theme": "Cambiar a tema oscuro",
        "error_404_heading": "Página no encontrada",
        "error_404_text": "La página que buscas no existe. Puede que se haya movido, o que el enlace esté mal escrito.",
        "error_500_heading": "Algo salió mal",
        "error_500_text": "Ocurrió un error inesperado de nuestro lado. Nada de lo que hiciste causó esto -- intenta de nuevo.",
        "go_home_btn": "Ir a la página de inicio",
        "intro_time_estimate": "Toma entre 5 y 10 minutos leerlo y probarlo",
        "intro_problem_heading": "El problema",
        "intro_problem_text": "Cuando notas un síntoma incómodo o preocupante, a menudo no está claro si necesita atención inmediata, una cita de rutina, o solo observación en casa. Buscar en internet puede ayudar, pero suele mostrarte largas listas de posibles afecciones sin decirte claramente qué hacer a continuación.",
        "intro_solution_heading": "Cómo ayuda esta herramienta",
        "intro_solution_text": "Esta herramienta te hace unas preguntas sencillas sobre tus síntomas, luego explica varias posibles causas en lenguaje claro, señala signos de alarma que necesitan atención pronta, y recomienda un siguiente paso -- cada uno basado en un artículo específico de Mayo Clinic o Johns Hopkins, no en una suposición.",
        "intro_steps_heading": "Lo que vas a recorrer",
        "intro_step_1": "Una revisión de señales de alarma, como dolor en el pecho o signos de accidente cerebrovascular",
        "intro_step_2": "Unas preguntas rápidas sobre tus síntomas -- cuáles se te preguntan se ajusta según tus respuestas anteriores",
        "intro_step_3": "Un resultado personalizado: posibles explicaciones, una recomendación de urgencia, y una fuente citada para cada coincidencia",
        "intro_example_btn": "Ver un resultado de ejemplo",
        "intro_example_hint": "Ejecuta la herramienta real con un conjunto realista de síntomas -- no necesitas hacer clic en nada más",
        "intro_start_btn": "Comenzar el recorrido real",
        "intro_try_heading": "Algunas cosas que vale la pena probar",
        "intro_try_1": "En la primera página de preguntas, marca solo “Dolor o ardor al orinar” y nada más -- observa qué páginas posteriores se omiten",
        "intro_try_2": "Cambia a español o prueba el modo oscuro con los interruptores en la esquina superior derecha",
        "intro_try_3": "Marca una señal de alarma como “Dolor o presión en el pecho” para ver el camino de emergencia",
        "intro_try_4": "Explora todas las afecciones que conoce esta herramienta, desde el enlace en el pie de página",
    },
}


def t(key, lang):
    """Look up a UI string for `lang`, falling back to English (and then
    to the key itself) if missing."""
    return UI.get(lang, UI["en"]).get(key, UI["en"].get(key, key))


# ----------------------------------------------------------------------
# Dynamic, app.py-assembled sentences (build_intro / assess_urgency)
# ----------------------------------------------------------------------
MESSAGES = {
    "en": {
        "intro_with_symptoms": "Based on the symptoms you reported ({symptoms})",
        "intro_without_symptoms": "Based on what you reported",
        "intro_suffix": ", {condition} is one of your closest matches.",
        "urgency_severe": "Your symptoms sound severe or getting worse — consider seeing a doctor within 24 hours.",
        "urgency_high_condition": "What you reported overlaps with a condition that often needs prompt treatment — consider seeing a doctor within 24 hours.",
        "urgency_strong_match": "Your symptoms closely match a specific condition — consider seeing a doctor within 24 hours to confirm and start treatment.",
        "urgency_self_care": "Self-care and monitoring at home is often appropriate for what you reported — but contact a doctor if symptoms worsen or don't improve.",
        "note_child": "You indicated this is for a child. Some guidance differs for children -- trust clinical judgment over this tool, and seek care sooner than suggested here if you're ever unsure, especially for a fever in an infant under 3 months or any trouble breathing.",
        "urgency_child_bump": "Because this is for a child, we're suggesting a doctor visit within 24 hours even though the symptoms otherwise sound mild — children's conditions can change quickly.",
        "note_pregnant": "You indicated you're currently pregnant. Some conditions and medications are evaluated differently during pregnancy, so please mention this when you contact a healthcare provider.",
        "note_pregnant_uti": "UTIs during pregnancy are usually treated promptly even when mild, since they're more likely to involve the kidneys or lead to complications if untreated — consider contacting a provider soon rather than waiting.",
    },
    "es": {
        "intro_with_symptoms": "Según los síntomas que indicaste ({symptoms})",
        "intro_without_symptoms": "Según lo que indicaste",
        "intro_suffix": ", {condition} es una de las coincidencias más cercanas.",
        "urgency_severe": "Tus síntomas suenan intensos o están empeorando — considera ver a un médico dentro de las próximas 24 horas.",
        "urgency_high_condition": "Lo que indicaste coincide con una afección que suele necesitar tratamiento pronto — considera ver a un médico dentro de las próximas 24 horas.",
        "urgency_strong_match": "Tus síntomas coinciden de cerca con una afección específica — considera ver a un médico dentro de las próximas 24 horas para confirmar y comenzar el tratamiento.",
        "urgency_self_care": "El autocuidado y la observación en casa suele ser apropiado para lo que indicaste — pero contacta a un médico si los síntomas empeoran o no mejoran.",
        "note_child": "Indicaste que esto es para un niño o niña. Algunas recomendaciones son diferentes para niños -- confía en el criterio clínico por encima de esta herramienta, y busca atención antes de lo sugerido aquí si tienes dudas, especialmente ante fiebre en un bebé menor de 3 meses o cualquier dificultad para respirar.",
        "urgency_child_bump": "Como esto es para un niño o niña, sugerimos una visita al médico dentro de las próximas 24 horas aunque los síntomas parezcan leves — el estado de los niños puede cambiar rápidamente.",
        "note_pregnant": "Indicaste que estás actualmente embarazada. Algunas afecciones y medicamentos se evalúan de manera diferente durante el embarazo, así que menciónalo cuando contactes a un profesional de la salud.",
        "note_pregnant_uti": "Las infecciones urinarias durante el embarazo suelen tratarse de inmediato incluso cuando son leves, ya que es más probable que afecten los riñones o generen complicaciones si no se tratan — considera contactar a un profesional pronto en lugar de esperar.",
    },
}


def m(key, lang, **kwargs):
    """Look up a MESSAGES template for `lang` and format it, falling back
    to English if missing."""
    template = MESSAGES.get(lang, MESSAGES["en"]).get(key, MESSAGES["en"][key])
    return template.format(**kwargs) if kwargs else template


# Display text only for the duration/severity qualifier phrases used in
# build_intro -- the ids themselves (used for matching logic in app.py)
# stay the English ones defined there.
DURATION_PHRASE_TEXT = {
    "en": {
        "under_3_days": "that started in the last few days",
        "3_to_7_days": "that have lasted 3 to 7 days",
        "over_a_week": "that have lasted more than a week",
        "severe_symptoms": "that feel severe or are getting worse",
        "recurring": "that keep coming back",
    },
    "es": {
        "under_3_days": "que comenzaron en los últimos días",
        "3_to_7_days": "que han durado de 3 a 7 días",
        "over_a_week": "que han durado más de una semana",
        "severe_symptoms": "que se sienten intensos o están empeorando",
        "recurring": "que siguen reapareciendo",
    },
}


# ----------------------------------------------------------------------
# Questions (titles, subtitles, option labels) and red flags
# ----------------------------------------------------------------------
QUESTIONS_ES = {
    "general": {
        "title": "Síntomas generales",
        "subtitle": "Selecciona los que correspondan",
        "options": {
            "fever": "Fiebre",
            "chills": "Escalofríos",
            "fatigue": "Fatiga / poca energía",
            "night_sweats": "Sudores nocturnos",
            "weight_loss": "Pérdida de peso inexplicable",
            "painful_urination": "Dolor o ardor al orinar",
        },
    },
    "respiratory": {
        "title": "Síntomas respiratorios y de garganta",
        "subtitle": "Selecciona los que correspondan",
        "options": {
            "cough": "Tos",
            "sore_throat": "Dolor de garganta",
            "shortness_of_breath": "Falta de aire",
            "runny_nose": "Nariz que moquea o congestionada",
            "loss_of_taste_smell": "Pérdida del gusto o del olfato",
        },
    },
    "digestive": {
        "title": "Síntomas digestivos",
        "subtitle": "Selecciona los que correspondan",
        "options": {
            "nausea": "Náuseas",
            "vomiting": "Vómitos",
            "diarrhea": "Diarrea",
            "abdominal_pain": "Dolor abdominal",
            "loss_of_appetite": "Pérdida del apetito",
        },
    },
    "pain_neuro": {
        "title": "Dolor y síntomas neurológicos",
        "subtitle": "Selecciona los que correspondan",
        "options": {
            "headache": "Dolor de cabeza",
            "muscle_aches": "Dolores musculares",
            "joint_pain": "Dolor articular",
            "dizziness": "Mareos",
            "sensitivity_to_light": "Sensibilidad a la luz",
        },
    },
    "duration_severity": {
        "title": "Duración y gravedad",
        "subtitle": "Selecciona los que correspondan",
        "options": {
            "under_3_days": "Los síntomas comenzaron hace menos de 3 días",
            "3_to_7_days": "Los síntomas han durado de 3 a 7 días",
            "over_a_week": "Los síntomas han durado más de una semana",
            "severe_symptoms": "Los síntomas se sienten intensos o están empeorando",
            "recurring": "Los síntomas siguen reapareciendo",
        },
    },
}

# id -> Spanish label, flattened from QUESTIONS_ES the same way
# knowledge_base.SYMPTOM_LABELS is built from QUESTIONS.
SYMPTOM_LABELS_ES = {
    key: label for q in QUESTIONS_ES.values() for key, label in q["options"].items()
}

RED_FLAGS_ES = {
    "chest_pain": "Dolor o presión en el pecho",
    "trouble_breathing": "Dificultad grave para respirar, o falta de aire en reposo",
    "stroke_signs": "Caída repentina de un lado de la cara, debilidad en un brazo, o dificultad para hablar",
    "severe_bleeding": "Sangrado abundante que no se detiene",
    "coughing_blood": "Toser o vomitar sangre",
    "allergic_reaction": "Hinchazón de la garganta o una reacción alérgica grave",
    "severe_abdominal_pain": "Dolor abdominal súbito e intenso",
    "confusion_fainting": "Confusión repentina, desmayo, o falta de respuesta",
    "self_harm": "Pensamientos de hacerte daño a ti mismo o a otra persona",
}


def translated_question(q, lang):
    """Returns a dict shaped like a QUESTIONS entry (id/title/subtitle/
    options) in `lang`, falling back to the English original `q` for
    anything not translated."""
    if lang == "en":
        return q
    tr = QUESTIONS_ES.get(q["id"], {})
    tr_options = tr.get("options", {})
    return {
        "id": q["id"],
        "title": tr.get("title", q["title"]),
        "subtitle": tr.get("subtitle", q["subtitle"]),
        "options": [(key, tr_options.get(key, label)) for key, label in q["options"]],
    }


def translated_red_flags(lang):
    if lang == "en":
        return RED_FLAGS
    return [(key, RED_FLAGS_ES.get(key, label)) for key, label in RED_FLAGS]


def translated_symptom_label(symptom_id, fallback_label, lang):
    if lang == "en":
        return fallback_label
    return SYMPTOM_LABELS_ES.get(symptom_id, fallback_label)


def translated_duration_phrase(symptom_id, fallback_text, lang):
    if lang == "en":
        return fallback_text
    return DURATION_PHRASE_TEXT.get(lang, {}).get(symptom_id, fallback_text)


# ----------------------------------------------------------------------
# Conditions (display name, description, seek_care)
# ----------------------------------------------------------------------
CONDITIONS_ES = {
    "Common Cold": {
        "name": "Resfriado común",
        "description": "Una infección viral leve de la nariz y la garganta que generalmente se resuelve por sí sola en 7 a 10 días.",
        "seek_care": "Consulta a un médico si los síntomas duran más de 10 días o empeoran significativamente.",
    },
    "Influenza": {
        "name": "Influenza (gripe)",
        "description": "Una enfermedad respiratoria contagiosa causada por los virus de la influenza, que suele comenzar de repente y ser más intensa que un resfriado.",
        "seek_care": "Busca atención médica si tienes dificultad para respirar, dolor de pecho persistente, o si los síntomas mejoran y luego regresan más intensos.",
    },
    "COVID-19": {
        "name": "COVID-19",
        "description": "Una infección causada por el virus SARS-CoV-2, que puede variar de una enfermedad respiratoria leve a grave.",
        "seek_care": "Busca atención médica de inmediato si tienes dificultad para respirar, dolor de pecho persistente, confusión, o labios o rostro de color azulado.",
    },
    "Migraine": {
        "name": "Migraña",
        "description": "Una afección neurológica que causa dolores de cabeza intensos, a menudo de un solo lado, a veces con náuseas y sensibilidad a la luz.",
        "seek_care": "Consulta a un médico si este es 'el peor dolor de cabeza de tu vida' o si viene acompañado de confusión, pérdida de visión o debilidad.",
    },
    "Tension Headache": {
        "name": "Cefalea tensional",
        "description": "El tipo de dolor de cabeza más común: dolor sordo de leve a moderado, a menudo descrito como una banda apretada alrededor de la cabeza, generalmente relacionado con el estrés o la tensión muscular -- a diferencia de la migraña, normalmente no viene con náuseas ni sensibilidad a la luz.",
        "seek_care": "Consulta a un médico si los dolores de cabeza se vuelven frecuentes, intensos, o vienen con cambios en la visión, confusión o debilidad.",
    },
    "Gastroenteritis": {
        "name": "Gastroenteritis",
        "description": "Inflamación del estómago y los intestinos, generalmente viral, que causa malestar digestivo.",
        "seek_care": "Busca atención médica si hay señales de deshidratación, sangre en las heces o el vómito, o si los síntomas duran más de unos pocos días.",
    },
    "Strep Throat": {
        "name": "Faringitis estreptocócica",
        "description": "Una infección bacteriana de la garganta y las amígdalas que normalmente requiere tratamiento con antibióticos.",
        "seek_care": "Consulta a un médico para pruebas y posibles antibióticos, especialmente si hay fiebre y dolor de garganta intenso.",
    },
    "Seasonal Allergies": {
        "name": "Alergias estacionales",
        "description": "Una reacción inmunitaria a alérgenos ambientales como el polen, que causa síntomas nasales y oculares.",
        "seek_care": "Consulta a un médico si los antihistamínicos de venta libre no ayudan o si los síntomas interfieren con tu vida diaria.",
    },
    "Sinusitis": {
        "name": "Sinusitis",
        "description": "Inflamación o infección de los senos paranasales, a menudo después de un resfriado, que causa presión facial y congestión.",
        "seek_care": "Consulta a un médico si los síntomas duran más de 10 días o tienes dolor facial intenso y fiebre.",
    },
    "Bronchitis": {
        "name": "Bronquitis",
        "description": "Inflamación de las vías respiratorias que llevan a los pulmones, generalmente después de un resfriado o gripe, que causa una tos que puede persistir semanas después de que los demás síntomas desaparezcan.",
        "seek_care": "Consulta a un médico si tu tos dura más de 3 semanas, toses sangre, o tienes fiebre alta o dificultad para respirar.",
    },
    "Pneumonia": {
        "name": "Neumonía",
        "description": "Una infección pulmonar que puede variar de leve a grave, que causa tos, fiebre, escalofríos y dificultad para respirar -- generalmente más intensa que un resfriado o gripe típicos.",
        "seek_care": "Busca atención médica pronta si tienes dolor de pecho al respirar, respiración rápida o difícil, confusión, o fiebre que no mejora -- esto puede volverse grave rápidamente, especialmente en personas mayores.",
    },
    "Urinary Tract Infection": {
        "name": "Infección urinaria",
        "description": "Una infección bacteriana en cualquier parte del sistema urinario, que comúnmente causa dolor y síntomas urinarios.",
        "seek_care": "Consulta a un médico pronto, especialmente si hay fiebre o dolor de espalda, ya que las infecciones urinarias no tratadas pueden extenderse a los riñones.",
    },
    "Kidney Infection": {
        "name": "Infección renal",
        "description": "Una infección urinaria que se ha extendido a uno o ambos riñones, que a menudo causa fiebre, escalofríos, náuseas y dolor de espalda o costado además de síntomas urinarios.",
        "seek_care": "Busca atención médica pronta si tienes fiebre, escalofríos, vómitos persistentes, o dolor de espalda o costado -- las infecciones renales generalmente necesitan antibióticos y pueden volverse graves si no se tratan.",
    },
    "Mononucleosis": {
        "name": "Mononucleosis",
        "description": "Una infección viral (a menudo el virus de Epstein-Barr) que causa fatiga prolongada, fiebre y ganglios linfáticos inflamados.",
        "seek_care": "Consulta a un médico si la fatiga es intensa o persiste por semanas, o si tienes dolor abdominal en la parte superior izquierda (posible afectación del bazo).",
    },
}


def translated_condition(name, info, lang):
    """Returns (display_name, description, seek_care) for a condition in
    `lang`, falling back to the English originals in `info` when no
    translation exists."""
    if lang == "en":
        return name, info["description"], info["seek_care"]
    tr = CONDITIONS_ES.get(name, {})
    return (
        tr.get("name", name),
        tr.get("description", info["description"]),
        tr.get("seek_care", info["seek_care"]),
    )
