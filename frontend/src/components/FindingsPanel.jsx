import { useState } from 'react'
import FindingCard from './FindingCard'

const SEVERITY_ORDER = { CRITICAL: 0, HIGH: 1, MEDIUM: 2, LOW: 3 }

export default function FindingsPanel({ findings }) {
  const [filterSeverity, setFilterSeverity] = useState('ALL')
  const [filterCategory, setFilterCategory] = useState('ALL')
  const [searchQuery, setSearchQuery] = useState('')

  const filtered = findings
    .filter((f) => filterSeverity === 'ALL' || f.severity === filterSeverity)
    .filter((f) => filterCategory === 'ALL' || f.category === filterCategory)
    .filter((f) => {
      if (!searchQuery) return true
      const q = searchQuery.toLowerCase()
      return (
        f.title.toLowerCase().includes(q) ||
        f.file_path.toLowerCase().includes(q) ||
        (f.description || '').toLowerCase().includes(q)
      )
    })
    .sort((a, b) => (SEVERITY_ORDER[a.severity] ?? 9) - (SEVERITY_ORDER[b.severity] ?? 9))

  return (
    <div className="findings-section">
      <div className="findings-header">
        <div>
          <span className="findings-title">Security Findings</span>
          <span className="findings-count-badge">{filtered.length}</span>
        </div>
      </div>

      <div className="findings-filters">
        {['ALL', 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].map((sev) => (
          <button
            key={sev}
            className={`filter-btn ${sev.toLowerCase()} ${filterSeverity === sev ? 'active' : ''}`}
            onClick={() => setFilterSeverity(sev)}
          >
            {sev}
          </button>
        ))}
        <select
          value={filterCategory}
          onChange={(e) => setFilterCategory(e.target.value)}
          style={{
            padding: '5px 12px',
            borderRadius: '20px',
            border: '1px solid rgba(0,0,0,0.15)',
            background: 'transparent',
            color: 'var(--fg)',
            fontFamily: 'var(--mono)',
            fontSize: '0.75rem',
            fontWeight: 600,
            cursor: 'pointer',
            outline: 'none',
          }}
        >
          <option value="ALL">All Categories</option>
          <option value="secrets">Secrets</option>
          <option value="code_vulnerabilities">Code Vulnerabilities</option>
          <option value="cicd">CI/CD</option>
          <option value="dependencies">Dependencies</option>
        </select>
      </div>

      <input
        type="text"
        className="findings-search"
        placeholder="Search findings by title, file, or description..."
        value={searchQuery}
        onChange={(e) => setSearchQuery(e.target.value)}
      />

      <div className="findings-list">
        {filtered.length === 0 ? (
          <div className="no-findings">No findings match your filters</div>
        ) : (
          filtered.map((finding, i) => (
            <FindingCard key={finding.id} finding={finding} index={i} />
          ))
        )}
      </div>
    </div>
  )
}
