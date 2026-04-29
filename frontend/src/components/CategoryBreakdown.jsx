import { useCountUp } from '../utils/useCountUp'

const CATEGORY_LABELS = {
  secrets: 'Secrets',
  code_vulnerabilities: 'Code Vulnerabilities',
  cicd: 'CI/CD Configuration',
  dependencies: 'Dependencies',
}

const CATEGORY_COLORS = {
  secrets: '#ef4444',
  code_vulnerabilities: '#f97316',
  cicd: '#eab308',
  dependencies: '#8b5cf6',
}

function CategoryBar({ cat, data, color, index }) {
  const count = useCountUp(data.count, 1200)

  return (
    <div className="category-bar-row" style={{ '--child-i': index }}>
      <div className="category-bar-label">{CATEGORY_LABELS[cat] || cat}</div>
      <div className="category-bar-track">
        <div
          className="category-bar-fill"
          style={{
            width: `${Math.min(data.score, 100)}%`,
            background: `linear-gradient(90deg, ${color}60, ${color})`,
          }}
        />
      </div>
      <div className="category-bar-count" style={{ color }}>{count}</div>
    </div>
  )
}

export default function CategoryBreakdown({ categoryScores }) {
  return (
    <div className="category-section">
      <div className="category-title">Category Breakdown</div>
      {Object.entries(categoryScores).map(([cat, data], i) => (
        <CategoryBar key={cat} cat={cat} data={data} color={CATEGORY_COLORS[cat] || '#3b82f6'} index={i} />
      ))}
    </div>
  )
}
