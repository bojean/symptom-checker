import axios from 'axios'

const NLP_URL = process.env.NLP_SERVICE_URL || 'http://localhost:8000'

export async function analyzeSymptoms(text, sessionId) {
  const { data } = await axios.post(
    `${NLP_URL}/analyze`,
    { text, session_id: sessionId },
    { timeout: 120_000 }
  )
  return data
}
