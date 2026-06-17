CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS consultations (
  id          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  session_id  UUID        NOT NULL,
  input_text  TEXT        NOT NULL,
  summary     TEXT        NOT NULL,
  diagnostics JSONB       NOT NULL DEFAULT '[]',
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS consultations_session_idx ON consultations (session_id);
CREATE INDEX IF NOT EXISTS consultations_created_idx ON consultations (created_at DESC);
