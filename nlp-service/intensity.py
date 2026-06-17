"""
Intensity qualifier detection.

Scans text for intensity modifiers near symptom terms and returns a
weight per term (0.4 = mild, 1.0 = normal, 1.6 = severe).
Also returns human-readable intensity labels used in natural language output.
"""

import re

# ── Intensity lexicon ─────────────────────────────────────────────────────
LEVELS = {
    # (weight, label_fr, label_en)
    "very_low":  (0.4, "très légère",   "very mild"),
    "low":       (0.6, "légère",         "mild"),
    "moderate":  (1.0, "modérée",        "moderate"),
    "high":      (1.4, "importante",     "significant"),
    "very_high": (1.8, "sévère",         "severe"),
}

_MODIFIERS: list[tuple[str, str]] = [
    # (regex pattern, level_key)  — order matters, longest match first
    (r"\btrès\s+légèr\w*",          "very_low"),
    (r"\bun\s+peu\b",               "low"),
    (r"\blégèr\w+",                 "low"),
    (r"\bfaibl\w+",                 "low"),
    (r"\bpeu\b",                    "low"),
    (r"\bsubtle\b",                 "low"),
    (r"\bslight(?:ly)?\b",         "low"),
    (r"\bmild(?:ly)?\b",           "low"),
    (r"\bmodér\w+",                 "moderate"),
    (r"\bmoderate(?:ly)?\b",       "moderate"),
    (r"\bsomewhat\b",               "moderate"),
    (r"\bassez\b",                  "moderate"),
    (r"\bplutôt\b",                 "moderate"),
    (r"\bfortement\b",              "high"),
    (r"\bfort[e]?\b",               "high"),
    (r"\bimportant[e]?\b",          "high"),
    (r"\bsignificant\w*",           "high"),
    (r"\bquite\b",                  "high"),
    (r"\bvery\b",                   "high"),
    (r"\btrès\b",                   "high"),
    (r"\bvraiment\b",               "high"),
    (r"\bintens\w+",                "very_high"),
    (r"\bsévèr\w+",                 "very_high"),
    (r"\baigu[ë]?\b",               "very_high"),
    (r"\bterribl\w+",               "very_high"),
    (r"\bextrêmement\b",            "very_high"),
    (r"\bextremely?\b",             "very_high"),
    (r"\bsevere\w*",                "very_high"),
]

_WINDOW = 25  # characters before the symptom term to look for modifier

# Conjunctions/separators that break modifier scope
_SCOPE_BREAK = re.compile(
    r"[,;]|\bet\b|\band\b|\bwith\b|\bavec\b|\bou\b|\bor\b|\bmais\b|\bbut\b",
    re.IGNORECASE,
)


def get_intensity(term: str, term_start: int, text: str) -> tuple[float, str, str]:
    """
    Return (weight, label_fr, label_en) for *term* found at *term_start*
    in *text*.  Looks for an intensity modifier in the window directly before
    the term, stopping at conjunctions/commas so modifiers don't bleed across
    symptom boundaries.
    Defaults to (1.0, "modérée", "moderate") if none found.
    """
    window_start = max(0, term_start - _WINDOW)
    raw_context = text[window_start:term_start]

    # Truncate at the last scope-breaking separator to avoid cross-symptom bleed
    for m in _SCOPE_BREAK.finditer(raw_context):
        pass  # find the last match
    last_break = None
    for m in _SCOPE_BREAK.finditer(raw_context):
        last_break = m.end()
    if last_break is not None:
        raw_context = raw_context[last_break:]

    context = (raw_context + text[term_start:term_start + len(term)]).lower()

    for pattern, level_key in _MODIFIERS:
        if re.search(pattern, context, re.IGNORECASE):
            w, lf, le = LEVELS[level_key]
            return w, lf, le

    return 1.0, "modérée", "moderate"
