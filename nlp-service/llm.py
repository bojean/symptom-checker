"""
Local LLM module — Llama 3.2 1B via llama-cpp-python.

Role: PRE-PROCESSING only.
  Given the patient's raw text, extract a structured list of symptoms
  (present and absent) that feeds into the SNOMED voting engine.
  This handles colloquial expressions, typos, and complex sentences
  that keyword matching alone would miss.

  Summary generation remains rule-based (descriptions.py) which is
  more reliable and hallucination-free for a 1B model.
"""

from __future__ import annotations
import json
import os
import re
import threading
import time

_MODEL_PATH = os.getenv(
    "LLM_MODEL_PATH",
    "/home/sysadmin/.ollama/models/blobs/"
    "sha256-74701a8c35f6c8d9a4b91f3f3497643001d63e0c7a84e085bed452548fa88d45",
)
_N_THREADS = int(os.getenv("LLM_THREADS", "4"))
_TIMEOUT   = 20  # seconds

_llm       = None
_lock      = threading.Lock()
_available = False


def load_llm() -> None:
    global _llm, _available
    if not os.path.exists(_MODEL_PATH):
        print(f"[LLM] Model not found — LLM disabled.")
        return
    try:
        from llama_cpp import Llama
        print("[LLM] Loading Llama 3.2 1B …")
        t0 = time.time()
        _llm = Llama(model_path=_MODEL_PATH, n_ctx=512, n_threads=_N_THREADS, verbose=False)
        _available = True
        print(f"[LLM] Ready in {time.time()-t0:.1f}s")
    except Exception as exc:
        print(f"[LLM] Failed to load: {exc}")


def is_available() -> bool:
    return _available


# ── Symptom extraction ────────────────────────────────────────────────────────

def _extract_prompt(text: str, lang: str) -> str:
    if lang == "fr":
        return (
            f"Extrais les symptômes du texte médical suivant.\n"
            f"Réponds UNIQUEMENT en JSON: {{\"present\": [...], \"absent\": [...]}}\n"
            f"Texte: \"{text}\"\n"
            f"JSON:"
        )
    return (
        f"Extract symptoms from the following medical text.\n"
        f"Reply ONLY with JSON: {{\"present\": [...], \"absent\": [...]}}\n"
        f"Text: \"{text}\"\n"
        f"JSON:"
    )


def extract_symptoms(text: str, lang: str = "fr") -> dict | None:
    """
    Use LLM to extract present/absent symptoms as structured JSON.
    Returns {"present": [...], "absent": [...]} or None on failure.
    """
    if not _available or _llm is None:
        return None

    prompt = _extract_prompt(text, lang)
    result: list[str] = []
    error:  list[Exception] = []

    def _run():
        try:
            with _lock:
                out = _llm(
                    prompt,
                    max_tokens=120,
                    temperature=0.0,
                    stop=["\n\n", "Texte:", "Text:"],
                )
            result.append(out["choices"][0]["text"].strip())
        except Exception as exc:
            error.append(exc)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    t.join(timeout=_TIMEOUT)

    if error or not result:
        return None

    raw = result[0]
    # Extract JSON from the response
    m = re.search(r'\{.*\}', raw, re.DOTALL)
    if not m:
        return None
    try:
        data = json.loads(m.group())
        present = [s.lower().strip() for s in data.get("present", []) if isinstance(s, str)]
        absent  = [s.lower().strip() for s in data.get("absent",  []) if isinstance(s, str)]
        if not present and not absent:
            return None
        return {"present": present, "absent": absent}
    except (json.JSONDecodeError, AttributeError):
        return None
