import pool from '../db/pool.js'

export async function saveConsultation({ sessionId, inputText, summary, diagnostics }) {
  const { rows } = await pool.query(
    `INSERT INTO consultations (session_id, input_text, summary, diagnostics)
     VALUES ($1, $2, $3, $4)
     RETURNING id, session_id, input_text, summary, diagnostics, created_at`,
    [sessionId, inputText, summary, JSON.stringify(diagnostics)]
  )
  return rows[0]
}

export async function getConsultations(limit = 20) {
  const { rows } = await pool.query(
    `SELECT id, session_id, input_text, summary, diagnostics, created_at
     FROM consultations
     ORDER BY created_at DESC
     LIMIT $1`,
    [limit]
  )
  return rows
}

export async function getConsultationById(id) {
  const { rows } = await pool.query(
    `SELECT id, session_id, input_text, summary, diagnostics, created_at
     FROM consultations
     WHERE id = $1`,
    [id]
  )
  return rows[0] ?? null
}
