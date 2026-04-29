import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Update index.css with missing variables and classes
INDEX_CSS_PATH = os.path.join(FRONTEND_DIR, "src", "index.css")
with open(INDEX_CSS_PATH, "r") as f:
    css_content = f.read()

# Add missing CSS variables
if "--severity-critical:" not in css_content:
    root_vars = """
  --text-primary: #0a0a0a;
  --text-secondary: rgba(0,0,0,0.6);
  --text-muted: rgba(0,0,0,0.4);
  --border: rgba(0,0,0,0.1);
  --severity-critical: #c41a1a;
  --severity-high: #d97706;
  --severity-medium: #ca8a04;
  --severity-low: #16a34a;
  --severity-critical-soft: rgba(196,26,26,0.1);
  --severity-high-soft: rgba(217,119,6,0.1);
  --severity-medium-soft: rgba(202,138,4,0.1);
  --severity-low-soft: rgba(22,163,74,0.1);
  --font-ui: 'Inter', sans-serif;
  --success: #16a34a;
"""
    css_content = css_content.replace(":root{", ":root{" + root_vars)

# Add missing component styles
missing_css = """
/* Dashboard Additional Styles */
.severity-badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: bold; text-transform: uppercase; }
.severity-badge.critical { background: var(--severity-critical-soft); color: var(--severity-critical); }
.severity-badge.high { background: var(--severity-high-soft); color: var(--severity-high); }
.severity-badge.medium { background: var(--severity-medium-soft); color: var(--severity-medium); }
.severity-badge.low { background: var(--severity-low-soft); color: var(--severity-low); }

.finding-card { border: 1px solid var(--border); border-left-width: 4px; padding: 16px; margin-bottom: 12px; background: rgba(255,255,255,0.6); border-radius: 6px; }
.finding-card.critical { border-left-color: var(--severity-critical); }
.finding-card.high { border-left-color: var(--severity-high); }
.finding-card.medium { border-left-color: var(--severity-medium); }
.finding-card.low { border-left-color: var(--severity-low); }

.finding-top { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.finding-title { font-weight: bold; font-size: 12px; }
.cwe-badge { font-size: 10px; background: rgba(0,0,0,0.05); padding: 2px 4px; border-radius: 4px; }
.finding-location { font-family: var(--mono); font-size: 11px; color: var(--text-secondary); margin-bottom: 8px; }
.finding-snippet { background: #1e1e1e; color: #d4d4d4; padding: 10px; border-radius: 4px; font-family: var(--mono); font-size: 11px; overflow-x: auto; margin-bottom: 8px; }
.finding-description { font-size: 11px; color: var(--text-secondary); margin-bottom: 12px; }
.btn-show-fix { background: none; border: 1px solid var(--border); padding: 4px 12px; font-size: 10px; cursor: pointer; border-radius: 4px; }
.btn-show-fix:hover { background: rgba(0,0,0,0.05); }
.finding-remediation { background: rgba(22,163,74,0.05); border-left: 3px solid var(--success); padding: 12px; margin-top: 12px; }
.finding-remediation-label { font-size: 10px; font-weight: bold; color: var(--success); margin-bottom: 4px; text-transform: uppercase; }
.finding-remediation-text { font-size: 11px; color: var(--text-secondary); }

.findings-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.findings-count-badge { background: rgba(0,0,0,0.1); padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; margin-left: 8px; }
.findings-filters { display: flex; gap: 8px; margin-bottom: 16px; flex-wrap: wrap; }
.filter-btn { background: rgba(0,0,0,0.05); border: none; padding: 6px 12px; border-radius: 16px; font-size: 10px; font-weight: bold; cursor: pointer; color: var(--text-secondary); }
.filter-btn.active { background: rgba(0,0,0,0.8); color: white; }
.findings-search { width: 100%; padding: 10px 16px; border: 1px solid var(--border); border-radius: 6px; font-size: 12px; margin-bottom: 16px; background: rgba(255,255,255,0.5); }
.no-findings { text-align: center; padding: 32px; color: var(--text-muted); font-size: 12px; }

.category-bar-row { display: flex; align-items: center; gap: 12px; margin-bottom: 12px; }
.category-bar-label { width: 120px; font-size: 11px; font-weight: bold; color: var(--text-secondary); }
.category-bar-track { flex: 1; height: 8px; background: rgba(0,0,0,0.05); border-radius: 4px; overflow: hidden; }
.category-bar-fill { height: 100%; border-radius: 4px; transition: width 1s ease; }
.category-bar-count { width: 30px; text-align: right; font-size: 11px; font-weight: bold; }

.owasp-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }
.owasp-item { display: flex; flex-direction: column; padding: 12px; border: 1px solid var(--border); border-radius: 6px; background: rgba(255,255,255,0.5); }
.owasp-status { font-size: 16px; margin-bottom: 4px; }
.owasp-id { font-size: 10px; font-weight: bold; color: var(--text-muted); }
.owasp-name { font-size: 11px; font-weight: bold; margin: 4px 0; }
.owasp-count { font-size: 10px; color: var(--text-secondary); }

.compliance-frameworks { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.compliance-framework { padding: 16px; border: 1px solid var(--border); border-radius: 6px; background: rgba(255,255,255,0.5); }
.compliance-framework-name { font-size: 14px; font-weight: bold; margin-bottom: 8px; }
.compliance-framework-score { font-size: 24px; font-family: var(--anton); font-weight: bold; margin-bottom: 8px; }
.compliance-framework-bar { height: 6px; background: rgba(0,0,0,0.05); border-radius: 3px; margin-bottom: 16px; overflow: hidden; }
.compliance-framework-fill { height: 100%; border-radius: 3px; }
.compliance-ctrl { display: flex; align-items: center; gap: 8px; font-size: 11px; padding: 6px 0; border-top: 1px solid rgba(0,0,0,0.05); }
.compliance-ctrl-status { font-size: 12px; }
.compliance-ctrl-id { font-weight: bold; color: var(--text-secondary); width: 40px; }

.file-tree { display: flex; flex-direction: column; gap: 4px; }
.file-item { display: flex; align-items: center; gap: 8px; padding: 8px; border-radius: 4px; cursor: pointer; transition: background 0.2s; }
.file-item:hover { background: rgba(0,0,0,0.05); }
.file-item-icon { font-size: 14px; }
.file-item-name { flex: 1; font-family: var(--mono); font-size: 11px; }
.file-item-badges { display: flex; gap: 4px; }
.file-badge { font-size: 9px; padding: 2px 4px; border-radius: 4px; font-weight: bold; }

.attack-chains-section { padding: 20px; background: rgba(255,255,255,0.5); border: 1px solid var(--border); border-radius: 8px; }
.chains-grid { display: flex; flex-direction: column; gap: 16px; margin-top: 16px; }
.chain-card { padding: 16px; border: 1px solid var(--border); border-radius: 6px; background: white; border-left-width: 4px; }
.chain-card.critical { border-left-color: var(--severity-critical); }
.chain-card.high { border-left-color: var(--severity-high); }
.chain-card.medium { border-left-color: var(--severity-medium); }
.chain-card.low { border-left-color: var(--severity-low); }
.chain-header { display: flex; gap: 12px; align-items: flex-start; margin-bottom: 12px; }
.chain-icon { font-size: 24px; }
.chain-title { font-size: 14px; font-weight: bold; margin-top: 4px; }
.chain-description { font-size: 11px; color: var(--text-secondary); margin-bottom: 12px; }
.chain-impact { font-size: 11px; margin-bottom: 12px; padding: 8px; background: rgba(196,26,26,0.05); border-radius: 4px; }
.chain-steps-title { font-size: 11px; font-weight: bold; margin-bottom: 8px; }
.chain-steps-list { margin-left: 20px; font-size: 11px; color: var(--text-secondary); }
.chain-steps-list li { margin-bottom: 4px; }
.chain-evidence { margin-top: 16px; padding-top: 16px; border-top: 1px solid rgba(0,0,0,0.05); }
.evidence-title { font-size: 10px; font-weight: bold; margin-bottom: 8px; }
.evidence-files { display: flex; flex-wrap: wrap; gap: 8px; }
.evidence-file { font-size: 10px; font-family: var(--mono); background: rgba(0,0,0,0.05); padding: 4px 8px; border-radius: 4px; }
.evidence-more { font-size: 10px; color: var(--text-muted); padding: 4px; }

.breach-cost-section { padding: 20px; background: rgba(255,255,255,0.5); border: 1px solid var(--border); border-radius: 8px; }
.breach-cost-header { margin-bottom: 20px; }
.breach-title-wrap { display: flex; align-items: center; gap: 12px; }
.methodology-badge { font-size: 9px; background: rgba(0,0,0,0.05); padding: 2px 6px; border-radius: 10px; color: var(--text-muted); text-transform: uppercase; }
.breach-cost-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }
.cost-card { padding: 20px; border-radius: 8px; text-align: center; }
.cost-card.primary { background: rgba(196,26,26,0.05); border: 1px solid rgba(196,26,26,0.2); }
.cost-card.secondary { background: rgba(0,0,0,0.02); border: 1px solid var(--border); }
.cost-label { font-size: 11px; font-weight: bold; text-transform: uppercase; color: var(--text-secondary); margin-bottom: 12px; }
.cost-value { font-size: 32px; font-family: var(--anton); color: var(--severity-critical); }
.cost-value.single { color: var(--text-primary); }
.cost-separator { margin: 0 8px; color: var(--text-muted); font-size: 24px; }
.cost-subtext { font-size: 10px; color: var(--text-muted); margin-top: 8px; }
.risk-factors { margin-top: 20px; }
.risk-factors-title { font-size: 11px; font-weight: bold; margin-bottom: 8px; }
.risk-factors-list { margin-left: 20px; font-size: 11px; color: var(--text-secondary); }
.risk-factors-list li { margin-bottom: 4px; }

.priority-queue-section { padding: 20px; background: rgba(255,255,255,0.5); border: 1px solid var(--border); border-radius: 8px; }
.priority-list { display: flex; flex-direction: column; gap: 12px; margin-top: 16px; }
.priority-card { display: flex; gap: 16px; padding: 16px; background: white; border: 1px solid var(--border); border-radius: 6px; border-left-width: 4px; }
.priority-card.critical { border-left-color: var(--severity-critical); }
.priority-card.high { border-left-color: var(--severity-high); }
.priority-card.medium { border-left-color: var(--severity-medium); }
.priority-card.low { border-left-color: var(--severity-low); }
.priority-rank { font-size: 24px; font-family: var(--anton); color: var(--text-muted); min-width: 40px; }
.priority-content { flex: 1; }
.priority-top { display: flex; align-items: center; gap: 8px; margin-bottom: 8px; }
.priority-title { font-size: 13px; font-weight: bold; }
.priority-badge { font-size: 9px; background: rgba(0,0,0,0.05); padding: 2px 6px; border-radius: 10px; font-weight: bold; }
.priority-impact { font-size: 11px; color: var(--text-secondary); margin-bottom: 12px; }
.priority-meta { display: flex; gap: 24px; margin-bottom: 12px; font-size: 11px; }
.meta-block { display: flex; gap: 6px; }
.meta-label { font-weight: bold; color: var(--text-muted); }
.priority-files { font-size: 11px; }
.file-list { display: flex; gap: 6px; align-items: center; margin-left: 6px; }
.file-name { font-family: var(--mono); background: rgba(0,0,0,0.05); padding: 2px 6px; border-radius: 4px; font-size: 10px; }
.file-more { color: var(--text-muted); font-size: 10px; }
.priority-score-wrap { text-align: right; min-width: 80px; }
.priority-score-label { font-size: 10px; font-weight: bold; color: var(--text-muted); text-transform: uppercase; margin-bottom: 4px; }
.priority-score { font-size: 24px; font-family: var(--anton); color: var(--severity-critical); }

.donut-section { display: flex; align-items: center; gap: 40px; padding: 20px; border: 1px solid var(--border); border-radius: 8px; background: rgba(255,255,255,0.5); }
.donut-section-title { font-size: 11px; font-weight: bold; text-transform: uppercase; color: var(--text-muted); margin-bottom: 16px; letter-spacing: 1px; }
.donut-svg { width: 140px; height: 140px; overflow: visible; }
.donut-legend { display: flex; flex-direction: column; gap: 12px; }
.donut-legend-item { display: flex; align-items: center; gap: 12px; font-size: 11px; font-weight: bold; }
.donut-legend-dot { width: 12px; height: 12px; border-radius: 50%; }
.donut-legend-count { margin-left: auto; font-family: var(--mono); }

.scan-progress-container { width: 100vw; height: 100vh; position: fixed; top: 0; left: 0; display: flex; align-items: center; justify-content: center; z-index: 50; }
.scan-progress-hud { position: relative; z-index: 10; background: rgba(237,235,227,0.9); backdrop-filter: blur(8px); padding: 30px 40px; border: 1px solid var(--border); border-radius: 8px; text-align: center; width: 400px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
.hud-title { font-family: var(--display); font-size: 24px; color: var(--red); letter-spacing: 1px; margin-bottom: 8px; }
.hud-repo { font-size: 12px; font-family: var(--mono); color: var(--text-secondary); margin-bottom: 24px; }
.hud-status { display: flex; align-items: center; justify-content: center; gap: 10px; font-size: 13px; font-weight: bold; margin-bottom: 20px; }
.hud-icon { font-size: 18px; }
.hud-bar-container { width: 100%; height: 4px; background: rgba(0,0,0,0.1); border-radius: 2px; overflow: hidden; }
.hud-bar-fill { height: 100%; background: var(--red); transition: width 0.5s ease; }
.pulse-ring { position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); width: 100vw; height: 100vh; background: radial-gradient(circle, rgba(196,26,26,0.05) 0%, transparent 60%); z-index: 1; pointer-events: none; }
"""

