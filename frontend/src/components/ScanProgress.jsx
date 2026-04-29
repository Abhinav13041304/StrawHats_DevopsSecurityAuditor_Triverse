import { useState, useEffect } from 'react'

const PHASES = [
  { icon: '📥', text: 'Cloning repository...' },
  { icon: '🔐', text: 'Scanning for exposed secrets...' },
  { icon: '🛡', text: 'Analyzing code vulnerabilities...' },
  { icon: '⚙️', text: 'Auditing CI/CD configurations...' },
  { icon: '📦', text: 'Checking dependency security...' },
  { icon: '📊', text: 'Calculating risk score...' },
]

export default function ScanProgress({ repoUrl }) {
  const [phase, setPhase] = useState(0)

  useEffect(() => {
    const interval = setInterval(() => setPhase((p) => (p + 1) % PHASES.length), 2200)
    return () => clearInterval(interval)
  }, [])

  const repoName = repoUrl.replace(/https?:\/\/github\.com\//, '')

  return (
    <div className="scan-progress">
      <div className="progress-card">
        <div className="progress-repo">{repoName}</div>
        <div className="progress-phase">
          {PHASES[phase].icon} {PHASES[phase].text}
        </div>
        <div className="progress-dots">
          {PHASES.map((_, i) => (
            <div key={i} className={`progress-dot ${i === phase ? 'active' : i < phase ? 'done' : ''}`} />
          ))}
        </div>
      </div>
    </div>
  )
}
