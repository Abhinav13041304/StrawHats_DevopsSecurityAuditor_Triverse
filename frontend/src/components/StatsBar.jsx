import { useCountUp } from '../utils/useCountUp'

export default function StatsBar({ summary }) {
  const total = useCountUp(summary.total_findings, 1500)
  const critical = useCountUp(summary.critical, 1500)
  const high = useCountUp(summary.high, 1500)
  const medium = useCountUp(summary.medium, 1500)

  return (
    <div className="stats-grid">
      <div className="stat-card" style={{ '--child-i': 0 }}>
        <div className="stat-number" style={{ color: '#0a0a0a' }}>{total}</div>
        <div className="stat-label">Total Findings</div>
      </div>
      <div className="stat-card" style={{ '--child-i': 1 }}>
        <div className="stat-number" style={{ color: '#ef4444' }}>{critical}</div>
        <div className="stat-label">Critical</div>
      </div>
      <div className="stat-card" style={{ '--child-i': 2 }}>
        <div className="stat-number" style={{ color: '#f97316' }}>{high}</div>
        <div className="stat-label">High</div>
      </div>
      <div className="stat-card" style={{ '--child-i': 3 }}>
        <div className="stat-number" style={{ color: '#eab308' }}>{medium}</div>
        <div className="stat-label">Medium</div>
      </div>
    </div>
  )
}
