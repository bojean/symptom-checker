import { Router } from 'express'
import { getConsultations, getConsultationById } from '../services/consultationService.js'

const router = Router()

router.get('/history', async (req, res) => {
  const limit = Math.min(parseInt(req.query.limit ?? '20', 10) || 20, 100)
  try {
    const rows = await getConsultations(limit)
    res.json(rows)
  } catch (err) {
    console.error('GET /api/history error:', err.message)
    res.status(500).json({ error: 'Failed to fetch history' })
  }
})

router.get('/history/:id', async (req, res) => {
  try {
    const consultation = await getConsultationById(req.params.id)
    if (!consultation) return res.status(404).json({ error: 'Consultation not found' })
    res.json(consultation)
  } catch (err) {
    console.error('GET /api/history/:id error:', err.message)
    res.status(500).json({ error: 'Failed to fetch consultation' })
  }
})

export default router
