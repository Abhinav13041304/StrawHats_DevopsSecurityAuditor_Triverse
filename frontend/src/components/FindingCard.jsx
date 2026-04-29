import { useState } from 'react'

const API_BASE = import.meta.env.DEV ? "http://localhost:8000" : "";

async function getAIFix(finding) {
  const res = await fetch(`${API_BASE}/api/ai-fix`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      title: finding.title,
      severity: finding.severity,
      file_path: finding.file_path,
      line_number: finding.line_number,
      cwe_id: finding.cwe_id || '',
      description: finding.description,
      code_snippet: finding.code_snippet || '',
    }),
  })

  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    throw new Error(err.detail || `AI fix request failed: ${res.status}`)
  }

  const data = await res.json()
  return data.fix
}

export default function FindingCard({ finding, index }) {
  const [expanded, setExpanded] = useState(false)
  const [aiFix, setAiFix] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const severity = finding.severity.toLowerCase()

  const handleShowFix = async (e) => {
    e.stopPropagation()
    setExpanded(true)

    // If we already have an AI fix, don't re-fetch
    if (aiFix) return

    setLoading(true)
    setError(null)
    try {
      const fix = await getAIFix(finding)
      setAiFix(fix)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      className={`finding-card ${severity}`}
      style={{ '--child-i': index }}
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
        <button className="btn-show-fix" onClick={handleShowFix}>
          <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" style={{verticalAlign: 'middle', marginRight: 5}}>
            <path d="M8 1v14M1 8h14"/>
          </svg>
          AI Fix →
        </button>
      ) : (
        <div className="finding-remediation" onClick={e => e.stopPropagation()}>
          <div className="finding-remediation-label">
            <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="var(--red)" strokeWidth="1.5" strokeLinecap="round" style={{verticalAlign: 'middle', marginRight: 6}}>
              <circle cx="8" cy="8" r="6"/>
              <path d="M8 4v5l3 2"/>
            </svg>
            {loading ? 'Generating AI Fix...' : 'AI-Powered Remediation'}
          </div>

          {loading && (
            <div className="ai-fix-loading">
              <div className="ai-fix-pulse"></div>
              <span>Analyzing vulnerability and generating secure fix...</span>
            </div>
          )}

          {error && (
            <div className="ai-fix-error">
              ⚠ {error}
              <div className="finding-remediation-text" style={{marginTop: 10, opacity: 0.7}}>
                <strong>Fallback fix:</strong> {finding.remediation}
              </div>
            </div>
          )}

          {aiFix && (
            <div className="ai-fix-content">{aiFix}</div>
          )}

          {!aiFix && !loading && !error && (
            <div className="finding-remediation-text">{finding.remediation}</div>
          )}
        </div>
      )}
    </div>
  )
}
