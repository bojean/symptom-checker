"""
Bilingual medical NER module.

French:  CamemBERT (Jean-Baptiste/camembert-ner) as NER head
         DrBERT    (Dr-BERT/DrBERT-7GB) for medical embedding validation
English: d4data/biomedical-ner-all
"""

import torch
from transformers import pipeline, AutoTokenizer, AutoModel
from langdetect import detect, LangDetectException

# ---------------------------------------------------------------------------
# Model registry — populated by load_models() at startup
# ---------------------------------------------------------------------------
_ner: dict = {}
_embedder: dict = {}


def load_models() -> None:
    print("Loading CamemBERT NER (French)…")
    _ner["fr"] = pipeline(
        "ner",
        model="Jean-Baptiste/camembert-ner",
        aggregation_strategy="simple",
        device=-1,  # CPU
    )

    print("Loading Biomedical NER (English)…")
    _ner["en"] = pipeline(
        "ner",
        model="d4data/biomedical-ner-all",
        aggregation_strategy="simple",
        device=-1,
    )

    # DrBERT-7GB has a tokenizer incompatibility with transformers >=5.x
    # and causes download hangs. Disabled until a compatible release is available.
    print("DrBERT skipped (tokenizer incompatibility with transformers 5.x).")

    print("All NER models ready.")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _detect_lang(text: str) -> str:
    try:
        return detect(text)
    except LangDetectException:
        return "fr"


def _embed(terms: list[str]) -> torch.Tensor:
    """Mean-pool DrBERT embeddings for a list of terms."""
    if not terms or "tokenizer" not in _embedder:
        return torch.zeros(1)
    tok = _embedder["tokenizer"]
    mdl = _embedder["model"]
    inputs = tok(terms, return_tensors="pt", padding=True, truncation=True, max_length=64)
    with torch.no_grad():
        outputs = mdl(**inputs)
    return outputs.last_hidden_state[:, 0, :]  # CLS token


def _medical_confidence(word: str, ner_score: float) -> float:
    """
    Boost NER score with DrBERT medical-domain signal.
    Strategy: if DrBERT embedding norm is high (the term is in-vocabulary
    and semantically rich in the medical corpus), we trust the NER hit more.
    """
    if "model" not in _embedder:
        return ner_score
    emb = _embed([word])
    norm = float(emb.norm(dim=-1).mean())
    # Normalise norm to [0, 1] heuristically (DrBERT norms cluster around 8-14)
    domain_signal = min(norm / 12.0, 1.0)
    # Weighted blend: 70% NER score, 30% domain signal
    return round(0.7 * ner_score + 0.3 * domain_signal, 3)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_entities(text: str) -> tuple[list[dict], str]:
    """
    Returns (entities, detected_language).
    Each entity: {word, type, score}
    """
    lang = _detect_lang(text)
    ner_pipeline = _ner.get(lang if lang in _ner else "fr")

    raw = ner_pipeline(text)

    entities = []
    seen: set[str] = set()
    for e in raw:
        word = e["word"].strip()
        if not word or word.lower() in seen:
            continue
        seen.add(word.lower())

        score = e["score"]
        if lang == "fr":
            score = _medical_confidence(word, score)

        if score >= 0.55:
            entities.append(
                {"word": word, "type": e["entity_group"], "score": score}
            )

    return entities, lang