if ".severity-badge" not in css_content:
    css_content += missing_css

with open(INDEX_CSS_PATH, "w") as f:
    f.write(css_content)

# 2. Update App.jsx for 3-stage flow
APP_JSX_PATH = os.path.join(FRONTEND_DIR, "src", "App.jsx")
app_jsx_content = """import { useState, useRef } from 'react';
import { scanRepository } from './utils/api';
import Dashboard from './components/Dashboard';
import ScanProgress from './components/ScanProgress';
import { disintegrate } from './utils/disintegrate';
import Header from './components/Header';

export default function App() {
  const [scanState, setScanState] = useState('idle'); // idle, scanning, results, error
  const [scanResults, setScanResults] = useState(null);
  const [error, setError] = useState(null);
  const [currentUrl, setCurrentUrl] = useState('');
  
  const mainRef = useRef(null);

  const handleScan = async (url) => {
    setCurrentUrl(url);
    setError(null);
    
    // Trigger Thanos snap effect
    if (mainRef.current) {
      try {
        await disintegrate(mainRef.current);
      } catch (err) {
        console.error('Failed to trigger shatter animation:', err);
      }
    }

    setScanState('scanning');
    
    try {
      const results = await scanRepository(url);
      setScanResults(results);
      // Brief delay to let user see "complete" state before transition
      setTimeout(() => setScanState('results'), 1000);
    } catch (e) {
      setError(e.message || 'Failed to scan repository.');
      setScanState('error');
      // Restore opacity if error
      if (mainRef.current) mainRef.current.style.opacity = '1';
    }
  };

  const handleNewScan = () => {
    setScanState('idle');
    setScanResults(null);
    setError(null);
    setCurrentUrl('');
    if (mainRef.current) mainRef.current.style.opacity = '1';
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
      {/* Header only shows top-right buttons during results state */}
      <Header 
        showNewScan={scanState === 'results'} 
        onNewScan={handleNewScan} 
        showDownload={scanState === 'results'} 
        onDownload={handleDownloadPdf} 
      />

      {(scanState === 'idle' || scanState === 'error') && (
        <main ref={mainRef}>
          <p className="tagline">
            Don't ship vulnerabilities. <span className="accent">Ship with SecureShip.</span>
          </p>
          
          <div id="title-wrap">
            <span id="title-text">
              {'SECURESHIP'.split('').map((ch, i) => <span key={i} className="letter">{ch}</span>)}
            </span>
          </div>

          <div className="scan-area">
            <form onSubmit={handleSubmit} style={{ display: 'flex', width: '100%' }}>
              <div className="scan-input-wrap">
                <span className="scan-prompt">$</span>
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
        <div id="result-panel" className="show" style={{ background: 'transparent', pointerEvents: 'auto', position: 'relative', marginTop: '80px' }}>
          <div className="result-card" style={{ width: 'min(1200px, 95vw)', border: 'none', boxShadow: 'none', background: 'transparent' }}>
            <Dashboard results={scanResults} />
          </div>
        </div>
      )}
    </>
  );
}
"""
with open(APP_JSX_PATH, "w") as f:
    f.write(app_jsx_content)

