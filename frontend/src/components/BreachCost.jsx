import { useCountUp } from '../utils/useCountUp'

export default function BreachCost({ costData }) {
  if (!costData) return null

  // Format currency
  const formatMoney = (val) => {
    if (val >= 1000000) return `$${(val / 1000000).toFixed(1)}M`
    if (val >= 1000) return `$${(val / 1000).toFixed(0)}K`
    return `$${val}`
  }

  return (
    <div className="breach-cost-section">
      <div className="breach-cost-header">
        <div className="breach-title-wrap">
          <h3 className="section-title">Estimated Breach Cost</h3>
          <span className="methodology-badge">Powered by IBM Data Breach Report 2024</span>
        </div>
        <p className="section-subtitle">Potential financial impact if these vulnerabilities are exploited.</p>
      </div>

      <div className="breach-cost-grid">
        <div className="cost-card primary">
          <div className="cost-label">Estimated Impact Range</div>
          <div className="cost-value">
            <span className="cost-number">{formatMoney(costData.estimated_min)}</span>
            <span className="cost-separator">—</span>
            <span className="cost-number">{formatMoney(costData.estimated_max)}</span>
          </div>
        </div>

        <div className="cost-card secondary">
          <div className="cost-label">Records at Risk</div>
          <div className="cost-value single">
            {costData.estimated_records_at_risk?.toLocaleString() || "0"}
          </div>
          <div className="cost-subtext">Estimated based on risk exposure</div>
        </div>
      </div>

      {costData.risk_factors && costData.risk_factors.length > 0 && (
        <div className="risk-factors">
          <div className="risk-factors-title">Key Risk Drivers:</div>
          <ul className="risk-factors-list">
            {costData.risk_factors.map((factor, i) => (
              <li key={i}>{factor}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}
