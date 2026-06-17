import { useState, useEffect } from 'react'
import { getHistory } from '../api/symptomApi'
import DiagnosticCard from '../components/DiagnosticCard'

export default function HistoryPage() {
  const [consultations, setConsultations] = useState([])
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState(null)

  useEffect(() => {
    getHistory()
      .then(setConsultations)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="text-center text-gray-400 py-12">Chargement...</p>
  if (!consultations.length) return <p className="text-center text-gray-400 py-12">Aucune consultation enregistrée.</p>

  return (
    <div className="flex flex-col gap-3">
      <h2 className="text-lg font-semibold text-gray-800">Historique des consultations</h2>
      {consultations.map((c) => (
        <div key={c.id} className="border border-gray-200 rounded-xl overflow-hidden bg-white">
          <button
            onClick={() => setExpanded(expanded === c.id ? null : c.id)}
            className="w-full text-left px-4 py-3 flex justify-between items-center hover:bg-gray-50"
          >
            <div>
              <p className="text-sm font-medium text-gray-800 truncate max-w-xs">{c.input_text}</p>
              <p className="text-xs text-gray-400">{new Date(c.created_at).toLocaleString('fr-FR')}</p>
            </div>
            <span className="text-gray-400 text-sm">{expanded === c.id ? '▲' : '▼'}</span>
          </button>
          {expanded === c.id && (
            <div className="px-4 pb-4 flex flex-col gap-2 border-t border-gray-100">
              {c.diagnostics?.map((d, j) => <DiagnosticCard key={j} diagnostic={d} />)}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
