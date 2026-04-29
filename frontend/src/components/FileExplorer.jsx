import { useMemo, useState } from 'react'

export default function FileExplorer({ findings }) {
  const [selectedFile, setSelectedFile] = useState(null)

  const fileMap = useMemo(() => {
    const map = {}
    findings.forEach(f => {
      const path = f.file_path || 'unknown'
      if (!map[path]) map[path] = { critical: 0, high: 0, medium: 0, low: 0, findings: [] }
      map[path][f.severity.toLowerCase()] = (map[path][f.severity.toLowerCase()] || 0) + 1
      map[path].findings.push(f)
    })
    return Object.entries(map).sort((a, b) => {
      const sa = a[1].critical * 4 + a[1].high * 3 + a[1].medium * 2 + a[1].low
      const sb = b[1].critical * 4 + b[1].high * 3 + b[1].medium * 2 + b[1].low
      return sb - sa
    })
  }, [findings])

  return (
    <div className="file-explorer-section">
      <div className="file-explorer-title">
        File Vulnerability Map — {fileMap.length} files affected
      </div>
      <div className="file-tree">
        {fileMap.map(([path, data], i) => (
          <div key={path}>
            <div className="file-item" onClick={() => setSelectedFile(selectedFile === path ? null : path)} style={{ '--child-i': i }}>
              <span className="file-item-icon">{selectedFile === path ? '📂' : '📄'}</span>
              <span className="file-item-name">{path}</span>
              <div className="file-item-badges">
                {data.critical > 0 && <span className="file-badge" style={{ background: 'var(--severity-critical-soft)', color: 'var(--severity-critical)' }}>{data.critical}C</span>}
                {data.high > 0 && <span className="file-badge" style={{ background: 'var(--severity-high-soft)', color: 'var(--severity-high)' }}>{data.high}H</span>}
                {data.medium > 0 && <span className="file-badge" style={{ background: 'var(--severity-medium-soft)', color: 'var(--severity-medium)' }}>{data.medium}M</span>}
                {data.low > 0 && <span className="file-badge" style={{ background: 'var(--severity-low-soft)', color: 'var(--severity-low)' }}>{data.low}L</span>}
              </div>
            </div>
            {selectedFile === path && (
              <div style={{ paddingLeft: 36, paddingBottom: 8 }}>
                {data.findings.map(f => (
                  <div key={f.id} style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', padding: '4px 0', borderBottom: '1px solid var(--border)' }}>
                    <span className={`severity-badge ${f.severity.toLowerCase()}`} style={{ marginRight: 8 }}>{f.severity}</span>
                    {f.title} {f.line_number > 0 && <span style={{ color: 'var(--text-muted)' }}>:L{f.line_number}</span>}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
