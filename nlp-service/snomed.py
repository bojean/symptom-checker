"""SNOMED CT local lookup via PostgreSQL pg_trgm."""

import os
import psycopg2
import psycopg2.extras

_conn = None

def _get_conn():
    global _conn
    if _conn is None or _conn.closed:
        _conn = psycopg2.connect(
            host=os.getenv("PGHOST", "localhost"),
            port=int(os.getenv("PGPORT", "5432")),
            dbname=os.getenv("PGDATABASE", "symptom_checker"),
            user=os.getenv("PGUSER", "postgres"),
            password=os.getenv("PGPASSWORD", "postgres"),
        )
        _conn.autocommit = True
    return _conn


def search_concepts(term: str, lang: str = "fr", limit: int = 3) -> list[dict]:
    """
    Find SNOMED concepts matching *term* using trigram similarity.
    Returns list of {concept_id, label_en, label_fr, semantic_tag, icd10, similarity}.
    """
    col = "label_fr" if lang == "fr" else "label_en"
    sql = f"""
        SELECT concept_id, label_en, label_fr, semantic_tag, icd10,
               similarity({col}, %(term)s) AS sim
        FROM snomed_local
        WHERE {col} %% %(term)s
        ORDER BY sim DESC
        LIMIT %(limit)s
    """
    try:
        cur = _get_conn().cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, {"term": term, "limit": limit})
        return [dict(r) for r in cur.fetchall()]
    except Exception:
        return []


def search_text_directly(text: str, lang: str = "fr", limit: int = 8) -> list[dict]:
    """
    Search SNOMED concepts directly against raw text using pg_trgm word_similarity.
    Used as fallback when NER returns no entities.
    """
    col = "label_fr" if lang == "fr" else "label_en"
    sql = f"""
        SELECT DISTINCT ON (concept_id)
               concept_id, label_en, label_fr, semantic_tag, icd10,
               word_similarity({col}, %(text)s) AS sim
        FROM snomed_local
        WHERE word_similarity({col}, %(text)s) > 0.3
        ORDER BY concept_id, sim DESC
        LIMIT %(limit)s
    """
    try:
        cur = _get_conn().cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, {"text": text, "limit": limit})
        rows = sorted(cur.fetchall(), key=lambda r: r["sim"], reverse=True)
        return [dict(r) for r in rows]
    except Exception:
        return []


def get_disorders_by_ids(concept_ids: list[int]) -> list[dict]:
    """Fetch disorder rows by a list of concept IDs."""
    if not concept_ids:
        return []
    placeholders = ",".join(["%s"] * len(concept_ids))
    sql = f"SELECT concept_id, label_en, label_fr, semantic_tag, icd10 FROM snomed_local WHERE concept_id IN ({placeholders})"
    try:
        cur = _get_conn().cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, concept_ids)
        return [dict(r) for r in cur.fetchall()]
    except Exception:
        return []


def search_disorders_for_symptoms(symptom_terms: list[str], lang: str = "fr") -> list[dict]:
    """
    Given a list of symptom terms, return matching disorders ranked by
    how many symptom terms they semantically cover.
    """
    if not symptom_terms:
        return []

    # Build a UNION query: for each term find top disorder matches
    conditions = []
    for term in symptom_terms:
        col = "label_fr" if lang == "fr" else "label_en"
        sql = f"""
            SELECT concept_id, label_en, label_fr, semantic_tag, icd10,
                   similarity({col}, %(term)s) AS sim
            FROM snomed_local
            WHERE semantic_tag = 'disorder' AND {col} %% %(term)s
        """
        try:
            cur = _get_conn().cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute(sql, {"term": term})
            for row in cur.fetchall():
                conditions.append(dict(row))
        except Exception:
            continue

    if not conditions:
        return []

    # Aggregate: sum similarity scores per concept, count how many terms matched
    aggregated: dict[int, dict] = {}
    for c in conditions:
        cid = c["concept_id"]
        if cid not in aggregated:
            aggregated[cid] = {**c, "total_sim": 0.0, "match_count": 0}
        aggregated[cid]["total_sim"] += float(c["sim"])
        aggregated[cid]["match_count"] += 1

    ranked = sorted(aggregated.values(), key=lambda x: x["total_sim"], reverse=True)
    return ranked[:6]
