import RiskGauge from './RiskGauge'
import StatsBar from './StatsBar'
import CategoryBreakdown from './CategoryBreakdown'
import FindingsPanel from './FindingsPanel'

export default function Dashboard({ results }) {
  const { summary, risk_level } = results

  // Build summary text
  const summaryText = () => {
    const total = summary.total_findings
    const level = risk_level.toLowerCase()
    if (total === 0) return 'No vulnerabilities detected. This repository appears clean.'
    return (
      <>
        SecureShip identified <strong>{total} security findings</strong> in{' '}
        <strong>{results.scan_duration_seconds}s</strong> across 4 audit categories.{' '}
        {summary.critical > 0 && (
          <span className="highlight">{summary.critical} critical issues require immediate attention.</span>
        )}
      </>
    )
  }

  return (
    <div className="dashboard">
      {/* Summary Banner */}
      <div className="scan-summary-banner">
        <div className="scan-summary-text">{summaryText()}</div>
      </div>

      {/* Meta info */}
      <div className="dashboard-meta">
        <div className="meta-item">
          Repository: <span>{results.repo_name}</span>
        </div>
        <div className="meta-item">
          Duration: <span>{results.scan_duration_seconds}s</span>
        </div>
        <div className="meta-item">
          Scan ID: <span>{results.scan_id.slice(0, 8)}</span>
        </div>
      </div>

      {/* Risk gauge + Stats */}
      <div className="dashboard-grid">
        <RiskGauge score={results.risk_score} level={results.risk_level} />
        <StatsBar summary={results.summary} />
      </div>

      <CategoryBreakdown categoryScores={results.category_scores} />
      <FindingsPanel findings={results.findings} />
    </div>
  )
}
