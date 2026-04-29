import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Update index.css
INDEX_CSS = os.path.join(FRONTEND_DIR, "src", "index.css")
with open(INDEX_CSS, "r") as f:
    css = f.read()

# Enhance the result-panel animation to be "wow" and poppy
new_panel_css = """
#result-panel {
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%) scale(0.5) translateY(100px) rotateX(-20deg);
    width: 95vw;
    max-width: 1400px;
    height: 90vh;
    z-index: 50;
    opacity: 0;
    pointer-events: none;
    transition: all 0.9s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    perspective: 1000px;
}
#result-panel.show {
    opacity: 1;
    transform: translate(-50%, -50%) scale(1) translateY(0) rotateX(0deg);
    pointer-events: auto;
}
.result-card-inner {
    width: 100%;
    height: 100%;
    background: rgba(237,235,227,0.95);
    backdrop-filter: blur(12px);
    border: 1px solid var(--border);
    border-radius: 12px;
    box-shadow: 0 30px 60px rgba(0,0,0,0.15), 0 0 0 1px rgba(255,255,255,0.5) inset;
    overflow-y: auto;
    padding: 30px;
}
"""

if ".result-card-inner" not in css:
    css += new_panel_css
    with open(INDEX_CSS, "w") as f:
        f.write(css)

# 2. Update App.jsx to restore the panel class without inline style overrides
APP_JSX = os.path.join(FRONTEND_DIR, "src", "App.jsx")
with open(APP_JSX, "r") as f:
    js = f.read()

old_result = """        <div id="result-panel" className="show" style={{ background: 'transparent', pointerEvents: 'auto', position: 'relative', marginTop: '80px' }}>
          <div className="result-card" style={{ width: 'min(1200px, 95vw)', border: 'none', boxShadow: 'none', background: 'transparent' }}>
            <Dashboard results={scanResults} />
          </div>
        </div>"""

new_result = """        <div id="result-panel" className="show">
          <div className="result-card-inner">
            <Dashboard results={scanResults} />
          </div>
        </div>"""

js = js.replace(old_result, new_result)

# To sync with loading, let's delay the transition slightly
js = js.replace("setTimeout(() => setScanState('results'), 1000);", "setTimeout(() => setScanState('results'), 1200);")

with open(APP_JSX, "w") as f:
    f.write(js)

