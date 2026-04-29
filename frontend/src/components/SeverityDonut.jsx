export default function SeverityDonut({ summary }) {
  const { critical = 0, high = 0, medium = 0, low = 0 } = summary
  const total = critical + high + medium + low || 1
  const data = [
    { label: 'Critical', count: critical, color: 'var(--severity-critical)' },
    { label: 'High', count: high, color: 'var(--severity-high)' },
    { label: 'Medium', count: medium, color: 'var(--severity-medium)' },
    { label: 'Low', count: low, color: 'var(--severity-low)' },
  ]
  const r = 50, cx = 60, cy = 60, sw = 14
  let cumulative = 0

  return (
    <div className="donut-section">
      <div>
        <div className="donut-section-title">Severity Distribution</div>
        <svg className="donut-svg" viewBox="0 0 120 120">
          {data.map((d, i) => {
            const pct = d.count / total
            const circ = 2 * Math.PI * r
            const offset = cumulative * circ
            cumulative += pct
            return pct > 0 ? (
              <circle key={i} cx={cx} cy={cy} r={r} fill="none" stroke={d.color} strokeWidth={sw}
                strokeDasharray={`${pct * circ} ${circ}`} strokeDashoffset={-offset}
                transform={`rotate(-90 ${cx} ${cy})`} style={{ transition: 'all 1s ease' }} />
            ) : null
          })}
          <text x={cx} y={cy - 4} textAnchor="middle" fill="var(--text-primary)" fontSize="18" fontWeight="900" fontFamily="var(--font-ui)">{total}</text>
          <text x={cx} y={cy + 12} textAnchor="middle" fill="var(--text-muted)" fontSize="7" fontWeight="600" fontFamily="var(--font-ui)">FINDINGS</text>
        </svg>
      </div>
      <div className="donut-legend">
        {data.map((d, i) => (
          <div key={i} className="donut-legend-item">
            <div className="donut-legend-dot" style={{ background: d.color }} />
            <span>{d.label}</span>
            <span className="donut-legend-count" style={{ color: d.color }}>{d.count}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
