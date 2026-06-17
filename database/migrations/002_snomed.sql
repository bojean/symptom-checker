CREATE TABLE IF NOT EXISTS snomed_concepts (
  concept_id  BIGINT  PRIMARY KEY,
  active      BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS snomed_descriptions (
  description_id  BIGINT   PRIMARY KEY,
  concept_id      BIGINT   NOT NULL REFERENCES snomed_concepts(concept_id),
  language_code   CHAR(5)  NOT NULL,
  term            TEXT     NOT NULL,
  type_id         BIGINT   NOT NULL,
  active          BOOLEAN  NOT NULL
);

CREATE INDEX IF NOT EXISTS snomed_desc_concept_idx
  ON snomed_descriptions (concept_id);

CREATE INDEX IF NOT EXISTS snomed_desc_search_idx
  ON snomed_descriptions USING gin (to_tsvector('english', term))
  WHERE active = TRUE;

CREATE INDEX IF NOT EXISTS snomed_desc_lang_active_idx
  ON snomed_descriptions (language_code, active);
