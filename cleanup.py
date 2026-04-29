import os

FRONTEND_DIR = "/Users/tanishkaagarwal/Downloads/triverse hackathon/frontend"

# Remove unused components
files_to_remove = [
    "src/components/CanvasEngine.jsx",
    "src/components/CustomCursor.jsx",
    "src/components/ParticleBackground.jsx",
    "src/components/ScanInput.jsx"
]

for file in files_to_remove:
    path = os.path.join(FRONTEND_DIR, file)
    if os.path.exists(path):
        os.remove(path)

# Fix cursor:none in index.css
css_path = os.path.join(FRONTEND_DIR, "src/index.css")
with open(css_path, "r") as f:
    css = f.read()

css = css.replace("cursor:none", "cursor:auto")
css = css.replace("cursor: auto", "cursor: auto") # just in case

# Fix the specific button/a rules
css = css.replace("a, button, input { cursor: auto; }", "a, button, input { cursor: pointer; }\ninput { cursor: text; }")

with open(css_path, "w") as f:
    f.write(css)

