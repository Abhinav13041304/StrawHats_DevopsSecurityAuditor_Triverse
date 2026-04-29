export default function CompliancePanel({ compliance }) {
  const frameworks = [
    { key: 'soc2', name: 'SOC 2', data: compliance.soc2 },
    { key: 'iso27001', name: 'ISO 27001', data: compliance.iso27001 },
  ]

  return (
    <div className="compliance-section">
      <div className="compliance-title">Compliance Framework Mapping</div>
      <div className="compliance-frameworks">
        {frameworks.map((fw, i) => (
          <div key={fw.key} className="compliance-framework" style={{ '--child-i': i }}>
            <div className="compliance-framework-name">{fw.name}</div>
            <div className="compliance-framework-score" style={{
              color: fw.data.score >= 80 ? 'var(--severity-low)' : fw.data.score >= 50 ? 'var(--severity-medium)' : 'var(--severity-critical)'
            }}>
              {fw.data.score}%
            </div>
            <div className="compliance-framework-bar">
              <div className="compliance-framework-fill" style={{
                width: `${fw.data.score}%`,
                background: fw.data.score >= 80 ? 'var(--severity-low)' : fw.data.score >= 50 ? 'var(--severity-medium)' : 'var(--severity-critical)'
              }} />
            </div>
            <div className="compliance-controls">
              {Object.entries(fw.data.controls).map(([id, ctrl], ci) => (
                <div key={id} className="compliance-ctrl" style={{ '--child-i': ci }}>
                  <span className="compliance-ctrl-status">{ctrl.status === 'pass' ? '✅' : '❌'}</span>
                  <span className="compliance-ctrl-id">{id}</span>
                  <span>{ctrl.name}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
