import { useState } from 'react'

export default function FindingCard({ finding, index }) {
  const [expanded, setExpanded] = useState(false)
  const severity = finding.severity.toLowerCase()

  return (
    <div
      className={`finding-card ${severity}`}
      style={{ animationDelay: `${Math.min(index * 0.04, 0.4)}s` }}
      onClick={() => setExpanded(!expanded)}
    >
      <div className="finding-top">
        <span className={`severity-badge ${severity}`}>{finding.severity}</span>
        <span className="finding-title">{finding.title}</span>
        {finding.cwe_id && <span className="cwe-badge">{finding.cwe_id}</span>}
      </div>

      <div className="finding-location">
        {finding.file_path}
        {finding.line_number > 0 && <span>:{finding.line_number}</span>}
      </div>

      {finding.code_snippet && (
        <div className="finding-snippet">{finding.code_snippet}</div>
      )}

      <div className="finding-description">{finding.description}</div>

      {!expanded ? (
        <button className="btn-show-fix" onClick={(e) => { e.stopPropagation(); setExpanded(true) }}>
          Show Fix →
        </button>
      ) : (
        <div className="finding-remediation">
          <div className="finding-remediation-label">Remediation</div>
          <div className="finding-remediation-text">{finding.remediation}</div>
        </div>
      )}
    </div>
  )
}
