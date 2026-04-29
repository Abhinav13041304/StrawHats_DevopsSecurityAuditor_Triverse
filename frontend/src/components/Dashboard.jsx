import { useState } from 'react'
import RiskGauge from './RiskGauge'
import StatsBar from './StatsBar'
import SeverityDonut from './SeverityDonut'
import CategoryBreakdown from './CategoryBreakdown'
import OwaspGrid from './OwaspGrid'
import CompliancePanel from './CompliancePanel'
import FileExplorer from './FileExplorer'
import FindingsPanel from './FindingsPanel'
import AttackChains from './AttackChains'
import BreachCost from './BreachCost'
import PriorityQueue from './PriorityQueue'

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'threat_intel', label: 'Threat Intel' },
  { id: 'remediation', label: 'Remediation' },
  { id: 'owasp', label: 'OWASP Top 10' },
  { id: 'compliance', label: 'Compliance' },
  { id: 'files', label: 'File Explorer' },
  { id: 'findings', label: 'Findings' },
]

export default function Dashboard({ results }) {
  const [activeTab, setActiveTab] = useState('overview')
  const { summary } = results

  const summaryText = () => (
    <>
      SecureShip identified <strong>{summary.total_findings} security findings</strong> in{' '}
      <strong>{results.scan_duration_seconds}s</strong> across 5 audit categories.{' '}
      {summary.critical > 0 && (
        <span className="highlight">{summary.critical} critical issues require immediate attention.</span>
      )}
    </>
  )

  return (
    <div className="dashboard animate-slide-up">
      <div className="scan-summary-banner pop-in" style={{'--pop-i': 0}}>
        <div className="scan-summary-text">{summaryText()}</div>
      </div>

      <div className="dashboard-meta pop-in" style={{'--pop-i': 1}}>
        <div className="meta-item">Repository: <span>{results.repo_name}</span></div>
        <div className="meta-item">Duration: <span>{results.scan_duration_seconds}s</span></div>
        <div className="meta-item">Scan ID: <span>{results.scan_id.slice(0, 8)}</span></div>
        {results.scan_timestamp && <div className="meta-item">Time: <span>{new Date(results.scan_timestamp).toLocaleString()}</span></div>}
      </div>

      <div className="dashboard-tabs pop-in" style={{'--pop-i': 2}}>
        {TABS.map(tab => (
          <button key={tab.id} className={`dashboard-tab ${activeTab === tab.id ? 'active' : ''}`} onClick={() => setActiveTab(tab.id)}>
            {tab.label}
          </button>
        ))}
      </div>

      {/* key={activeTab} forces re-mount → animations replay on tab switch */}
      <div className="tab-content pop-in" style={{'--pop-i': 0}} key={activeTab}>
        {activeTab === 'overview' && (
          <>
            <div className="dashboard-grid">
              <div className="pop-in" style={{'--pop-i': 0}}>
                <RiskGauge score={results.risk_score} level={results.risk_level} />
              </div>
              <div className="pop-in" style={{'--pop-i': 1}}>
                <StatsBar summary={results.summary} />
              </div>
            </div>
            <div className="pop-in" style={{'--pop-i': 2}}>
              <SeverityDonut summary={results.summary} />
            </div>
            <div className="pop-in" style={{'--pop-i': 3}}>
              <CategoryBreakdown categoryScores={results.category_scores} />
            </div>
          </>
        )}

        {activeTab === 'threat_intel' && (
          <>
            {results.breach_cost && (
              <div className="pop-in" style={{'--pop-i': 0}}>
                <BreachCost costData={results.breach_cost} />
              </div>
            )}
            {results.attack_chains && (
              <div className="pop-in" style={{'--pop-i': 1}}>
                <AttackChains chains={results.attack_chains} />
              </div>
            )}
          </>
        )}
        
        {activeTab === 'remediation' && results.priority_queue && (
          <div className="pop-in" style={{'--pop-i': 0}}>
            <PriorityQueue queue={results.priority_queue} />
          </div>
        )}

        {activeTab === 'owasp' && results.owasp_top_10 && (
          <div className="pop-in" style={{'--pop-i': 0}}>
            <OwaspGrid owasp={results.owasp_top_10} />
          </div>
        )}
        {activeTab === 'compliance' && results.compliance && (
          <div className="pop-in" style={{'--pop-i': 0}}>
            <CompliancePanel compliance={results.compliance} />
          </div>
        )}
        {activeTab === 'files' && (
          <div className="pop-in" style={{'--pop-i': 0}}>
            <FileExplorer findings={results.findings} />
          </div>
        )}
        {activeTab === 'findings' && (
          <div className="pop-in" style={{'--pop-i': 0}}>
            <FindingsPanel findings={results.findings} />
          </div>
        )}
      </div>
    </div>
  )
}
