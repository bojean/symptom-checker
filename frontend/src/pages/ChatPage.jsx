import { useState, useRef, useEffect } from 'react'
import { analyzeSymptoms } from '../api/symptomApi'
import DiagnosticCard from '../components/DiagnosticCard'

const DISCLAIMER = "⚠️ Ces informations sont fournies à titre indicatif et ne remplacent pas un avis médical professionnel. Consultez un médecin pour tout problème de santé."

export default function ChatPage() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'Bonjour ! Décrivez vos symptômes et je vous donnerai des pistes de réflexion. Rappelez-vous que je ne remplace pas un médecin.' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [sessionId] = useState(() => crypto.randomUUID())
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  async function handleSubmit(e) {
    e.preventDefault()
    const text = input.trim()
    if (!text || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', text }])
    setLoading(true)

    try {
      const result = await analyzeSymptoms(text, sessionId)
      setMessages((prev) => [...prev, { role: 'assistant', result }])
    } catch {
      setMessages((prev) => [...prev, {
        role: 'assistant',
        text: 'Une erreur est survenue. Veuillez réessayer.'
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <p className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded-lg px-3 py-2">
        {DISCLAIMER}
      </p>

      <div className="flex flex-col gap-3 min-h-96">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'user' ? (
              <div className="bg-blue-600 text-white rounded-2xl rounded-tr-sm px-4 py-2 max-w-sm text-sm">
                {msg.text}
              </div>
            ) : msg.result ? (
              <div className="flex flex-col gap-2 w-full">
                <p className="text-sm text-gray-700">{msg.result.summary}</p>
                {msg.result.diagnostics?.map((d, j) => (
                  <DiagnosticCard key={j} diagnostic={d} />
                ))}
              </div>
            ) : (
              <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm px-4 py-2 max-w-sm text-sm text-gray-700">
                {msg.text}
              </div>
            )}
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-200 rounded-2xl px-4 py-2 text-sm text-gray-400">
              Analyse en cours...
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2 mt-auto">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Décrivez vos symptômes..."
          className="flex-1 border border-gray-300 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-400"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="bg-blue-600 text-white rounded-xl px-4 py-2 text-sm font-medium disabled:opacity-40 hover:bg-blue-700 transition"
        >
          Envoyer
        </button>
      </form>
    </div>
  )
}
