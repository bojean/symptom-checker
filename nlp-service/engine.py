"""
Diagnostic engine: symptom terms → SNOMED disorders via keyword mapping.
Integrates NegEx (negation), intensity qualifiers, and natural language output.
"""

from snomed import search_concepts, get_disorders_by_ids, search_text_directly
from negex import find_negated_spans, extract_terms_with_positions, is_in_negated_span
from intensity import get_intensity
from descriptions import get_disorder_text, build_summary, build_disorder_description

# ── Symptom keyword → list of likely disorder concept_ids ─────────────────
SYMPTOM_MAP: dict[str, list[int]] = {
    # Respiratory symptoms
    "fever":             [6142004, 840544004, 233604007, 57653000, 10509002],
    "fièvre":            [6142004, 840544004, 233604007, 57653000, 10509002],
    "cough":             [6142004, 840544004, 195724001, 233604007, 195967001],
    "toux":              [6142004, 840544004, 195724001, 233604007, 195967001],
    "toux sèche":        [840544004, 6142004, 195967001],
    "dry cough":         [840544004, 6142004, 195967001],
    "shortness of breath": [233604007, 195967001, 70995007, 84114007, 13645005],
    "shortness":         [233604007, 195967001, 70995007, 84114007, 13645005],
    "breath":            [233604007, 195967001, 70995007, 84114007, 13645005],
    "essoufflement":     [233604007, 195967001, 70995007, 84114007],
    "dyspnée":           [233604007, 195967001, 70995007, 84114007],
    "breathing":         [233604007, 195967001, 70995007, 84114007],
    "sore throat":       [62480006, 3116009, 6142004, 50417007],
    "gorge":             [62480006, 3116009, 50417007],
    "rhinorrhée":        [50417007, 363746003, 10509002],
    "nasal":             [50417007, 363746003, 10509002],
    "sinusite":          [10509002],
    "congestion":        [50417007, 363746003, 10509002],
    "hoarseness":        [40055000, 3116009],
    "enrouement":        [40055000, 3116009],
    # Musculoskeletal
    "muscle pain":       [6142004, 840544004, 203082005, 69896004],
    "myalgia":           [6142004, 840544004, 203082005],
    "douleur musculaire":[6142004, 840544004, 203082005],
    "musculaire":        [6142004, 840544004, 203082005],
    "joint pain":        [69896004, 396275006, 3723001],
    "arthralgie":        [69896004, 396275006],
    "arthrite":          [69896004, 3723001],
    "lombalgie":         [279039007, 203082005],
    "back pain":         [279039007, 203082005],
    "fibromyalgie":      [203082005],
    # Cardiovascular
    "chest pain":        [22298006, 53741008, 70995007, 233604007],
    "douleur thoracique":[22298006, 53741008, 70995007],
    "chest":             [22298006, 53741008, 70995007, 233604007],
    "thoracique":        [22298006, 53741008, 70995007],
    "palpitations":      [49436004, 84114007],
    "palpitation":       [49436004, 84114007],
    "hypertension":      [38341003],
    "tachycardie":       [49436004, 22298006],
    # Neurological
    "headache":          [37796009, 57653000, 25064002, 10509002],
    "céphalée":          [37796009, 57653000, 10509002],
    "migraine":          [37796009],
    "vertigo":           [404640003],
    "vertige":           [404640003],
    "dizziness":         [271594007, 37796009],
    "étourdissement":    [271594007],
    "numbness":          [47447008],
    "engourdissement":   [47447008],
    # Gastrointestinal
    "nausea":            [44186003, 235595009, 66987003, 25374005],
    "nausée":            [44186003, 235595009, 66987003, 25374005],
    "vomiting":          [44186003, 235595009, 66987003],
    "vomissement":       [44186003, 235595009, 66987003],
    "diarrhea":          [44186003, 36785005, 34000006],
    "diarrhée":          [44186003, 36785005, 34000006],
    "abdominal pain":    [40639003, 66987003, 235595009, 44186003, 36785005],
    "douleur abdominale":[40639003, 66987003, 235595009, 44186003],
    "abdominal":         [40639003, 66987003, 235595009, 44186003],
    "ventre":            [40639003, 66987003, 44186003],
    "appendicite":       [40639003],
    "gastrite":          [25374005, 47693006],
    "reflux":            [47693006],
    "constipation":      [14760008, 36785005],
    # Urinary
    "dysuria":           [40275004, 75365009],
    "dysurie":           [40275004, 75365009],
    "urinary":           [40275004, 75365009, 53335003],
    "urinaire":          [40275004, 75365009],
    "cystite":           [40275004],
    "pollakiurie":       [40275004, 75365009],
    # Dermatological
    "rash":              [271807003, 414029004, 238717005],
    "éruption":          [271807003, 414029004, 238717005],
    "eczema":            [402234004],
    "eczéma":            [402234004],
    "urticaire":         [238717005],
    "psoriasis":         [9014002],
    "zona":              [27325007],
    # Mental health
    "anxiety":           [197480006, 309475007],
    "anxiété":           [197480006, 309475007],
    "depression":        [35489007],
    "dépression":        [35489007],
    "insomnie":          [56717001],
    "insomnia":          [56717001],
    # Metabolic
    "diabetes":          [73211009, 44054006],
    "diabète":           [73211009, 44054006],
    "obesity":           [238131007],
    "obésité":           [238131007],
    "cholesterol":       [302870006],
    "cholestérol":       [302870006],
    # Plural / variant forms (French inflection)
    "nausées":           [44186003, 235595009, 66987003, 25374005],
    "vomissements":      [44186003, 235595009, 66987003],
    "diarrhées":         [44186003, 36785005, 34000006],
    "céphalées":         [37796009, 57653000, 10509002],
    "vertiges":          [404640003],
    "douleurs":          [22298006, 203082005, 279039007],
    "palpitations":      [49436004, 84114007],
    "sueurs nocturnes":  [6142004, 307649006, 363346000],
    "night sweats":      [6142004, 307649006, 363346000],
    # General
    "fatigue":           [6142004, 840544004, 84229001, 35489007, 271737000],
    "asthenie":          [6142004, 840544004, 35489007],
    "asthénie":          [6142004, 840544004, 35489007],
    "weight loss":       [73211009, 363346000, 307649006],
    "perte de poids":    [73211009, 363346000],
    "sweats":            [6142004, 840544004, 307649006],
    "sueurs":            [6142004, 840544004, 307649006],
    "swollen":           [182888003, 6142004, 69896004],
    "ganglion":          [182888003, 363346000, 188340000],
}

