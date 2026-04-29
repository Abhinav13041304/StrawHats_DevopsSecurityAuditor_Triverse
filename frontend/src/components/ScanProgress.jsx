import { useState, useEffect, useRef } from 'react'

const PHASES = [
  { icon: '📥', text: 'Cloning repository...', pct: 10 },
  { icon: '🔐', text: 'Scanning for exposed secrets...', pct: 30 },
  { icon: '🛡', text: 'Analyzing code vulnerabilities...', pct: 50 },
  { icon: '⚙️', text: 'Auditing CI/CD configurations...', pct: 65 },
  { icon: '📦', text: 'Checking dependency security...', pct: 80 },
  { icon: '📊', text: 'Calculating risk score...', pct: 95 },
]

export default function ScanProgress({ repoUrl }) {
  const [phase, setPhase] = useState(0)
  const [elapsed, setElapsed] = useState(0)
  const canvasRef = useRef(null)

  useEffect(() => {
    const interval = setInterval(() => setPhase((p) => Math.min(p + 1, PHASES.length - 1)), 2200)
    return () => clearInterval(interval)
  }, [])

  // Elapsed time counter
  useEffect(() => {
    const interval = setInterval(() => setElapsed(e => e + 1), 1000)
    return () => clearInterval(interval)
  }, [])

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    
    let animationFrameId;
    let startTime = performance.now();
    
    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    window.addEventListener('resize', resize);
    resize();

    const cx = window.innerWidth / 2;
    const cy = window.innerHeight / 2;

    const particles = Array.from({length: 70}, () => ({
      x: cx + (Math.random() - 0.5) * 30,
      y: cy + (Math.random() - 0.5) * 30,
      vx: 0,
      vy: 0,
      size: Math.random() * 2 + 1,
      angle: Math.random() * Math.PI * 2,
      orbitRadius: Math.random() * 350 + 80,
      orbitSpeed: (Math.random() - 0.5) * 0.035
    }));

    let mx = -1000, my = -1000;
    const onMouseMove = (e) => { mx = e.clientX; my = e.clientY; };
    window.addEventListener('mousemove', onMouseMove);

    const loop = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const elapsedTime = (performance.now() - startTime) / 1000;
      const expansion = Math.min(elapsedTime / 1.5, 1);
      const easedExpansion = 1 - Math.pow(1 - expansion, 3);
      
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      
      const len = particles.length;
      for (let i = 0; i < len; i++) {
        const p = particles[i];
        p.angle += p.orbitSpeed;
        
        const currentRadius = p.orbitRadius * easedExpansion;
        const targetX = centerX + Math.cos(p.angle) * currentRadius;
        const targetY = centerY + Math.sin(p.angle) * currentRadius;
        
        const dxMouse = p.x - mx;
        const dyMouse = p.y - my;
        const distMouse = Math.sqrt(dxMouse * dxMouse + dyMouse * dyMouse);
        
        let forceX = (targetX - p.x) * 0.05;
        let forceY = (targetY - p.y) * 0.05;
        
        if (distMouse < 250) {
          const force = (250 - distMouse) / 250;
          forceX += (dxMouse / distMouse) * force * 15;
          forceY += (dyMouse / distMouse) * force * 15;
        }
        
        p.vx = p.vx * 0.88 + forceX;
        p.vy = p.vy * 0.88 + forceY;
        
        p.x += p.vx;
        p.y += p.vy;
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(196,26,26,${0.5 + easedExpansion * 0.2})`;
        ctx.fill();
        
        for (let j = i + 2; j < len; j += 2) {
          const p2 = particles[j];
          const dx = p.x - p2.x;
          const dy = p.y - p2.y;
          const dist = dx * dx + dy * dy;
          
          if (dist < 10000) {
            ctx.beginPath();
            ctx.moveTo(p.x, p.y);
            ctx.lineTo(p2.x, p2.y);
            ctx.strokeStyle = `rgba(196,26,26,${0.2 * (1 - dist / 10000)})`;
            ctx.lineWidth = 1;
            ctx.stroke();
          }
        }
      }

      animationFrameId = requestAnimationFrame(loop);
    };
    
    loop();
    
    return () => {
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', onMouseMove);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  const repoName = repoUrl ? repoUrl.replace(/https?:\/\/github\.com\//, '') : 'Unknown Repository'
  const formatTime = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`

  return (
    <div className="scan-progress-container">
      <canvas ref={canvasRef} style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', zIndex: 0, pointerEvents: 'none' }} />
      <div className="pulse-ring"></div>
      <div className="scan-hud scan-hud-entrance" style={{ position: 'relative', zIndex: 20 }}>
        {/* Corner accents */}
        <div className="hud-corner hud-corner-tl"></div>
        <div className="hud-corner hud-corner-tr"></div>
        <div className="hud-corner hud-corner-bl"></div>
        <div className="hud-corner hud-corner-br"></div>

        {/* Top status bar */}
        <div className="hud-topbar">
          <span className="hud-status-dot"></span>
          <span className="hud-status-label">ACTIVE SCAN</span>
          <span className="hud-elapsed">{formatTime(elapsed)}</span>
        </div>

        <div className="hud-divider"></div>

        {/* Title */}
        <h2 className="hud-title">SECURING DATA CORE</h2>
        
        {/* Repo badge */}
        <div className="hud-repo-badge">
          <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" style={{opacity: 0.5}}>
            <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>
          </svg>
          <span>{repoName}</span>
        </div>

        <div className="hud-divider"></div>

        {/* Scan phase */}
        <div className="hud-phase">
          <span className="hud-phase-icon">{PHASES[phase].icon}</span>
          <span className="hud-phase-text">{PHASES[phase].text}</span>
        </div>

        {/* Progress bar */}
        <div className="hud-progress">
          <div className="hud-progress-track">
            <div className="hud-progress-fill" style={{ width: `${PHASES[phase].pct}%` }}></div>
            <div className="hud-progress-glow" style={{ left: `${PHASES[phase].pct}%` }}></div>
          </div>
          <span className="hud-progress-pct">{PHASES[phase].pct}%</span>
        </div>

        {/* Bottom engine indicators */}
        <div className="hud-engines">
          {['SECRETS', 'SAST', 'CI/CD', 'DEPS', 'GIT'].map((engine, i) => (
            <div key={engine} className={`hud-engine ${i <= Math.floor(phase * 5 / PHASES.length) ? 'active' : ''}`}>
              <div className="hud-engine-dot"></div>
              <span>{engine}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
