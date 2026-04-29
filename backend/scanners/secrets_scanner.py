"""
SecureShip — Secrets Scanner
Detects hardcoded secrets, API keys, tokens, and passwords using regex + entropy analysis.
"""

import re
import math
import uuid
from collections import Counter
from engine.repo_handler import get_all_files


# Files to skip for entropy analysis (too many false positives)
SKIP_ENTROPY_FILES = {'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml', 'composer.lock', 'Gemfile.lock', 'Pipfile.lock', 'poetry.lock', 'go.sum'}
SKIP_ENTROPY_EXTENSIONS = {'.min.js', '.min.css', '.map', '.lock'}


SECRET_PATTERNS = [
    {"name": "AWS Access Key", "regex": r"AKIA[0-9A-Z]{16}", "severity": "CRITICAL", "remediation": "Remove the AWS access key from source code. Use environment variables or AWS IAM roles instead. Rotate the exposed key immediately via the AWS console."},
    {"name": "AWS Secret Key", "regex": r"(?i)aws_secret_access_key\s*[=:]\s*['\"]?[A-Za-z0-9/+=]{40}['\"]?", "severity": "CRITICAL", "remediation": "Remove the AWS secret key and use environment variables. Rotate the key immediately in AWS IAM."},
    {"name": "GitHub Token", "regex": r"gh[pousr]_[A-Za-z0-9_]{36,255}", "severity": "CRITICAL", "remediation": "Revoke this GitHub token immediately at github.com/settings/tokens. Use GitHub Secrets for CI/CD workflows."},
    {"name": "Generic API Key", "regex": r"(?i)(api[_-]?key|apikey)\s*[=:]\s*['\"][A-Za-z0-9]{16,64}['\"]", "severity": "HIGH", "remediation": "Move API keys to environment variables or a secrets manager. Never commit keys to source control."},
    {"name": "Generic Secret", "regex": r"(?i)(secret[_-]?key|client[_-]?secret|app[_-]?secret)\s*[=:]\s*['\"][^\s'\"]{8,}['\"]", "severity": "HIGH", "remediation": "Move secrets to environment variables or a vault service like HashiCorp Vault."},
    {"name": "Generic Password", "regex": r"(?i)(password|passwd|pwd)\s*[=:]\s*['\"][^\s'\"]{4,}['\"]", "severity": "HIGH", "remediation": "Remove hardcoded passwords. Use environment variables and a secrets manager."},
    {"name": "Private RSA Key", "regex": r"-----BEGIN RSA PRIVATE KEY-----", "severity": "CRITICAL", "remediation": "Remove the private key from the repository immediately. Generate a new key pair and store the private key securely."},
    {"name": "Private SSH Key", "regex": r"-----BEGIN OPENSSH PRIVATE KEY-----", "severity": "CRITICAL", "remediation": "Remove the SSH private key. Generate a new key pair and use ssh-agent or a secrets manager."},
    {"name": "Private EC Key", "regex": r"-----BEGIN EC PRIVATE KEY-----", "severity": "CRITICAL", "remediation": "Remove the EC private key from source code. Store private keys in a secure vault."},
    {"name": "JWT Secret", "regex": r"(?i)(jwt[_-]?secret|jwt[_-]?key)\s*[=:]\s*['\"][^\s'\"]{8,}['\"]", "severity": "HIGH", "remediation": "Move JWT secrets to environment variables. Use strong, random secrets (256+ bits)."},
    {"name": "Database URL", "regex": r"(?i)(mongodb|postgres|postgresql|mysql|redis|amqp):\/\/[^\s'\"]+@[^\s'\"]+", "severity": "CRITICAL", "remediation": "Move database connection strings to environment variables. Rotate the exposed credentials."},
    {"name": "Slack Token", "regex": r"xox[baprs]-[0-9]{10,13}-[A-Za-z0-9-]+", "severity": "HIGH", "remediation": "Revoke this Slack token at api.slack.com/apps. Use environment variables for bot tokens."},
    {"name": "Stripe Secret Key", "regex": r"sk_live_[A-Za-z0-9]{20,}", "severity": "CRITICAL", "remediation": "Revoke this Stripe key immediately in the Stripe Dashboard. Use environment variables."},
    {"name": "Stripe Publishable Key", "regex": r"pk_live_[A-Za-z0-9]{20,}", "severity": "MEDIUM", "remediation": "While publishable keys are less sensitive, avoid hardcoding them. Use environment variables."},
    {"name": "Google API Key", "regex": r"AIza[0-9A-Za-z\-_]{35}", "severity": "HIGH", "remediation": "Restrict this Google API key in the Google Cloud Console. Use environment variables."},
    {"name": "Discord Token", "regex": r"[MN][A-Za-z\d]{23,}\.[\w-]{6}\.[\w-]{27,}", "severity": "HIGH", "remediation": "Reset this Discord bot token immediately at discord.com/developers. Use environment variables."},
    {"name": "Mailgun API Key", "regex": r"key-[0-9a-zA-Z]{32}", "severity": "HIGH", "remediation": "Rotate this Mailgun API key in the Mailgun dashboard. Use environment variables."},
    {"name": "Twilio API Key", "regex": r"SK[0-9a-fA-F]{32}", "severity": "HIGH", "remediation": "Rotate this Twilio key in the Twilio Console. Use environment variables."},
    {"name": "SendGrid API Key", "regex": r"SG\.[A-Za-z0-9\-_]{22}\.[A-Za-z0-9\-_]{43}", "severity": "HIGH", "remediation": "Revoke this SendGrid key and create a new one. Use environment variables."},
    {"name": "Heroku API Key", "regex": r"(?i)heroku.*['\"][0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}['\"]", "severity": "HIGH", "remediation": "Regenerate this Heroku API key. Use environment variables for deployment."},
    {"name": "Bearer Token", "regex": r"(?i)(authorization|bearer)\s*[=:]\s*['\"]bearer\s+[A-Za-z0-9\-._~+/]+=*['\"]", "severity": "HIGH", "remediation": "Remove hardcoded bearer tokens. Use runtime authentication flows."},
    {"name": "SSH Connection String", "regex": r"ssh://[^\s'\"]+@[^\s'\"]+", "severity": "HIGH", "remediation": "Remove SSH connection strings with embedded credentials. Use SSH config files."},
]


