import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Search, Sparkles, AlertCircle } from 'lucide-react'
import { api } from '../api/client.js'

const EXAMPLES = [
  'show me critical ssl errors in the last 6 hours',
  'any authentication failures on auth-service-01?',
  'list warning events from newrelic today',
]

const SEVERITY_DOT = {
  CRITICAL: 'bg-critical',
  WARNING: 'bg-warning',
  INFO: 'bg-info',
}

export default function QueryPanel() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  async function runQuery(q) {
    const text = (q ?? question).trim()
    if (!text) return
    setQuestion(text)
    setLoading(true)
    setError(null)
    try {
      const res = await api.query(text)
      setResult(res)
    } catch (err) {
      setError(err.message)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 className="font-display text-xl font-semibold text-white">Ask about your logs</h2>
      <p className="mt-1 text-sm text-slate-500">
        Plain English in, filtered results out — no query language required.
      </p>

      <form onSubmit={(e) => { e.preventDefault(); runQuery() }} className="mt-5 flex items-center gap-2">
        <div className="relative flex-1">
          <Search size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. show me critical database connection issues today"
            className="w-full rounded-full border border-border bg-surface py-2.5 pl-9 pr-4 text-sm text-white placeholder:text-slate-600 outline-none focus:border-indigo-500"
          />
        </div>
        <motion.button
          whileTap={{ scale: 0.96 }}
          disabled={loading}
          className="flex items-center gap-1.5 rounded-full bg-indigo-500 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-400 disabled:opacity-50"
        >
          {loading ? (
            <motion.span animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 0.8, ease: 'linear' }}>
              <Sparkles size={14} />
            </motion.span>
          ) : (
            <Sparkles size={14} />
          )}
          {loading ? 'Thinking…' : 'Ask'}
        </motion.button>
      </form>

      <div className="mt-3 flex flex-wrap gap-2">
        {EXAMPLES.map((ex) => (
          <button
            key={ex}
            onClick={() => runQuery(ex)}
            className="rounded-full border border-border px-3 py-1 text-xs text-slate-400 transition hover:border-indigo-500 hover:text-slate-200"
          >
            {ex}
          </button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        {error && (
          <motion.div
            key="error"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="mt-6 flex items-center gap-2 rounded-xl border border-critical/40 bg-critical/10 px-4 py-3 text-sm text-critical"
          >
            <AlertCircle size={16} /> {error}
          </motion.div>
        )}

        {result && !error && (
          <motion.div
            key={result.question}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="mt-6"
          >
            <div className="rounded-xl border border-indigo-500/30 bg-indigo-500/5 px-4 py-3 text-sm text-slate-200">
              {result.answer}
            </div>

            {Object.keys(result.interpreted_filters).length > 0 && (
              <div className="mt-3 flex flex-wrap gap-1.5">
                {Object.entries(result.interpreted_filters).map(([k, v]) => (
                  <span key={k} className="rounded-full bg-black/30 px-2.5 py-1 text-[11px] font-mono text-slate-400">
                    {k}: {String(v)}
                  </span>
                ))}
              </div>
            )}

            <div className="mt-4 space-y-2">
              {result.results.slice(0, 30).map((r, i) => (
                <motion.div
                  key={r.id}
                  initial={{ opacity: 0, x: -8 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.02 }}
                  className="flex items-start gap-3 rounded-lg border border-border bg-surface px-3 py-2"
                >
                  <span className={`mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full ${SEVERITY_DOT[r.severity] || 'bg-slate-500'}`} />
                  <div className="min-w-0">
                    <p className="truncate text-sm text-slate-200">{r.message}</p>
                    <p className="mt-0.5 text-[11px] font-mono text-slate-500">
                      {r.source} · {r.host} · {new Date(r.event_timestamp).toLocaleString()}
                    </p>
                  </div>
                </motion.div>
              ))}
            </div>
            {result.results.length > 30 && (
              <p className="mt-2 text-center text-xs text-slate-600">
                Showing 30 of {result.result_count} matches
              </p>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
