import { useState } from 'react'

export default function AttackChains({ chains }) {
  if (!chains || chains.length === 0) {
    return (
      <div className="attack-chains-section empty">
        <div className="empty-state">
          <div className="empty-icon">🛡️</div>
          <h3>No Attack Chains Detected</h3>
          <p>The current findings don't form any recognizable attack patterns.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="attack-chains-section">
      <div className="section-header">
        <h3 className="section-title">Attack Chain Analysis</h3>
        <p className="section-subtitle">How attackers could chain these findings together to compromise the system.</p>
      </div>
      
      <div className="chains-grid">
        {chains.map((chain, idx) => (
          <div key={idx} className={`chain-card ${chain.severity.toLowerCase()}`} style={{ '--child-i': idx }}>
            <div className="chain-header">
              <div className="chain-icon">{chain.icon}</div>
              <div className="chain-title-wrap">
                <span className={`severity-badge ${chain.severity.toLowerCase()}`}>{chain.severity}</span>
                <h4 className="chain-title">{chain.name}</h4>
              </div>
            </div>
            
            <p className="chain-description">{chain.description}</p>
            
            <div className="chain-impact">
              <strong>Impact:</strong> {chain.impact}
            </div>
            
            <div className="chain-steps">
              <div className="chain-steps-title">Attack Path:</div>
              <ol className="chain-steps-list">
                {chain.attack_steps.map((step, i) => (
                  <li key={i}>{step}</li>
                ))}
              </ol>
            </div>
            
            {chain.evidence_files && chain.evidence_files.length > 0 && (
              <div className="chain-evidence">
                <div className="evidence-title">Evidence ({chain.evidence_count} related findings):</div>
                <div className="evidence-files">
                  {chain.evidence_files.map((file, i) => (
                    <span key={i} className="evidence-file">📄 {file.split('/').pop()}</span>
                  ))}
                  {chain.evidence_count > chain.evidence_files.length && (
                    <span className="evidence-more">+{chain.evidence_count - chain.evidence_files.length} more</span>
                  )}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