_HIGH_SEVERITY = {
    22298006, 70995007, 77506005, 230690007, 432504007,
    57653000, 40639003, 266257000, 41339005, 28055006,
}
_MEDIUM_SEVERITY = {
    233604007, 373945007, 840544004, 6142004,
    75365009, 302835009, 66987003, 235595009,
    84114007, 49436004, 34000006, 64766004,
    90688005, 38341003, 44054006, 73211009,
}


def _severity(concept_id: int) -> str:
    if concept_id in _HIGH_SEVERITY:
        return "high"
    if concept_id in _MEDIUM_SEVERITY:
        return "medium"
    return "low"


def _confidence(votes: float, total_terms: int) -> int:
    if total_terms == 0:
        return 10
    ratio = votes / total_terms
    return max(15, min(85, int(ratio * 70 + 15)))


def _undetermined(lang: str) -> dict:
    if lang == "fr":
        return {
            "name": "Indéterminé",
            "name_fr": "Indéterminé",
            "description": "Aucun trouble identifié avec les symptômes fournis. Consultez un médecin.",
            "confidence": 10,
            "severity": "low",
            "snomed_concepts": [],
        }
    return {
        "name": "Undetermined",
        "description": "No specific disorder identified from the symptoms provided. Please consult a doctor.",
        "confidence": 10,
        "severity": "low",
        "snomed_concepts": [],
    }


