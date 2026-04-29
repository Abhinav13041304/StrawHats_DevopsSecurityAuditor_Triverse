export default function OwaspGrid({ owasp }) {
  return (
    <div className="owasp-section">
      <div className="owasp-title">OWASP Top 10 — 2021 Coverage</div>
      <div className="owasp-grid">
        {Object.entries(owasp).map(([id, info], i) => (
          <div key={id} className={`owasp-item ${info.status}`} style={{ '--child-i': i }}>
            <span className="owasp-status">{info.status === 'pass' ? '✅' : '⚠️'}</span>
            <span className="owasp-id">{id}</span>
            <span className="owasp-name">{info.name}</span>
            <span className="owasp-count">{info.count > 0 ? `${info.count} issues` : '—'}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
