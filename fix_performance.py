import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Optimize BackgroundParticles.jsx
BG_PARTICLES = os.path.join(FRONTEND_DIR, "src", "components", "BackgroundParticles.jsx")
with open(BG_PARTICLES, "r") as f:
    js = f.read()

js = js.replace("length: 150", "length: 50")
with open(BG_PARTICLES, "w") as f:
    f.write(js)

# 2. Optimize ScanProgress.jsx
SCAN_PROGRESS = os.path.join(FRONTEND_DIR, "src", "components", "ScanProgress.jsx")
with open(SCAN_PROGRESS, "r") as f:
    js = f.read()

js = js.replace("length: 250", "length: 75")
js = js.replace('style={{ position: \'absolute\', top: 0, left: 0, width: \'100%\', height: \'100%\', zIndex: 0 }}', 'style={{ position: \'absolute\', top: 0, left: 0, width: \'100%\', height: \'100%\', zIndex: 0, pointerEvents: \'none\' }}')
# Ensure the HUD has a high z-index by adding inline style just in case
js = js.replace('<div className="scan-progress-hud cyber-panel animate-slide-up">', '<div className="scan-progress-hud cyber-panel animate-slide-up" style={{ position: \'relative\', zIndex: 20 }}>')
with open(SCAN_PROGRESS, "w") as f:
    f.write(js)