# 3. Update ScanProgress.jsx with Diamond sphere animation
SCAN_PROGRESS_PATH = os.path.join(FRONTEND_DIR, "src", "components", "ScanProgress.jsx")
scan_progress_content = """import { useState, useEffect, useRef } from 'react'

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
  const canvasRef = useRef(null)

  useEffect(() => {
    const interval = setInterval(() => setPhase((p) => (p + 1) % PHASES.length), 2200)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    let animationFrameId;
    
    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', resize);
    resize();

    // Diamond / Icosahedron
    const phi = (1 + Math.sqrt(5)) / 2;
    const rawV = [
      [-1,phi,0],[1,phi,0],[-1,-phi,0],[1,-phi,0],
      [0,-1,phi],[0,1,phi],[0,-1,-phi],[0,1,-phi],
      [phi,0,-1],[phi,0,1],[-phi,0,-1],[-phi,0,1]
    ];
    const NL = Math.sqrt(1 + phi * phi);
    const IV = rawV.map(v => v.map(c => c / NL));
    const EL = 2 / NL;

    const IE = [];
    for (let i = 0; i < 12; i++)
      for (let j = i+1; j < 12; j++) {
        const d = Math.sqrt(IV[i].reduce((s,_,k)=>s+(IV[i][k]-IV[j][k])**2,0));
        if (Math.abs(d - EL) < 0.008) IE.push([i,j]);
      }
      
    const particles = Array.from({length: 100}, () => ({
      angle: Math.random() * Math.PI * 2,
      radius: 100 + Math.random() * 200,
      speed: 0.01 + Math.random() * 0.02,
      size: Math.random() * 2 + 1,
      yOffset: (Math.random() - 0.5) * 100
    }));

    let rotX = 0, rotY = 0, rotZ = 0;

    function rotPt([x,y,z],rx,ry,rz){
      let y1=y*Math.cos(rx)-z*Math.sin(rx),z1=y*Math.sin(rx)+z*Math.cos(rx);y=y1;z=z1;
      let x1=x*Math.cos(ry)+z*Math.sin(ry),z2=-x*Math.sin(ry)+z*Math.cos(ry);x=x1;z=z2;
      let x2=x*Math.cos(rz)-y*Math.sin(rz),y2=x*Math.sin(rz)+y*Math.cos(rz);
      return [x2,y2,z];
    }
    function proj([x,y,z],cx,cy,sc){
      const d=z+3; const p=3/d;
      return [cx+x*sc*p, cy+y*sc*p, z];
    }

    const loop = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const cx = canvas.width / 2;
      const cy = canvas.height / 2;
      
      rotY += 0.01;
      rotX += 0.005;
      
      const sc = Math.min(canvas.width, canvas.height) * 0.2;

      const pj = IV.map(v => {
        const r = rotPt(v, rotX, rotY, rotZ);
        return proj(r, cx, cy, sc);
      });

      // Draw Diamond
      for(const [i,j] of IE){
        const a=pj[i],b=pj[j];
        ctx.beginPath();
        ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);
        ctx.strokeStyle=`rgba(196,26,26,0.3)`;
        ctx.lineWidth = 1;
        ctx.stroke();
      }
      
      for(const v of pj){
        const sz = Math.max(1, (v[2]+1)*3);
        ctx.beginPath();
        ctx.arc(v[0],v[1],sz,0,Math.PI*2);
        ctx.fillStyle=`rgba(196,26,26,0.8)`;
        ctx.fill();
      }
      
      // Draw Particles
      particles.forEach(p => {
        p.angle += p.speed;
        const px = cx + Math.cos(p.angle) * p.radius;
        const py = cy + Math.sin(p.angle) * p.radius * 0.3 + p.yOffset;
        
        ctx.beginPath();
        ctx.arc(px, py, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(196,26,26,${Math.max(0.1, Math.sin(p.angle))})`;
        ctx.fill();
      });

      animationFrameId = requestAnimationFrame(loop);
    };
    
    loop();
    
    return () => {
      window.removeEventListener('resize', resize);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  const repoName = repoUrl.replace(/https?:\\/\\/github\\.com\\//, '')

  return (
    <div className="scan-progress-container">
      <canvas ref={canvasRef} style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', zIndex: 0 }} />
      <div className="pulse-ring"></div>
      <div className="scan-progress-hud">
        <h2 className="hud-title">Securing Data Core</h2>
        <div className="hud-repo">{repoName}</div>
        <div className="hud-status">
           <span className="hud-icon">{PHASES[phase].icon}</span>
           <span className="hud-text">{PHASES[phase].text}</span>
        </div>
        <div className="hud-bar-container">
           <div className="hud-bar-fill" style={{ width: `${((phase + 1) / PHASES.length) * 100}%` }}></div>
        </div>
      </div>
    </div>
  )
}
"""
with open(SCAN_PROGRESS_PATH, "w") as f:
    f.write(scan_progress_content)

