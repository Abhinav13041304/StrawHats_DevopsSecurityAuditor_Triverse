"""
SecureShip — Git History Scanner
Scans git commit history for secrets that were committed and later removed.
These secrets are still exploitable since git history is public.
"""

import re
import uuid
import subprocess
from engine.repo_handler import get_all_files

# Reuse key patterns from secrets_scanner (most critical ones only for speed)
HISTORY_PATTERNS = [
    {"name": "AWS Access Key", "regex": r"AKIA[0-9A-Z]{16}", "severity": "CRITICAL"},
    {"name": "GitHub Token", "regex": r"gh[pousr]_[A-Za-z0-9_]{36,255}", "severity": "CRITICAL"},
    {"name": "Private RSA Key", "regex": r"-----BEGIN RSA PRIVATE KEY-----", "severity": "CRITICAL"},
    {"name": "Private SSH Key", "regex": r"-----BEGIN OPENSSH PRIVATE KEY-----", "severity": "CRITICAL"},
    {"name": "Database URL", "regex": r"(?i)(mongodb|postgres|mysql|redis):\/\/[^\s'\"]+@[^\s'\"]+", "severity": "CRITICAL"},
    {"name": "Stripe Secret Key", "regex": r"sk_live_[A-Za-z0-9]{20,}", "severity": "CRITICAL"},
    {"name": "Generic Password", "regex": r"(?i)(password|passwd|pwd)\s*[=:]\s*['\"][^\s'\"]{6,}['\"]", "severity": "HIGH"},
    {"name": "Generic API Key", "regex": r"(?i)(api[_-]?key|apikey)\s*[=:]\s*['\"][A-Za-z0-9]{16,64}['\"]", "severity": "HIGH"},
    {"name": "JWT Secret", "regex": r"(?i)(jwt[_-]?secret|jwt[_-]?key)\s*[=:]\s*['\"][^\s'\"]{8,}['\"]", "severity": "HIGH"},
    {"name": "SendGrid API Key", "regex": r"SG\.[A-Za-z0-9\-_]{22}\.[A-Za-z0-9\-_]{43}", "severity": "HIGH"},
]


def scan(repo_path: str) -> list:
    """Scan git commit history for previously committed secrets."""
    findings = []

    try:
        # Get the last 30 commits' diffs (limit for speed)
        result = subprocess.run(
            ["git", "log", "-p", "--all", "-n", "30", "--diff-filter=ACDM", "--no-color"],
            cwd=repo_path,
            capture_output=True,
            text=True,
            timeout=15
        )

        if result.returncode != 0:
            return findings

        current_commit = ""
        current_author = ""
        current_file = ""
        current_date = ""

        for line in result.stdout.split("\n"):
            # Track commit context
            if line.startswith("commit "):
                current_commit = line.split(" ")[1][:8] if len(line.split(" ")) > 1 else ""
            elif line.startswith("Author:"):
                current_author = line.replace("Author:", "").strip()
            elif line.startswith("Date:"):
                current_date = line.replace("Date:", "").strip()
            elif line.startswith("diff --git"):
                parts = line.split(" b/")
                current_file = parts[-1] if len(parts) > 1 else ""
            elif line.startswith("+") and not line.startswith("+++"):
                # This is an added line in a diff
                added_line = line[1:]  # Remove the leading '+'

                for pattern in HISTORY_PATTERNS:
                    if re.search(pattern["regex"], added_line):
                        # Check if this exact finding already exists (dedup)
                        dedup_key = f"{current_file}:{pattern['name']}:{current_commit}"
                        already_found = any(
                            f.get("_dedup") == dedup_key for f in findings
                        )
                        if not already_found:
                            snippet = added_line.strip()
                            if len(snippet) > 200:
                                snippet = snippet[:200] + "..."

                            findings.append({
                                "id": str(uuid.uuid4()),
                                "category": "git_history",
                                "severity": pattern["severity"],
                                "title": f"[Git History] {pattern['name']} in Commit",
                                "description": f"A {pattern['name'].lower()} was found in git commit history (commit {current_commit}). Even if removed from current code, it remains in git history and is exploitable.",
                                "file_path": current_file or "unknown",
                                "line_number": 0,
                                "code_snippet": snippet,
                                "remediation": f"Rotate this credential immediately. Use 'git filter-branch' or BFG Repo Cleaner to purge it from git history. Commit: {current_commit}",
                                "cwe_id": "CWE-798",
                                "commit_hash": current_commit,
                                "commit_author": current_author,
                                "commit_date": current_date,
                                "_dedup": dedup_key
                            })
                        break  # One match per line

        # Clean up dedup keys
        for f in findings:
            f.pop("_dedup", None)

    except (subprocess.TimeoutExpired, Exception):
        pass

    return findings
