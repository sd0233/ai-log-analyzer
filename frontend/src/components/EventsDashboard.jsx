import { useEffect, useState, useCallback, useRef } from 'react'
import { AnimatePresence, motion } from 'framer-motion'
import { RefreshCw } from 'lucide-react'
import { api } from '../api/client.js'
import IssueCard from './IssueCard.jsx'
import IssueTrendChart from './IssueTrendChart.jsx'

const POLL_INTERVAL_MS = 8000

export default function EventsDashboard({ showToast }) {
  const [groups, setGroups] = useState([])
  const [loading, setLoading] = useState(true)
  const [busyKey, setBusyKey] = useState(null)
  const pollTimer = useRef(null)

  const load = useCallback(async () => {
    try {
      const data = await api.issueGroups()
      setGroups(data)
    } catch (err) {
      showToast?.(`Failed to load events: ${err.message}`, 'error')
    } finally {
      setLoading(false)
    }
  }, [showToast])

  useEffect(() => {
    load()
    pollTimer.current = setInterval(load, POLL_INTERVAL_MS)
    return () => clearInterval(pollTimer.current)
  }, [load])

  const keyOf = (g) => `${g.issue_type}::${g.host}`

  const handleCreateIncident = async (group) => {
    setBusyKey(keyOf(group))
    try {
      const res = await api.createIncident({ issue_type: group.issue_type, host: group.host })
      showToast?.(res.message, res.created ? 'ok' : 'error')
      await load()
    } catch (err) {
      showToast?.(`Failed to create incident: ${err.message}`, 'error')
    } finally {
      setBusyKey(null)
    }
  }

  const handleIgnore = async (group) => {
    setBusyKey(keyOf(group))
    try {
      await api.ignoreIssue({ issue_type: group.issue_type, host: group.host })
      showToast?.('Issue ignored', 'ok')
      setGroups((prev) => prev.filter((g) => keyOf(g) !== keyOf(group)))
    } catch (err) {
      showToast?.(`Failed to ignore: ${err.message}`, 'error')
    } finally {
      setBusyKey(null)
    }
  }

  const criticalCount = groups.filter((g) => g.severity === 'CRITICAL').length
  const warningCount = groups.filter((g) => g.severity === 'WARNING').length

  return (
    <div>
      <div className="mb-6 flex items-center gap-4">
        <StatPill label="Critical" value={criticalCount} className="text-critical" />
        <StatPill label="Warning" value={warningCount} className="text-warning" />
        <span className="ml-auto flex items-center gap-1.5 text-xs text-slate-500 font-mono">
          <RefreshCw size={12} className={loading ? 'animate-spin' : ''} />
          auto-refreshing every {POLL_INTERVAL_MS / 1000}s
        </span>
      </div>
      
      <IssueTrendChart groups={groups} />

      <div className="space-y-3">
         {loading && groups.length === 0 && (
          <>
            {[0, 1, 2].map((i) => (
              <div
                key={i}
                className="h-[72px] animate-pulse rounded-xl border border-border bg-surface"
                style={{ animationDelay: `${i * 100}ms` }}
              />
            ))}
          </>
        )}
        <AnimatePresence initial={false}>
          {groups.map((g) => (
            <IssueCard
              key={keyOf(g)}
              group={g}
              busy={busyKey === keyOf(g)}
              onCreateIncident={handleCreateIncident}
              onIgnore={handleIgnore}
            />
          ))}
        </AnimatePresence>
        {!loading && groups.length === 0 && (
          <p className="py-12 text-center text-sm text-slate-500">No active issues. All clear.</p>
        )}
      </div>
    </div>
  )
}

function StatPill({ label, value, className }) {
  return (
    <motion.div
      key={value}
      initial={{ scale: 1.15 }}
      animate={{ scale: 1 }}
      transition={{ type: 'spring', stiffness: 300, damping: 15 }}
      className="rounded-xl border border-border bg-surface px-4 py-2"
    >
      <div className={`font-display text-2xl font-bold ${className}`}>{value}</div>
      <div className="text-[11px] uppercase tracking-wide text-slate-500">{label}</div>
    </motion.div>
  )
}