# 4. Update Header.jsx styling and behavior
HEADER_JSX_PATH = os.path.join(FRONTEND_DIR, "src", "components", "Header.jsx")
header_jsx_content = """export default function Header({ showNewScan, onNewScan, showDownload, onDownload }) {
  return (
    <nav style={{ position: 'fixed', top: 0, left: 0, right: 0, zIndex: 100 }}>
      <div className="nav-logo">
        <div className="nav-logo-icon">!</div>
        SecureShip
      </div>
      <div className="nav-links" style={{ display: 'flex', gap: '15px' }}>
        {showDownload && (
          <button onClick={onDownload} className="header-btn" style={{ background: 'none', border: '1px solid rgba(0,0,0,0.2)', padding: '4px 12px', fontSize: '10px', fontFamily: 'var(--mono)', textTransform: 'uppercase', color: '#0a0a0a', cursor: 'pointer' }}>[↓] Download PDF</button>
        )}
        {showNewScan && (
          <button onClick={onNewScan} className="header-btn" style={{ background: 'none', border: '1px solid rgba(0,0,0,0.2)', padding: '4px 12px', fontSize: '10px', fontFamily: 'var(--mono)', textTransform: 'uppercase', color: '#0a0a0a', cursor: 'pointer' }}>[↺] New Scan</button>
        )}
      </div>
      <div className="nav-year">[2026]</div>
    </nav>
  )
}
"""
with open(HEADER_JSX_PATH, "w") as f:
    f.write(header_jsx_content)

