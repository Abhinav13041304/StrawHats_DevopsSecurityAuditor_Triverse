import { useState } from 'react'

export default function ScanInput({ onScan, error }) {
  const [url, setUrl] = useState('')
  const isValid = url.includes('github.com/')

  const handleSubmit = (e) => {
    e.preventDefault()
    if (url.trim() && isValid) onScan(url.trim())
  }

  return (
    <div className="scan-input-container">
      <div className="scan-card">
        <h2 className="scan-card-title">Scan a Repository</h2>
        <p className="scan-card-subtitle">
          Enter a public GitHub repository URL to run a comprehensive security audit across secrets, code, CI/CD, and dependencies.
        </p>
        <form onSubmit={handleSubmit}>
          <div className="scan-input-wrapper">
            <input
              type="text"
              className="scan-input"
              placeholder="https://github.com/owner/repo"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              autoFocus
              spellCheck={false}
            />
          </div>
          <button type="submit" className="btn-scan" disabled={!isValid}>
            Scan Repository
          </button>
        </form>
        {error && <div className="error-banner">⚠ {error}</div>}
      </div>
    </div>
  )
}
