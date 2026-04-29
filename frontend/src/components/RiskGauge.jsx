import { useState, useEffect } from 'react'
import { useCountUp } from '../utils/useCountUp'

const LEVEL_COLORS = {
  CRITICAL: '#ef4444',
  HIGH: '#f97316',
  MEDIUM: '#eab308',
  LOW: '#22c55e',
}

export default function RiskGauge({ score, level }) {
  const [animatedScore, setAnimatedScore] = useState(0)
  const displayScore = useCountUp(score, 2000)
  const radius = 72
  const circumference = 2 * Math.PI * radius
  const color = LEVEL_COLORS[level] || '#3b82f6'

  useEffect(() => {
    const timer = setTimeout(() => setAnimatedScore(score), 150)
    return () => clearTimeout(timer)
  }, [score])

  const dashoffset = circumference - (animatedScore / 100) * circumference

  return (
    <div className="risk-gauge-card">
      <svg className="risk-gauge-svg" viewBox="0 0 160 160">
        <circle className="risk-gauge-bg" cx="80" cy="80" r={radius} fill="none" stroke="rgba(0,0,0,0.1)" strokeWidth="8" />
        <circle
          className="risk-gauge-fill"
          cx="80"
          cy="80"
          r={radius}
          fill="none"
          strokeWidth="8"
          strokeLinecap="square"
          style={{
            stroke: color,
            strokeDasharray: circumference,
            strokeDashoffset: dashoffset,
            filter: `drop-shadow(0 0 6px ${color}40)`,
            transition: 'stroke-dashoffset 2s cubic-bezier(0.16, 1, 0.3, 1)'
          }}
        />
      </svg>
      <div className="risk-gauge-center">
        <div className="risk-score-number" style={{ color }}>{displayScore}</div>
        <div className="risk-level-label" style={{ color }}>{level}</div>
      </div>
      <div className="risk-gauge-sublabel">Risk Score</div>
    </div>
  )
}
