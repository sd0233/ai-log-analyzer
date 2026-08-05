import { motion } from 'framer-motion'
import { Activity, Search } from 'lucide-react'
import { Activity, Search, UploadCloud } from 'lucide-react'
import { Activity, Search, UploadCloud, Ticket } from 'lucide-react'

const TABS = [
  { id: 'events', label: 'Events', icon: Activity },
  { id: 'query', label: 'Ask', icon: Search },
  { id: 'upload', label: 'Upload', icon: UploadCloud },
  { id: 'incidents', label: 'Incidents', icon: Ticket },
]

export default function TopNav({ tab, setTab, backendOnline }) {
  return (
    <header className="flex items-center justify-between border-b border-border bg-panel/80 backdrop-blur px-6 py-4">
      <div className="flex items-center gap-3">
        <span className="font-display text-lg font-semibold tracking-tight text-white">Signal</span>
        <span className="text-xs text-slate-500 font-mono">AI Log Analyser</span>
      </div>

      <nav className="relative flex items-center gap-1 rounded-full bg-surface p-1">
        {TABS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            className={`relative z-10 flex items-center gap-2 rounded-full px-4 py-1.5 text-sm font-medium transition-colors ${
              tab === id ? 'text-white' : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab === id && (
              <motion.span
                layoutId="tab-pill"
                className="absolute inset-0 -z-10 rounded-full bg-gradient-to-r from-indigo-500 to-sky-500"
                transition={{ type: 'spring', stiffness: 400, damping: 30 }}
              />
            )}
            <Icon size={14} />
            {label}
          </button>
        ))}
      </nav>

      <div className="flex items-center gap-2 text-xs font-mono">
        <span className="relative flex h-2 w-2">
          <span
            className={`absolute inline-flex h-full w-full rounded-full ${
              backendOnline ? 'bg-ok' : 'bg-critical'
            } opacity-75 animate-ping`}
          />
          <span
            className={`relative inline-flex h-2 w-2 rounded-full ${
              backendOnline ? 'bg-ok' : 'bg-critical'
            }`}
          />
        </span>
        <span className={backendOnline ? 'text-ok' : 'text-critical'}>
          {backendOnline ? 'Backend online' : 'Backend offline'}
        </span>
      </div>
    </header>
  )
}
