"""
SecureShip — Repository Handler
Clones GitHub repos, walks files, and provides cleanup utilities.
"""

import os
import shutil
import tempfile


SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build', '.next', '.cache', 'coverage', '.tox', 'egg-info'}
SKIP_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.ico', '.svg', '.woff', '.woff2', '.ttf', '.eot', '.mp3', '.mp4', '.avi', '.mov', '.zip', '.tar', '.gz', '.rar', '.7z', '.exe', '.dll', '.so', '.dylib', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.pyc', '.pyo', '.class', '.o', '.obj'}
MAX_FILE_SIZE = 1_000_000  # 1MB


def clone_repo(repo_url: str) -> str:
    """Clone a public GitHub repo (shallow, no hooks) and return the temp directory path."""
    import subprocess
    temp_dir = tempfile.mkdtemp(prefix="secureship_")
    try:
        # Use subprocess to disable git hooks and prevent auth prompts
        env = {
            **os.environ,
            "GIT_TERMINAL_PROMPT": "0",  # Prevent interactive auth prompts
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": "/dev/null",  # Disable all git hooks
        }
        result = subprocess.run(
            ["git", "clone", "--depth=1", "--no-tags", repo_url, temp_dir],
            capture_output=True, text=True, timeout=120, env=env
        )
        if result.returncode != 0:
            raise RuntimeError("Clone failed")
        return temp_dir
    except subprocess.TimeoutExpired:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise RuntimeError("Repository clone timed out. The repository may be too large or unavailable.")
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise RuntimeError("Failed to clone repository. Make sure the URL is correct and the repository is public.")


def cleanup_repo(repo_path: str):
    """Securely delete a cloned repository."""
    shutil.rmtree(repo_path, ignore_errors=True)


def get_all_files(repo_path: str) -> list:
    """
    Walk the repo directory and return a list of readable text files.
    Each item: {"path": relative_path, "content": file_content, "extension": ".py"}
    """
    files = []
    for root, dirs, filenames in os.walk(repo_path):
        # Skip unwanted directories (modify in-place to prevent os.walk from descending)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]

        for filename in filenames:
            filepath = os.path.join(root, filename)
            relative_path = os.path.relpath(filepath, repo_path)
            _, ext = os.path.splitext(filename)

            # Skip binary extensions
            if ext.lower() in SKIP_EXTENSIONS:
                continue

            # Skip large files
            try:
                if os.path.getsize(filepath) > MAX_FILE_SIZE:
                    continue
            except OSError:
                continue

            # Try reading as text
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                files.append({
                    "path": relative_path,
                    "content": content,
                    "extension": ext.lower()
                })
            except (IOError, OSError):
                continue

    return files
