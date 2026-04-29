import os

REPO_HANDLER = "/Users/tanishkaagarwal/Downloads/triverse hackathon/backend/engine/repo_handler.py"

with open(REPO_HANDLER, "r") as f:
    py = f.read()

py = py.replace(
    'raise RuntimeError(f"Failed to clone repository: {str(e)}")',
    'raise RuntimeError("Failed to clone repository. Make sure the URL is correct and the repository is public.")'
)

with open(REPO_HANDLER, "w") as f:
    f.write(py)

