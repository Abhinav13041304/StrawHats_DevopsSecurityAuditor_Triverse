import { useState, useRef, useEffect } from 'react';
import { scanRepository } from './utils/api';
import Dashboard from './components/Dashboard';
import ScanProgress from './components/ScanProgress';
import Header from './components/Header';
import BackgroundParticles from './components/BackgroundParticles';

export default function App() {
  const [scanState, setScanState] = useState('idle'); // idle, scanning, results, error
  const [scanResults, setScanResults] = useState(null);
  const [error, setError] = useState(null);
  const [currentUrl, setCurrentUrl] = useState('');
  
  const mainRef = useRef(null);

  // After the assembleText animation finishes, clear the animation property
  // so that CSS hover transforms (tilt, rotate, scale) can take effect.
  useEffect(() => {
    if (scanState !== 'idle' && scanState !== 'error') return;
    const timer = setTimeout(() => {
      document.querySelectorAll('.letter').forEach(el => {
        el.style.animation = 'none';
        el.style.opacity = '1';
      });
    }, 2200);
    return () => clearTimeout(timer);
  }, [scanState]);

  const handleScan = async (url) => {
    setCurrentUrl(url);
    setError(null);
    
    // Pure CSS exit animation — transform+opacity+filter are GPU-composited
    // so this runs at native refresh rate (60/90/120Hz) with zero jank
    if (mainRef.current) {
      mainRef.current.classList.add('page-exit');
    }

    // Wait for exit animation to finish, then switch view
    await new Promise(r => setTimeout(r, 850));
    setScanState('scanning');
    
    try {
      const results = await scanRepository(url);
      setScanResults(results);
      setTimeout(() => setScanState('results'), 1000);
    } catch (e) {
      setError(e.message || 'Failed to scan repository.');
      setScanState('error');
    }
  };

  const handleNewScan = () => {
    setScanState('idle');
    setScanResults(null);
    setError(null);
    setCurrentUrl('');
    // Clear exit animation so landing page is visible again
    if (mainRef.current) {
      mainRef.current.classList.remove('page-exit');
      mainRef.current.style.opacity = '';
    }
  };

  const handleDownloadPdf = async () => {
    if (scanResults) {
      const { downloadReport } = await import('./utils/api');
      downloadReport(scanResults);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (currentUrl.trim().length > 0) {
      handleScan(currentUrl);
    }
  };

  return (
    <>
      <BackgroundParticles />
      {/* Hide nav on landing page, show on all other states */}
      {scanState !== 'idle' && (
        <Header 
          showNewScan={scanState === 'results'} 
          onNewScan={handleNewScan} 
          showDownload={scanState === 'results'} 
          onDownload={handleDownloadPdf}
          onLogoClick={handleNewScan}
        />
      )}

      {(scanState === 'idle' || scanState === 'error') && (
        <main ref={mainRef}>
          <p className="tagline animate-fly-in-left">
            Don't ship vulnerabilities. <span className="accent">Ship with SecureShip.</span>
          </p>
          
          <div id="title-wrap">
            <span id="title-text">
              {'SECURESHIP'.split('').map((ch, i) => <span key={i} className="letter">{ch}</span>)}
            </span>
          </div>

          <div className="scan-area animate-fly-in-bottom delay-3">
            <form onSubmit={handleSubmit} style={{ display: 'flex', width: '100%' }}>
              <div className="scan-input-wrap">
                <span className="scan-prompt">
                  <svg width="18" height="18" viewBox="0 0 16 16" fill="currentColor">
                    <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>
                  </svg>
                </span>
                <input 
                  type="text" 
                  placeholder="https://github.com/owner/repo" 
                  value={currentUrl}
                  onChange={e => setCurrentUrl(e.target.value)}
                  autoFocus
                />
              </div>
              <button type="submit" className="scan-btn" disabled={currentUrl.trim().length === 0}>SCAN NOW</button>
            </form>
          </div>
          {error && scanState === 'error' && (
            <div style={{ color: 'var(--red)', marginTop: 20, fontFamily: 'var(--mono)', fontSize: 12 }}>⚠ {error}</div>
          )}
        </main>
      )}

      {scanState === 'scanning' && (
        <ScanProgress repoUrl={currentUrl} />
      )}

      {scanState === 'results' && scanResults && (
        <div id="result-panel" className="show">
          <div className="result-card-inner">
            <Dashboard results={scanResults} />
          </div>
        </div>
      )}
    </>
  );
}
