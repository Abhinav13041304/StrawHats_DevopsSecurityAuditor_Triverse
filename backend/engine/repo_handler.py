"""
SecureShip — Repository Handler
Clones GitHub repos, walks files, and provides cleanup utilities.
"""

import os
import shutil
import tempfile
import git


SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build', '.next', '.cache', 'coverage', '.tox', 'egg-info'}
SKIP_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.ico', '.svg', '.woff', '.woff2', '.ttf', '.eot', '.mp3', '.mp4', '.avi', '.mov', '.zip', '.tar', '.gz', '.rar', '.7z', '.exe', '.dll', '.so', '.dylib', '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.pyc', '.pyo', '.class', '.o', '.obj'}
MAX_FILE_SIZE = 1_000_000  # 1MB


def clone_repo(repo_url: str) -> str:
    """Clone a public GitHub repo (shallow) and return the temp directory path."""
    temp_dir = tempfile.mkdtemp(prefix="secureship_")
    try:
        git.Repo.clone_from(repo_url, temp_dir, depth=1)
        return temp_dir
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise RuntimeError(f"Failed to clone repository: {str(e)}")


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
