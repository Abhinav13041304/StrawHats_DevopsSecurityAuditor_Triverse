export default function Header({ showNewScan, onNewScan }) {
  return (
    <header className="header">
      <div className="header-left">
        <div className="header-logo">🛡️</div>
        <div>
          <div className="header-title">SecureShip</div>
          <div className="header-subtitle">DevSecOps Security Auditor</div>
        </div>
      </div>
      {showNewScan && (
        <button className="btn-new-scan" onClick={onNewScan}>
          ← New Scan
        </button>
      )}
    </header>
  )
}
