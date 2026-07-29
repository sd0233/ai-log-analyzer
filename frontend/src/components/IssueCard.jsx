import { motion } from 'framer-motion'
import { AlertTriangle, AlertCircle, ShieldOff, Ticket } from 'lucide-react'

const SEVERITY_STYLES = {
  CRITICAL: { text: 'text-critical', bg: 'bg-critical/10', ring: 'ring-critical/30', Icon: AlertCircle },
  WARNING: { text: 'text-warning', bg: 'bg-warning/10', ring: 'ring-warning/30', Icon: AlertTriangle },
}

export default function IssueCard({ group, onCreateIncident, onIgnore, busy }) {
  const style = SEVERITY_STYLES[group.severity] || SEVERITY_STYLES.WARNING
  const { Icon } = style

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: -12, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, scale: 0.96 }}
      transition={{ type: 'spring', stiffness: 300, damping: 26 }}
      className={`rounded-xl border border-border bg-surface p-4 ring-1 ${style.ring}`}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className={`relative mt-0.5 rounded-lg p-1.5 ${style.bg}`}>
            {group.severity === 'CRITICAL' && (
              <span className="absolute inset-0 rounded-lg bg-critical/30 animate-ping" />
            )}
            <Icon size={16} className={`relative ${style.text}`} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="font-display text-sm font-semibold text-white">
                {group.issue_type.replace(/_/g, ' ')}
              </h3>
              <span className="rounded-full bg-black/30 px-2 py-0.5 text-[11px] font-mono text-slate-400">
                {group.host}
              </span>
            </div>
            <p className="mt-1 text-sm text-slate-400 line-clamp-1">{group.latest_message}</p>
            <div className="mt-2 flex items-center gap-3 text-[11px] font-mono text-slate-500">
              <span>{group.count} occurrence{group.count > 1 ? 's' : ''}</span>
              <span>{new Date(group.latest_timestamp).toLocaleTimeString()}</span>
            </div>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          {group.has_open_incident ? (
            <span className="flex items-center gap-1 rounded-full bg-ok/10 px-3 py-1 text-xs font-medium text-ok">
              <Ticket size={12} /> Ticket open
            </span>
          ) : (
            <button
              disabled={busy}
              onClick={() => onCreateIncident(group)}
              className="flex items-center gap-1 rounded-full bg-indigo-500 px-3 py-1 text-xs font-medium text-white transition hover:bg-indigo-400 disabled:opacity-50"
            >
              <Ticket size={12} /> Raise incident
            </button>
          )}
          <button
            disabled={busy}
            onClick={() => onIgnore(group)}
            className="flex items-center gap-1 rounded-full border border-border px-3 py-1 text-xs text-slate-400 transition hover:text-slate-200 disabled:opacity-50"
          >
            <ShieldOff size={12} /> Ignore
          </button>
        </div>
      </div>
    </motion.div>
  )
}
