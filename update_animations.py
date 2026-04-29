import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Update index.css with new animations
INDEX_CSS = os.path.join(FRONTEND_DIR, "src", "index.css")
with open(INDEX_CSS, "r") as f:
    css = f.read()

new_animations = """
/* Futuristic Animations */
@keyframes slideUpFade {
  0% { opacity: 0; transform: translateY(20px); }
  100% { opacity: 1; transform: translateY(0); }
}
.animate-slide-up { animation: slideUpFade 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
.delay-1 { animation-delay: 0.1s; }
.delay-2 { animation-delay: 0.2s; }
.delay-3 { animation-delay: 0.3s; }

@keyframes textReveal {
  0% { opacity: 0; filter: blur(8px); letter-spacing: 10px; }
  100% { opacity: 1; filter: blur(0); letter-spacing: inherit; }
}
.animate-text-reveal { animation: textReveal 1s ease-out forwards; }

@keyframes cyberPulse {
  0% { border-color: rgba(196,26,26,0.2); box-shadow: 0 0 10px rgba(196,26,26,0.1); }
  50% { border-color: rgba(196,26,26,0.8); box-shadow: 0 0 20px rgba(196,26,26,0.3); }
  100% { border-color: rgba(196,26,26,0.2); box-shadow: 0 0 10px rgba(196,26,26,0.1); }
}
.cyber-panel { animation: cyberPulse 2s infinite; border: 1px solid rgba(196,26,26,0.2); }

@keyframes textGlitch {
  0% { text-shadow: none; }
  20% { text-shadow: 2px 0 var(--red), -2px 0 cyan; }
  25% { text-shadow: none; }
  80% { text-shadow: none; }
  85% { text-shadow: -2px 0 var(--red), 2px 0 cyan; }
  90% { text-shadow: none; }
}
.glitch-text-hover:hover { animation: textGlitch 0.4s infinite; }
"""

if "Futuristic Animations" not in css:
    css += new_animations
    with open(INDEX_CSS, "w") as f:
        f.write(css)

# 2. Update BackgroundParticles.jsx
BG_PARTICLES = os.path.join(FRONTEND_DIR, "src", "components", "BackgroundParticles.jsx")
with open(BG_PARTICLES, "r") as f:
    js = f.read()

# Make particles more visible and interactive
js = js.replace("length: 80", "length: 150") # More particles
js = js.replace("Math.random() * 1.5 + 0.5", "Math.random() * 2.5 + 1.0") # Bigger size
js = js.replace("Math.random() * 0.3 + 0.1", "Math.random() * 0.5 + 0.2") # More alpha
js = js.replace("distToMouse < 120", "distToMouse < 200") # Bigger interaction radius
js = js.replace("0.5;", "1.5;") # Stronger repulsion
with open(BG_PARTICLES, "w") as f:
    f.write(js)

# 3. Update ScanProgress.jsx
SCAN_PROGRESS = os.path.join(FRONTEND_DIR, "src", "components", "ScanProgress.jsx")
with open(SCAN_PROGRESS, "r") as f:
    js = f.read()

# Make ambient particles more visible
js = js.replace("length: 120", "length: 200")
js = js.replace("Math.random() * 1.5 + 0.5", "Math.random() * 2.5 + 1.0")
js = js.replace("Math.random() * 0.4 + 0.1", "Math.random() * 0.5 + 0.2")

# Add mouse interaction to ScanProgress particles
js = js.replace("const loop = () => {", """
    let mx = -1000, my = -1000;
    const onMouseMove = (e) => { mx = e.clientX; my = e.clientY; };
    window.addEventListener('mousemove', onMouseMove);
    
    const loop = () => {""")

js = js.replace("window.removeEventListener('resize', resize);", "window.removeEventListener('resize', resize); window.removeEventListener('mousemove', onMouseMove);")

js = js.replace("p.x += p.vx;", """
        const dx = p.x - mx;
        const dy = p.y - my;
        const distToMouse = Math.sqrt(dx * dx + dy * dy);
        if (distToMouse < 200) {
            p.x += dx / distToMouse * 2.0;
            p.y += dy / distToMouse * 2.0;
        }
        p.x += p.vx;""")

# Add futuristic classes to HUD
js = js.replace('className="scan-progress-hud"', 'className="scan-progress-hud cyber-panel animate-slide-up"')
js = js.replace('className="hud-title"', 'className="hud-title animate-text-reveal"')

with open(SCAN_PROGRESS, "w") as f:
    f.write(js)

# 4. Update App.jsx to add animations
APP_JSX = os.path.join(FRONTEND_DIR, "src", "App.jsx")
with open(APP_JSX, "r") as f:
    js = f.read()

js = js.replace('className="tagline"', 'className="tagline animate-slide-up"')
js = js.replace('id="title-wrap"', 'id="title-wrap" className="animate-text-reveal delay-1"')
js = js.replace('className="scan-area"', 'className="scan-area animate-slide-up delay-2"')

with open(APP_JSX, "w") as f:
    f.write(js)

# 5. Update Dashboard.jsx to add animations
DASHBOARD_JSX = os.path.join(FRONTEND_DIR, "src", "components", "Dashboard.jsx")
with open(DASHBOARD_JSX, "r") as f:
    js = f.read()

js = js.replace('className="dashboard"', 'className="dashboard animate-slide-up"')

with open(DASHBOARD_JSX, "w") as f:
    f.write(js)

