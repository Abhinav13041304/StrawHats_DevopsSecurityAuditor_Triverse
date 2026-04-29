import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

SCAN_PROGRESS = os.path.join(FRONTEND_DIR, "src", "components", "ScanProgress.jsx")
with open(SCAN_PROGRESS, "r") as f:
    js = f.read()

# Make it completely foolproof
js = js.replace("const repoName = repoUrl.replace(/https?:\/\/github\.com\//, '')", "const repoName = repoUrl ? repoUrl.replace(/https?:\/\/github\.com\//, '') : 'Unknown Repository'")
js = js.replace('className="scan-progress-hud cyber-panel animate-slide-up"', 'className="scan-progress-hud"')
js = js.replace('className="hud-title animate-text-reveal"', 'className="hud-title"')

with open(SCAN_PROGRESS, "w") as f:
    f.write(js)

# Also fix the disintegrate animation just in case it's stalling the app
DISINTEGRATE = os.path.join(FRONTEND_DIR, "src", "utils", "disintegrate.js")
with open(DISINTEGRATE, "r") as f:
    js = f.read()

# Make it resolve faster and not crash
js = js.replace("const layerCount = 12;", "const layerCount = 4;") # Much faster
js = js.replace("setTimeout(() => {", "setTimeout(() => {")
js = js.replace("}, 2000);", "}, 1200);")

with open(DISINTEGRATE, "w") as f:
    f.write(js)

