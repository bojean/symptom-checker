import 'dotenv/config'
import express from 'express'
import helmet from 'helmet'
import cors from 'cors'
import morgan from 'morgan'
import { rateLimit } from 'express-rate-limit'

import analyzeRouter from './routes/analyze.js'
import historyRouter from './routes/history.js'

const app = express()
const PORT = process.env.PORT || 4000

app.use(helmet())
app.use(cors())
app.use(morgan('dev'))
app.use(express.json())
app.use(rateLimit({ windowMs: 60_000, max: 30, standardHeaders: true, legacyHeaders: false }))

app.use('/api', analyzeRouter)
app.use('/api', historyRouter)

app.get('/health', (_req, res) => res.json({ status: 'ok' }))

app.listen(PORT, () => console.log(`Backend listening on http://localhost:${PORT}`))
