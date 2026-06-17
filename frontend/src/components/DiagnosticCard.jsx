const SEVERITY_STYLES = {
  low:    { label: 'Bénin',    cls: 'bg-green-100 text-green-800'  },
  medium: { label: 'Modéré',   cls: 'bg-yellow-100 text-yellow-800' },
  high:   { label: 'Urgent',   cls: 'bg-red-100 text-red-800'      },
}

export default function DiagnosticCard({ diagnostic }) {
  const severity = SEVERITY_STYLES[diagnostic.severity] ?? SEVERITY_STYLES.low

  return (
    <div className="border border-gray-200 rounded-xl p-4 bg-white shadow-sm">
      <div className="flex items-start justify-between gap-2">
        <h3 className="font-semibold text-gray-800">{diagnostic.name}</h3>
        <span className={`text-xs font-medium px-2 py-1 rounded-full ${severity.cls}`}>
          {severity.label}
        </span>
      </div>
      <p className="text-sm text-gray-500 mt-1">{diagnostic.description}</p>
      <div className="mt-3 flex items-center gap-2">
        <div className="flex-1 bg-gray-100 rounded-full h-1.5">
          <div
            className="bg-blue-500 h-1.5 rounded-full"
            style={{ width: `${Math.round(diagnostic.confidence * 100)}%` }}
          />
        </div>
        <span className="text-xs text-gray-500 w-10 text-right">
          {Math.round(diagnostic.confidence * 100)}%
        </span>
      </div>
      {diagnostic.snomed_concepts?.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {diagnostic.snomed_concepts.map((c) => (
            <span key={c.id} className="text-xs bg-blue-50 text-blue-600 px-2 py-0.5 rounded-full">
              {c.label}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
