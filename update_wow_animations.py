import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Update index.css with assembling text animation
INDEX_CSS = os.path.join(FRONTEND_DIR, "src", "index.css")
with open(INDEX_CSS, "r") as f:
    css = f.read()

assemble_css = """
@keyframes assembleText {
  0% { opacity: 0; transform: translate(var(--startX), var(--startY)) rotate(var(--startRot)); filter: blur(10px); }
  60% { opacity: 1; filter: blur(0px); }
  80% { transform: scale(1.1); }
  100% { transform: scale(1) translate(0, 0) rotate(0); opacity: 1; }
}

.letter {
  display: inline-block;
  opacity: 0;
  animation: assembleText 1.2s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
}

.letter:nth-child(1) { --startX: -200vw; --startY: -100vh; --startRot: -120deg; animation-delay: 0.1s; }
.letter:nth-child(2) { --startX: 100vw; --startY: -200vh; --startRot: 90deg; animation-delay: 0.15s; }
.letter:nth-child(3) { --startX: 200vw; --startY: 100vh; --startRot: 180deg; animation-delay: 0.2s; }
.letter:nth-child(4) { --startX: -100vw; --startY: 200vh; --startRot: -90deg; animation-delay: 0.12s; }
.letter:nth-child(5) { --startX: 0; --startY: -200vh; --startRot: 45deg; animation-delay: 0.22s; }
.letter:nth-child(6) { --startX: 0; --startY: 200vh; --startRot: -45deg; animation-delay: 0.18s; }
.letter:nth-child(7) { --startX: -200vw; --startY: 0; --startRot: -180deg; animation-delay: 0.25s; }
.letter:nth-child(8) { --startX: 200vw; --startY: -100vh; --startRot: 120deg; animation-delay: 0.14s; }
.letter:nth-child(9) { --startX: -100vw; --startY: -200vh; --startRot: -90deg; animation-delay: 0.28s; }
.letter:nth-child(10) { --startX: 100vw; --startY: 200vh; --startRot: 90deg; animation-delay: 0.11s; }

@keyframes flyInLeft {
  0% { opacity: 0; transform: translateX(-100vw); }
  80% { transform: translateX(20px); }
  100% { opacity: 1; transform: translateX(0); }
}
.animate-fly-in-left {
  animation: flyInLeft 1s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
}

@keyframes flyInBottom {
  0% { opacity: 0; transform: translateY(100vh); }
  80% { transform: translateY(-20px); }
  100% { opacity: 1; transform: translateY(0); }
}
.animate-fly-in-bottom {
  animation: flyInBottom 1s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
}
"""

if "assembleText" not in css:
    css += assemble_css
    with open(INDEX_CSS, "w") as f:
        f.write(css)

# 2. Update App.jsx to use new flying animations
APP_JSX = os.path.join(FRONTEND_DIR, "src", "App.jsx")
with open(APP_JSX, "r") as f:
    js = f.read()

js = js.replace('className="tagline animate-slide-up"', 'className="tagline animate-fly-in-left"')
js = js.replace('className="scan-area animate-slide-up delay-2"', 'className="scan-area animate-fly-in-bottom delay-3"')
# remove animate-text-reveal from title-wrap so the letter animation works properly
js = js.replace('id="title-wrap" className="animate-text-reveal delay-1"', 'id="title-wrap"')

with open(APP_JSX, "w") as f:
    f.write(js)

# 3. Rewrite ScanProgress.jsx to replace diamond with wow swarm
SCAN_PROGRESS = os.path.join(FRONTEND_DIR, "src", "components", "ScanProgress.jsx")

new_scan_progress = """import { useState, useEffect, useRef } from 'react'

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

    // Data Swarm Particles
    const particles = Array.from({length: 250}, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      vx: 0,
      vy: 0,
      size: Math.random() * 2 + 1,
      angle: Math.random() * Math.PI * 2,
      orbitRadius: Math.random() * 350 + 80,
      orbitSpeed: (Math.random() - 0.5) * 0.04
    }));

    let mx = -1000, my = -1000;
    const onMouseMove = (e) => { mx = e.clientX; my = e.clientY; };
    window.addEventListener('mousemove', onMouseMove);

    const loop = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const cx = canvas.width / 2;
      const cy = canvas.height / 2;
      
      particles.forEach((p, index) => {
        p.angle += p.orbitSpeed;
        
        // Target position (orbiting the center)
        const targetX = cx + Math.cos(p.angle) * p.orbitRadius;
        const targetY = cy + Math.sin(p.angle) * p.orbitRadius;
        
        // Mouse interaction (repulsion)
        const dxMouse = p.x - mx;
        const dyMouse = p.y - my;
        const distMouse = Math.sqrt(dxMouse * dxMouse + dyMouse * dyMouse);
        
        let forceX = (targetX - p.x) * 0.04; // Pull to orbit
        let forceY = (targetY - p.y) * 0.04;
        
        if (distMouse < 300) {
            const force = (300 - distMouse) / 300;
            forceX += (dxMouse / distMouse) * force * 20; // Violently push away
            forceY += (dyMouse / distMouse) * force * 20;
        }
        
        p.vx = p.vx * 0.85 + forceX;
        p.vy = p.vy * 0.85 + forceY;
        
        p.x += p.vx;
        p.y += p.vy;
        
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(196,26,26,0.7)`;
        ctx.fill();
        
        // Network lines
        for (let j = index + 1; j < particles.length; j += 2) { 
            const p2 = particles[j];
            const dx = p.x - p2.x;
            const dy = p.y - p2.y;
            const dist = dx * dx + dy * dy;
            
            if (dist < 10000) {
                ctx.beginPath();
                ctx.moveTo(p.x, p.y);
                ctx.lineTo(p2.x, p2.y);
                ctx.strokeStyle = `rgba(196,26,26,${0.25 * (1 - dist/10000)})`;
                ctx.lineWidth = 1;
                ctx.stroke();
            }
        }
      });

      animationFrameId = requestAnimationFrame(loop);
    };
    
    loop();
    
    return () => {
      window.removeEventListener('resize', resize);
      window.removeEventListener('mousemove', onMouseMove);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  const repoName = repoUrl.replace(/https?:\/\/github\.com\//, '')

  return (
    <div className="scan-progress-container">
      <canvas ref={canvasRef} style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', zIndex: 0 }} />
      <div className="pulse-ring"></div>
      <div className="scan-progress-hud cyber-panel animate-slide-up">
        <h2 className="hud-title animate-text-reveal">Securing Data Core</h2>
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

with open(SCAN_PROGRESS, "w") as f:
    f.write(new_scan_progress)

