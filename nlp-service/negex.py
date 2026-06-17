"""
NegEx — clinical negation detection for French and English.

Algorithm:
  1. Find pre-negation triggers  (e.g. "sans", "pas de", "no", "without")
     → everything within the next N tokens is negated, until a reset term
  2. Find post-negation triggers (e.g. "absent", "négatif", "denied")
     → the symptom term immediately before the trigger is negated
  3. Reset terms ("mais", "but", "sauf") break the negation scope

Returns a list of negated character spans in the original text.
"""

import re

# ── Pre-negation triggers ─────────────────────────────────────────────────
_PRE_FR = [
    r"sans\s+(?:aucun[e]?\s+)?",
    r"pas\s+d[e']",
    r"pas\s+de\b",
    r"pas\b",
    r"aucun[e]?\s+",
    r"ni\b",
    r"absence\s+d[e']",
    r"absence\s+de\b",
    r"jamais\b",
    r"non\b",
    r"n[e'](?:\s+a\s+pas|\s+avait\s+pas)?\b",
    r"exclure?\b",
    r"exclu[e]?\b",
    r"infirm(?:er?|e)\b",
    r"élimin(?:er?|e)\b",
    r"négatif\s+pour\b",
]

_PRE_EN = [
    r"\bno\b",
    r"\bnot\b",
    r"\bwithout\b",
    r"\bdenie[sd]\b",
    r"\babsence\s+of\b",
    r"\bnever\b",
    r"\bnegative\s+for\b",
    r"\bneither\b",
    r"\bnor\b",
    r"\brules?\s+out\b",
    r"\bfree\s+of\b",
    r"\bno\s+evidence\s+of\b",
]

# ── Post-negation triggers ────────────────────────────────────────────────
_POST_FR = [r"\babsent[e]?\b", r"\bnié[e]?\b", r"\bnégatif(?:ve)?\b"]
_POST_EN = [r"\babsent\b", r"\bnegative\b", r"\bnot\s+present\b", r"\bdenied\b"]

# ── Reset terms — break negation scope ───────────────────────────────────
_RESET_FR = [r",", r"\bmais\b", r"\bcependant\b", r"\bor\b", r"\bsauf\b",
             r"\btoutefois\b", r"\bnéanmoins\b", r"\ben\s+revanche\b", r"\bpar\s+contre\b",
             r"\bj[e']?\s+ai\b", r"\bil\s+a\b", r"\belle\s+a\b"]
_RESET_EN = [r",", r"\bbut\b", r"\bhowever\b", r"\bexcept\b", r"\bthough\b",
             r"\balthough\b", r"\byet\b", r"\bstill\b", r"\bi\s+have\b", r"\bhe\s+has\b"]

# Scope window in characters for pre-negation
_PRE_WINDOW = 60
# Scope window in characters for post-negation
_POST_WINDOW = 40


def _build_pattern(triggers: list[str]) -> re.Pattern:
    return re.compile("|".join(triggers), re.IGNORECASE)


def _negated_spans_pre(text: str, triggers: list[str], resets: list[str]) -> list[tuple[int, int]]:
    spans = []
    trig_re = _build_pattern(triggers)
    reset_re = _build_pattern(resets)
    for m in trig_re.finditer(text):
        scope_start = m.end()
        scope_end = min(scope_start + _PRE_WINDOW, len(text))
        reset_m = reset_re.search(text, scope_start, scope_end)
        if reset_m:
            scope_end = reset_m.start()
        if scope_start < scope_end:
            spans.append((scope_start, scope_end))
    return spans


def _negated_spans_post(text: str, triggers: list[str]) -> list[tuple[int, int]]:
    spans = []
    trig_re = _build_pattern(triggers)
    for m in trig_re.finditer(text):
        scope_start = max(0, m.start() - _POST_WINDOW)
        scope_end = m.start()
        if scope_start < scope_end:
            spans.append((scope_start, scope_end))
    return spans


def find_negated_spans(text: str, lang: str = "fr") -> list[tuple[int, int]]:
    """
    Returns a list of (start, end) character spans in *text* that are in
    negation scope.  Any symptom term whose occurrence falls within one of
    these spans should be treated as negated.
    """
    t = text  # keep original case for position accuracy
    pre_triggers = _PRE_FR + _PRE_EN if lang == "fr" else _PRE_EN + _PRE_FR
    post_triggers = _POST_FR + _POST_EN if lang == "fr" else _POST_EN + _POST_FR
    resets = _RESET_FR + _RESET_EN

    spans = []
    spans.extend(_negated_spans_pre(t, pre_triggers, resets))
    spans.extend(_negated_spans_post(t, post_triggers))
    return spans


def extract_terms_with_positions(text: str) -> list[tuple[str, int, int]]:
    """
    Tokenise *text* into words + bigrams, returning (term, start, end) tuples
    with character offsets into the original string.
    """
    text_lower = text.lower()
    # Split on whitespace/punctuation while keeping positions
    token_re = re.compile(r"[^\s,;:.!?()\[\]]+")
    tokens: list[tuple[str, int, int]] = [
        (m.group(), m.start(), m.end()) for m in token_re.finditer(text_lower)
    ]

    result = list(tokens)
    for i in range(len(tokens) - 1):
        w1, s1, _ = tokens[i]
        w2, _, e2 = tokens[i + 1]
        result.append((f"{w1} {w2}", s1, e2))
    # Trigrams for common 3-word symptoms
    for i in range(len(tokens) - 2):
        w1, s1, _ = tokens[i]
        w2, _, _ = tokens[i + 1]
        w3, _, e3 = tokens[i + 2]
        result.append((f"{w1} {w2} {w3}", s1, e3))

    return result


def is_in_negated_span(start: int, negated_spans: list[tuple[int, int]]) -> bool:
    return any(s <= start < e for s, e in negated_spans)
