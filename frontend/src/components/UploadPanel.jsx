import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { UploadCloud, FileText } from 'lucide-react'
import { api } from '../api/client.js'
import IssueCard from './IssueCard.jsx'

const SOURCES = [
  { value: '', label: 'Auto-detect' },
  { value: 'splunk', label: 'Splunk' },
  { value: 'geneos', label: 'Geneos' },
  { value: 'newrelic', label: 'New Relic' },
]

export default function UploadPanel({ showToast }) {
  const [host, setHost] = useState('')
  const [source, setSource] = useState('')
  const [rawText, setRawText] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [busyKey, setBusyKey] = useState(null)

  const keyOf = (g) => `${g.issue_type}::${g.host}`

  async function submit(e) {
    e.preventDefault()
    if (!host.trim()) return showToast?.('Enter a host/system name first', 'error')
    if (!file && !rawText.trim()) return showToast?.('Upload a file or paste some log text', 'error')

    const formData = new FormData()
    formData.append('host', host.trim())
    if (source) formData.append('source', source)
    if (file) formData.append('file', file)
    else formData.append('raw_text', rawText)

    setLoading(true)
    try {
      const res = await api.uploadLogs(formData)
      setResult(res)
      showToast?.(`Parsed ${res.parsed_count} lines, found ${res.issue_count} issue(s)`, 'ok')
    } catch (err) {
      showToast?.(`Upload failed: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }

  async function handleCreateIncident(group) {
    setBusyKey(keyOf(group))
    try {
      const res = await api.createIncident({ issue_type: group.issue_type, host: group.host })
      showToast?.(res.message, res.created ? 'ok' : 'error')
      setResult((prev) => ({
        ...prev,
        groups: prev.groups.map((g) =>
          keyOf(g) === keyOf(group) ? { ...g, has_open_incident: res.created || g.has_open_incident } : g
        ),
      }))
    } catch (err) {
      showToast?.(`Failed to create incident: ${err.message}`, 'error')
    } finally {
      setBusyKey(null)
    }
  }

  async function handleIgnore(group) {
    setBusyKey(keyOf(group))
    try {
      await api.ignoreIssue({ issue_type: group.issue_type, host: group.host })
      showToast?.('Issue ignored', 'ok')
      setResult((prev) => ({ ...prev, groups: prev.groups.filter((g) => keyOf(g) !== keyOf(group)) }))
    } catch (err) {
      showToast?.(`Failed to ignore: ${err.message}`, 'error')
    } finally {
      setBusyKey(null)
    }
  }

  return (
    <div>
      <h2 className="font-display text-xl font-semibold text-white">Bring your own logs</h2>
      <p className="mt-1 text-sm text-slate-500">
        Upload a file or paste log text — we'll detect the format, flag known issues, and let you raise a ticket right here.
      </p>

      <form onSubmit={submit} className="mt-5 space-y-3">
        <div className="flex gap-3">
          <input
            value={host}
            onChange={(e) => setHost(e.target.value)}
            placeholder="Host / system name (e.g. checkout-api-03)"
            className="flex-1 rounded-lg border border-border bg-surface px-3 py-2 text-sm text-white placeholder:text-slate-600 outline-none focus:border-indigo-500"
          />
          <select
            value={source}
            onChange={(e) => setSource(e.target.value)}
            className="rounded-lg border border-border bg-surface px-3 py-2 text-sm text-slate-300 outline-none focus:border-indigo-500"
          >
            {SOURCES.map((s) => (
              <option key={s.value} value={s.value}>{s.label}</option>
            ))}
          </select>
        </div>

        <label className="flex cursor-pointer items-center justify-center gap-2 rounded-xl border-2 border-dashed border-border bg-surface/50 px-4 py-6 text-sm text-slate-500 transition hover:border-indigo-500 hover:text-slate-300">
          <UploadCloud size={18} />
          {file ? file.name : 'Click to choose a log file'}
          <input type="file" className="hidden" onChange={(e) => setFile(e.target.files?.[0] || null)} />
        </label>

        <div className="flex items-center gap-2 text-xs text-slate-600">
          <span className="h-px flex-1 bg-border" /> or paste text <span className="h-px flex-1 bg-border" />
        </div>

        <textarea
          value={rawText}
          onChange={(e) => setRawText(e.target.value)}
          placeholder="Paste raw log lines here…"
          rows={5}
          className="w-full rounded-lg border border-border bg-surface px-3 py-2 text-sm text-slate-200 placeholder:text-slate-600 outline-none focus:border-indigo-500 font-mono"
        />

        <motion.button
          whileTap={{ scale: 0.98 }}
          disabled={loading}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-indigo-500 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-400 disabled:opacity-50"
        >
          <FileText size={14} />
          {loading ? 'Analyzing…' : 'Analyze logs'}
        </motion.button>
      </form>

      <AnimatePresence>
        {result && (
          <motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} className="mt-6">
            <div className="mb-4 flex flex-wrap gap-3 text-xs font-mono text-slate-500">
              <span>format: <span className="text-slate-300">{result.format_detected}</span></span>
              <span>{result.parsed_count} of {result.total_lines} lines parsed</span>
              <span>{result.issue_count} flagged as known issues</span>
            </div>

            <div className="space-y-3">
              <AnimatePresence initial={false}>
                {result.groups.map((g) => (
                  <IssueCard
                    key={keyOf(g)}
                    group={g}
                    busy={busyKey === keyOf(g)}
                    onCreateIncident={handleCreateIncident}
                    onIgnore={handleIgnore}
                  />
                ))}
              </AnimatePresence>
              {result.groups.length === 0 && (
                <p className="py-8 text-center text-sm text-slate-500">
                  Parsed successfully — no known issue patterns matched. Looks clean.
                </p>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}