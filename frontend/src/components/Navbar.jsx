import { Link, useLocation } from 'react-router-dom'

export default function Navbar() {
  const { pathname } = useLocation()

  return (
    <nav className="bg-white border-b border-gray-200 px-4 py-3">
      <div className="max-w-3xl mx-auto flex items-center justify-between">
        <span className="font-semibold text-blue-600 text-lg">SymptomChecker</span>
        <div className="flex gap-4">
          <Link
            to="/"
            className={`text-sm font-medium ${pathname === '/' ? 'text-blue-600' : 'text-gray-500 hover:text-gray-800'}`}
          >
            Consultation
          </Link>
          <Link
            to="/history"
            className={`text-sm font-medium ${pathname === '/history' ? 'text-blue-600' : 'text-gray-500 hover:text-gray-800'}`}
          >
            Historique
          </Link>
        </div>
      </div>
    </nav>
  )
}
