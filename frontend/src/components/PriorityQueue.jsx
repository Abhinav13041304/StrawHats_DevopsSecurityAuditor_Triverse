export default function PriorityQueue({ queue }) {
  if (!queue || queue.length === 0) return null

  const getEffortColor = (effort) => {
    switch (effort) {
      case 'LOW': return 'var(--success)'
      case 'MEDIUM': return 'var(--severity-medium)'
      case 'HIGH': return 'var(--severity-critical)'
      default: return 'var(--text-muted)'
    }
  }

  return (
    <div className="priority-queue-section">
      <div className="section-header">
        <h3 className="section-title">Remediation Priority Queue</h3>
        <p className="section-subtitle">What to fix first for maximum security improvement with minimal effort.</p>
      </div>

      <div className="priority-list">
        {queue.map((item, idx) => (
          <div key={idx} className={`priority-card ${item.severity.toLowerCase()}`} style={{ '--child-i': idx }}>
            <div className="priority-rank">#{item.rank}</div>
            
            <div className="priority-content">
              <div className="priority-top">
                <span className={`severity-badge ${item.severity.toLowerCase()}`}>{item.severity}</span>
                <h4 className="priority-title">{item.action}</h4>
                <div className="priority-badges">
                  <span className="priority-badge count">{item.finding_count} occurrences</span>
                </div>
              </div>
              
              <div className="priority-impact">{item.impact}</div>
              
              <div className="priority-meta">
                <div className="meta-block">
                  <span className="meta-label">Effort:</span>
                  <span className="meta-value" style={{ color: getEffortColor(item.effort) }}>
                    {item.effort} ({item.estimated_time})
                  </span>
                </div>
                <div className="meta-block">
                  <span className="meta-label">Action:</span>
                  <span className="meta-value">{item.effort_description}</span>
                </div>
              </div>

              {item.affected_files && item.affected_files.length > 0 && (
                <div className="priority-files">
                  <span className="meta-label">Top Files:</span>
                  <span className="file-list">
                    {item.affected_files.slice(0, 3).map((f, i) => (
                      <span key={i} className="file-name">{f.split('/').pop()}</span>
                    ))}
                    {item.affected_files.length > 3 && <span className="file-more">+{item.affected_files.length - 3}</span>}
                  </span>
                </div>
              )}
            </div>
            
            <div className="priority-score-wrap">
              <div className="priority-score-label">Priority Score</div>
              <div className="priority-score">{item.priority_score.toFixed(1)}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