def shannon_entropy(s: str) -> float:
    """Calculate Shannon entropy of a string."""
    if not s:
        return 0.0
    counts = Counter(s)
    length = len(s)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def _extract_string_literals(line: str) -> list:
    """Extract quoted string literals from a line of code."""
    strings = []
    # Match single and double quoted strings
    for match in re.finditer(r"""(['"])((?:(?!\1).){20,})\1""", line):
        strings.append(match.group(2))
    return strings


def scan(repo_path: str) -> list:
    """Scan all files in a repo for exposed secrets."""
    findings = []
    files = get_all_files(repo_path)

    for file_info in files:
        lines = file_info["content"].split("\n")
        for line_num, line in enumerate(lines, 1):
            stripped = line.strip()

            # Skip empty lines and comments
            if not stripped or stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*'):
                continue

            # Check each secret pattern
            for pattern in SECRET_PATTERNS:
                matches = re.findall(pattern["regex"], line)
                if matches:
                    # Mask the secret in the snippet
                    snippet = line.strip()
                    if len(snippet) > 200:
                        snippet = snippet[:200] + "..."

                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "secrets",
                        "severity": pattern["severity"],
                        "title": f"{pattern['name']} Exposed",
                        "description": f"A {pattern['name'].lower()} was found hardcoded in the source code.",
                        "file_path": file_info["path"],
                        "line_number": line_num,
                        "code_snippet": snippet,
                        "remediation": pattern["remediation"],
                        "cwe_id": "CWE-798"
                    })
                    break  # One finding per line to avoid duplicates

            # Entropy-based detection for string literals
            # Skip lockfiles and minified files (too many false positives)
            import os
            filename = os.path.basename(file_info["path"])
            _, ext = os.path.splitext(filename)
            if filename in SKIP_ENTROPY_FILES or ext in SKIP_ENTROPY_EXTENSIONS:
                continue

            for literal in _extract_string_literals(line):
                entropy = shannon_entropy(literal)
                if entropy > 4.5 and len(literal) >= 20:
                    # Check it wasn't already caught by a pattern
                    already_found = any(
                        f["file_path"] == file_info["path"] and f["line_number"] == line_num
                        for f in findings
                    )
                    if not already_found:
                        findings.append({
                            "id": str(uuid.uuid4()),
                            "category": "secrets",
                            "severity": "MEDIUM",
                            "title": "High-Entropy String Detected",
                            "description": f"A high-entropy string (entropy: {entropy:.2f}) was found that may be a secret or credential.",
                            "file_path": file_info["path"],
                            "line_number": line_num,
                            "code_snippet": line.strip()[:200],
                            "remediation": "Review this string. If it is a secret, move it to environment variables or a secrets manager.",
                            "cwe_id": "CWE-798"
                        })

    return findings
