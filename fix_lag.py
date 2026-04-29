import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# 1. Remove glitch animation from index.css
INDEX_CSS = os.path.join(FRONTEND_DIR, "src", "index.css")
with open(INDEX_CSS, "r") as f:
    css = f.read()

# remove the glitch animation
css = css.replace("animation:glitch-clip1 8s infinite", "/* animation removed for smoothness */")
css = css.replace("animation: sweep 5s ease-in-out infinite 2s;", "/* animation removed */")
css = css.replace("animation:sweep 5s ease-in-out infinite 2s;", "/* animation removed */")

# write back
with open(INDEX_CSS, "w") as f:
    f.write(css)


# 2. Optimize disintegrate.js
DISINTEGRATE_JS = os.path.join(FRONTEND_DIR, "src", "utils", "disintegrate.js")
with open(DISINTEGRATE_JS, "r") as f:
    js = f.read()

# lower scale for better performance and reduce layerCount
js = js.replace("scale: 1,", "scale: 0.3,")
js = js.replace("const layerCount = 32;", "const layerCount = 12;")

# write back
with open(DISINTEGRATE_JS, "w") as f:
    f.write(js)

