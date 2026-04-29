export default function Header({ showNewScan, onNewScan, showDownload, onDownload, onLogoClick }) {
  return (
    <nav className="main-nav">
      <div className="nav-logo" onClick={onLogoClick}>
        <svg className="nav-logo-svg" viewBox="0 0 32 32" width="30" height="30" fill="none">
          <path d="M16 2L4 7v8c0 8.5 5.1 14.3 12 16 6.9-1.7 12-7.5 12-16V7L16 2z" fill="#c41a1a" opacity="0.9"/>
          <path d="M16 2L4 7v8c0 8.5 5.1 14.3 12 16V2z" fill="#c41a1a"/>
          <rect x="11" y="14" width="10" height="8" rx="1.5" fill="#fff" opacity="0.95"/>
          <path d="M13 14v-3a3 3 0 0 1 6 0v3" stroke="#fff" strokeWidth="2" fill="none" strokeLinecap="round"/>
          <circle cx="16" cy="17.5" r="1.2" fill="#c41a1a"/>
          <rect x="15.4" y="18" width="1.2" height="2" rx="0.5" fill="#c41a1a"/>
        </svg>
        <span className="nav-logo-text">SecureShip</span>
      </div>

      <div className="nav-actions">
        {showDownload && (
          <button onClick={onDownload} className="nav-btn nav-btn-outline">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
              <path d="M8 2v8M4 7l4 4 4-4M2 12v2h12v-2"/>
            </svg>
            Download PDF
          </button>
        )}
        {showNewScan && (
          <button onClick={onNewScan} className="nav-btn nav-btn-primary">
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round">
              <path d="M2 8a6 6 0 0 1 10.5-4M14 8a6 6 0 0 1-10.5 4"/>
              <path d="M12 1v4h-4M4 15v-4h4"/>
            </svg>
            New Scan
          </button>
        )}
      </div>
    </nav>
  )
}
