import QueryPanel from './components/QueryPanel.jsx'
import { useEffect, useState, useCallback, useRef } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import TopNav from './components/TopNav.jsx'
import EventsDashboard from './components/EventsDashboard.jsx'
import { api } from './api/client.js'
import UploadPanel from './components/UploadPanel.jsx'
import IncidentsPanel from './components/IncidentsPanel.jsx'
import LoginScreen from './components/LoginScreen.jsx'

export default function App() {
  const [tab, setTab] = useState('events')
  const [backendOnline, setBackendOnline] = useState(true)
  const [toast, setToast] = useState(null)
  const toastTimer = useRef(null)
  const [token, setToken] = useState(sessionStorage.getItem('signal_token'))
  const showToast = useCallback((message, kind = 'ok') => {
    setToast({ message, kind, id: Date.now() })
    clearTimeout(toastTimer.current)
    toastTimer.current = setTimeout(() => setToast(null), 4000)
  }, [])

useEffect(() => {
  if (token) api.health().then(() => setBackendOnline(true)).catch(() => setBackendOnline(false))
}, [token])

if (!token) {
  return <LoginScreen onLoggedIn={setToken} />
}

  return (
    <div className="min-h-screen bg-[#0b0c11]">
      <TopNav tab={tab} setTab={setTab} backendOnline={backendOnline} />

      <main className="mx-auto max-w-5xl px-6 py-8">
        {!backendOnline && (
          <div className="mb-6 rounded-xl border border-critical/40 bg-critical/10 px-4 py-3 text-sm text-critical">
            Can't reach the backend. Start it with{' '}
            <code className="font-mono">uvicorn app.main:app --reload</code> from the{' '}
            <code className="font-mono">backend/</code> folder, then refresh.
          </div>
        )}
        {tab === 'events' && <EventsDashboard showToast={showToast} />}
        {tab === 'query' && (
          <div className="py-12 text-center text-sm text-slate-500">
          {tab === 'query' && <QueryPanel />}
          </div>
        {tab === 'upload' && <UploadPanel showToast={showToast} />}
        {tab === 'incidents' && <IncidentsPanel showToast={showToast} />}
        )}
      </main>

      <AnimatePresence>
        {toast && (
          <motion.div
            key={toast.id}
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 10, scale: 0.95 }}
            className={`fixed bottom-6 left-1/2 -translate-x-1/2 rounded-full px-4 py-2 text-sm font-medium shadow-lg ${
              toast.kind === 'error' ? 'bg-critical text-white' : 'bg-ok text-black'
            }`}
          >
            {toast.message}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
