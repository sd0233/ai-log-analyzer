import { useEffect, useState, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Ticket, CheckCircle2, ChevronDown, Sparkles, Send } from 'lucide-react'
import { api } from '../api/client.js'

const CONFIDENCE_STYLES = {
  high: 'border-indigo-500/40 bg-indigo-500/5',
  medium: 'border-border bg-surface',
  low: 'border-dashed border-border bg-surface/50',
}

export default function IncidentsPanel({ showToast }) {
  const [incidents, setIncidents] = useState([])
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState(null)

  const load = useCallback(async () => {
    try {
      const data = await api.listIncidents()
      setIncidents(data)
    } catch (err) {
      showToast?.(`Failed to load incidents: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }, [showToast])

  useEffect(() => { load() }, [load])

  const open = incidents.filter((i) => i.status === 'open')
  const closed = incidents.filter((i) => i.status === 'closed')

  return (
    <div>
      <h2 className="font-display text-xl font-semibold text-white">Incidents</h2>
      <p className="mt-1 text-sm text-slate-500">{open.length} open · {closed.length} resolved</p>

      <div className="mt-5 space-y-3">
        {open.map((inc) => (
          <IncidentRow
            key={inc.id}
            incident={inc}
            expanded={expandedId === inc.id}
            onToggle={() => setExpandedId(expandedId === inc.id ? null : inc.id)}
            onResolved={() => { setExpandedId(null); load() }}
            showToast={showToast}
          />
        ))}
        {open.length === 0 && !loading && (
          <p className="py-6 text-center text-sm text-slate-500">No open incidents.</p>
        )}
      </div>

      {closed.length > 0 && (
        <>
          <h3 className="mt-8 mb-3 text-xs uppercase tracking-wide text-slate-600">Resolved</h3>
          <div className="space-y-2">
            {closed.map((inc) => (
              <div
                key={inc.id}
                className="flex items-center gap-3 rounded-lg border border-border bg-surface/50 px-3 py-2 text-sm text-slate-500"
              >
                <CheckCircle2 size={14} className="shrink-0 text-ok" />
                <span className="truncate">{inc.description}</span>
                <span className="ml-auto shrink-0 font-mono text-[11px]">{inc.servicenow_incident_number}</span>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

function IncidentRow({ incident, expanded, onToggle, onResolved, showToast }) {
  const [suggestions, setSuggestions] = useState(null)
  const [loadingSuggestions, setLoadingSuggestions] = useState(false)
  const [resolutionText, setResolutionText] = useState('')
  const [submitting, setSubmitting] = useState(false)

  async function handleToggle() {
    onToggle()
    if (!expanded && !suggestions) {
      setLoadingSuggestions(true)
      try {
        const data = await api.getSuggestions(incident.id)
        setSuggestions(data)
      } catch (err) {
        showToast?.(`Failed to load suggestions: ${err.message}`, 'error')
      } finally {
        setLoadingSuggestions(false)
      }
    }
  }

  async function submitResolution() {
    if (!resolutionText.trim()) return
    setSubmitting(true)
    try {
      await api.resolveIncident(incident.id, resolutionText.trim())
      showToast?.('Incident resolved — KB updated', 'ok')
      onResolved()
    } catch (err) {
      showToast?.(`Failed to resolve: ${err.message}`, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <motion.div layout className="overflow-hidden rounded-xl border border-border bg-surface">
      <button onClick={handleToggle} className="flex w-full items-center gap-3 px-4 py-3 text-left">
        <Ticket size={16} className="shrink-0 text-indigo-400" />
        <div className="min-w-0 flex-1">
          <p className="truncate text-sm font-medium text-white">{incident.description}</p>
          <p className="text-[11px] font-mono text-slate-500">
            {incident.servicenow_incident_number} · {incident.host}
          </p>
        </div>
        <motion.span animate={{ rotate: expanded ? 180 : 0 }}>
          <ChevronDown size={16} className="text-slate-500" />
        </motion.span>
      </button>

      <AnimatePresence initial={false}>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25 }}
          >
            <div className="border-t border-border px-4 py-4">
              <p className="mb-2 flex items-center gap-1.5 text-xs font-medium text-slate-400">
                <Sparkles size={12} /> Suggested fixes
              </p>

              {loadingSuggestions && <p className="text-xs text-slate-600">Loading…</p>}

              <div className="space-y-2">
                {suggestions?.map((s, i) => (
                  <button
                    key={i}
                    onClick={() => setResolutionText(s.text)}
                    className={`w-full rounded-lg border px-3 py-2 text-left text-xs text-slate-300 transition hover:border-indigo-500 ${CONFIDENCE_STYLES[s.confidence]}`}
                  >
                    <div className="mb-1 flex items-center gap-2 text-[10px] uppercase tracking-wide text-slate-500">
                      <span>{s.source.replace('_', ' ')}</span>
                      {s.resolved_on_host && <span>· fixed before on {s.resolved_on_host}</span>}
                    </div>
                    {s.text}
                  </button>
                ))}
              </div>

              <p className="mb-1.5 mt-4 text-xs font-medium text-slate-400">Resolution notes</p>
              <textarea
                value={resolutionText}
                onChange={(e) => setResolutionText(e.target.value)}
                placeholder="What actually fixed it? (click a suggestion above to use it as a starting point)"
                rows={3}
                className="w-full rounded-lg border border-border bg-panel px-3 py-2 text-sm text-slate-200 placeholder:text-slate-600 outline-none focus:border-indigo-500"
              />
              <motion.button
                whileTap={{ scale: 0.98 }}
                onClick={submitResolution}
                disabled={submitting || !resolutionText.trim()}
                className="mt-2 flex items-center gap-1.5 rounded-lg bg-ok px-3 py-1.5 text-xs font-medium text-black transition hover:brightness-110 disabled:opacity-50"
              >
                <Send size={12} /> {submitting ? 'Resolving…' : 'Mark resolved'}
              </motion.button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  )
}
