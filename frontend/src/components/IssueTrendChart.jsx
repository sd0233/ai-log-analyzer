import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from 'recharts'

const COLORS = { CRITICAL: '#f43f5e', WARNING: '#f59e0b' }

export default function IssueTrendChart({ groups }) {
  const byType = {}
  for (const g of groups) {
    const key = g.issue_type
    if (!byType[key]) {
      byType[key] = { issue_type: key.replace(/_/g, ' '), count: 0, severity: g.severity }
    }
    byType[key].count += g.count
  }
  const data = Object.values(byType).sort((a, b) => b.count - a.count).slice(0, 6)

  if (data.length === 0) return null

  return (
    <div className="mb-6 rounded-xl border border-border bg-surface p-4">
      <p className="mb-3 text-xs font-medium uppercase tracking-wide text-slate-500">Top issue types</p>
      <ResponsiveContainer width="100%" height={160}>
        <BarChart data={data} layout="vertical" margin={{ left: 0, right: 16, top: 0, bottom: 0 }}>
          <XAxis type="number" hide />
          <YAxis
            type="category"
            dataKey="issue_type"
            width={110}
            tick={{ fill: '#94a3b8', fontSize: 11 }}
            axisLine={false}
            tickLine={false}
          />
          <Bar dataKey="count" radius={[0, 4, 4, 0]} barSize={14}>
            {data.map((entry, i) => (
              <Cell key={i} fill={COLORS[entry.severity] || '#64748b'} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
