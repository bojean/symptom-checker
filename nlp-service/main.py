import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ner import load_models, extract_entities
from engine import analyze
from llm import load_llm, is_available as llm_available, extract_symptoms


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_models()
    load_llm()
    yield


app = FastAPI(title="Symptom Checker NLP Service", lifespan=lifespan)


class AnalyzeRequest(BaseModel):
    text: str
    session_id: str


@app.post("/analyze")
async def analyze_endpoint(request: AnalyzeRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="text is required")

    try:
        entities, lang = extract_entities(request.text)

        # ── LLM pre-processing: enrich raw_text with extracted symptom hints ─
        llm_hints: dict | None = None
        if llm_available():
            llm_hints = extract_symptoms(request.text, lang=lang)

        result = analyze(entities, lang, raw_text=request.text, llm_hints=llm_hints)

        negated       = result.pop("_negated", [])
        intensity_raw = result.pop("_intensity_notes", [])
        positives     = result.pop("_matched_terms", [])

        result["_meta"] = {
            "lang": lang,
            "ner_entities": len(entities),
            "negated": negated,
            "llm_hints": llm_hints,
        }
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/health")
async def health():
    return {"status": "ok", "llm": llm_available()}
