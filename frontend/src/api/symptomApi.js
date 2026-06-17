import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export async function analyzeSymptoms(text, sessionId) {
  const { data } = await api.post('/analyze', { text, session_id: sessionId })
  return data
}

export async function getHistory(limit = 20) {
  const { data } = await api.get('/history', { params: { limit } })
  return data
}

export async function getConsultation(id) {
  const { data } = await api.get(`/history/${id}`)
  return data
}