def analyze(entities: list[dict], lang: str, raw_text: str = "",
            llm_hints: dict | None = None) -> dict:
    """Convert NER entities + raw text into structured diagnostics using SNOMED."""

    # ── Step 1: negation detection ────────────────────────────────────────────
    negated_spans = find_negated_spans(raw_text, lang=lang) if raw_text else []

    # ── Step 2: extract all candidate terms with character positions ──────────
    positional_terms = extract_terms_with_positions(raw_text) if raw_text else []

    ner_positional: list[tuple[str, int, int]] = []
    if entities and raw_text:
        text_lower = raw_text.lower()
        for e in entities:
            word = e["word"].lower()
            idx = text_lower.find(word)
            if idx != -1:
                ner_positional.append((word, idx, idx + len(word)))

    all_positional = ner_positional + positional_terms

    # ── LLM hint: inject extracted terms (only if they match SYMPTOM_MAP) ────
    llm_negated_terms: set[str] = set()
    if llm_hints:
        for term in llm_hints.get("absent", []):
            t = term.lower()
            if t in SYMPTOM_MAP:          # only trust medically recognised terms
                llm_negated_terms.add(t)
        for term in llm_hints.get("present", []):
            t = term.lower()
            if t in SYMPTOM_MAP:
                all_positional.append((t, 0, len(t)))

    # ── Step 3: vote for disorders (skip negated, weight by intensity) ────────
    disorder_votes: dict[int, float] = {}
    matched_terms: list[str] = []
    negated_terms: list[str] = []
    intensity_notes: list[tuple[str, str, str]] = []  # (term, label_fr, label_en)

    seen: set[str] = set()
    for term, start, end in all_positional:
        if term not in SYMPTOM_MAP or term in seen:
            continue
        seen.add(term)

        if is_in_negated_span(start, negated_spans) or term in llm_negated_terms:
            if term not in negated_terms:
                negated_terms.append(term)
            continue

        weight, label_fr, label_en = get_intensity(term, start, raw_text)
        if weight != 1.0:
            intensity_notes.append((term, label_fr, label_en))

        matched_terms.append(term)
        for did in SYMPTOM_MAP[term]:
            disorder_votes[did] = disorder_votes.get(did, 0.0) + weight

    # ── Fallback: SNOMED trigram search when no map matches ───────────────────
    if not disorder_votes and raw_text:
        direct = search_text_directly(raw_text, lang=lang)
        disorders_direct = [c for c in direct if c["semantic_tag"] == "disorder"]
        findings_direct  = [c for c in direct if c["semantic_tag"] == "finding"]

        diagnostics = []
        for d in disorders_direct[:4]:
            cid = d["concept_id"]
            conf = max(10, min(70, int(float(d["sim"]) * 70)))
            name_fr, paragraph_fr = get_disorder_text(cid, "fr")
            name_en, paragraph_en = get_disorder_text(cid, "en")
            label = d["label_fr"] if lang == "fr" else d["label_en"]
            description = paragraph_fr if lang == "fr" else paragraph_en
            sc = [{"id": str(cid), "label": label}]
            sc += [
                {"id": str(c["concept_id"]), "label": c["label_fr"] if lang == "fr" else c["label_en"]}
                for c in findings_direct[:2]
            ]
            diagnostics.append({
                "name": d["label_en"],
                "name_fr": name_fr,
                "description": description,
                "confidence": conf,
                "severity": _severity(cid),
                "snomed_concepts": sc[:3],
            })
        if not diagnostics:
            diagnostics = [_undetermined(lang)]

        summary = build_summary([], negated_terms, intensity_notes, diagnostics, lang)
        return {
            "summary": summary,
            "diagnostics": diagnostics,
            "_negated": negated_terms,
            "_matched_terms": [],
            "_intensity_notes": intensity_notes,
        }

    # ── Step 4: rank disorder candidates ─────────────────────────────────────
    ranked_ids = sorted(disorder_votes, key=lambda k: disorder_votes[k], reverse=True)[:6]
    disorder_rows = get_disorders_by_ids(ranked_ids)

    row_map = {r["concept_id"]: r for r in disorder_rows}
    ranked_rows = [row_map[did] for did in ranked_ids if did in row_map]

    # ── Step 5: attach SNOMED finding concepts ────────────────────────────────
    finding_concepts: list[dict] = []
    for term in matched_terms[:3]:
        hits = search_concepts(term, lang=lang, limit=1)
        for h in hits:
            if h["semantic_tag"] == "finding":
                finding_concepts.append(h)
                break

    # ── Step 6: build output diagnostics ─────────────────────────────────────
    diagnostics = []
    n_terms = max(len(matched_terms), 1)
    for row in ranked_rows[:4]:
        cid = row["concept_id"]
        votes = disorder_votes.get(cid, 1.0)
        conf = _confidence(votes, n_terms)
        name_fr, paragraph_fr = get_disorder_text(cid, "fr")
        name_en, paragraph_en = get_disorder_text(cid, "en")
        label = row["label_fr"] if lang == "fr" else row["label_en"]
        description = paragraph_fr if lang == "fr" else paragraph_en
        sc = [{"id": str(cid), "label": label}]
        sc += [
            {"id": str(c["concept_id"]), "label": c["label_fr"] if lang == "fr" else c["label_en"]}
            for c in finding_concepts if c["concept_id"] != cid
        ]
        diagnostics.append({
            "name": row["label_en"],
            "name_fr": name_fr,
            "description": description,
            "confidence": conf,
            "severity": _severity(cid),
            "snomed_concepts": sc[:3],
        })

    if not diagnostics:
        diagnostics = [_undetermined(lang)]

    # Prefer longer compound phrases; suppress single-word tokens already covered by a compound
    multi_word = {t for t in matched_terms if " " in t}
    covered_words: set[str] = set()
    for mw in multi_word:
        covered_words.update(mw.split())
    display_terms = [
        t for t in matched_terms
        if len(t) > 2 and (" " in t or t not in covered_words)
    ][:5]
    summary = build_summary(display_terms, negated_terms, intensity_notes, diagnostics, lang)

    return {
        "summary": summary,
        "diagnostics": diagnostics,
        "_negated": negated_terms,
        "_matched_terms": display_terms,
        "_intensity_notes": intensity_notes,
    }
