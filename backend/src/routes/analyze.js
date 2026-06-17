import { Router } from 'express'
import { analyzeSymptoms } from '../services/nlpService.js'
import { saveConsultation } from '../services/consultationService.js'

const router = Router()

router.post('/analyze', async (req, res) => {
  const { text, session_id } = req.body
  if (!text?.trim() || !session_id) {
    return res.status(400).json({ error: 'text and session_id are required' })
  }

  try {
    const result = await analyzeSymptoms(text.trim(), session_id)
    await saveConsultation({
      sessionId: session_id,
      inputText: text.trim(),
      summary: result.summary,
      diagnostics: result.diagnostics,
    })
    res.json(result)
  } catch (err) {
    console.error('POST /api/analyze error:', err.message)
    res.status(502).json({ error: 'Analyse impossible. Veuillez réessayer.' })
  }
})

export default router
