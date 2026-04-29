"""
SecureShip — SAST Scanner (Static Application Security Testing)
Detects code-level vulnerabilities through pattern matching.
"""

import re
import uuid
from engine.repo_handler import get_all_files


VULN_PATTERNS = [
    {
        "name": "SQL Injection",
        "regex": r"""(?i)(execute|query|cursor\.execute|\.query)\s*\(.*(\+\s*\w+|\%s|f['"]|\.format\()""",
        "severity": "CRITICAL",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".php", ".rb"],
        "cwe": "CWE-89",
        "description": "Possible SQL injection via string concatenation or interpolation in database query.",
        "remediation": "Use parameterized queries or prepared statements instead of string concatenation. Example: cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))"
    },
    {
        "name": "Cross-Site Scripting (XSS)",
        "regex": r"(?i)(innerHTML|outerHTML|document\.write|\.html\()\s*[=(]",
        "severity": "HIGH",
        "extensions": [".js", ".jsx", ".ts", ".tsx", ".html", ".vue"],
        "cwe": "CWE-79",
        "description": "Potential XSS vulnerability via unsafe DOM manipulation.",
        "remediation": "Use textContent instead of innerHTML. Sanitize user input with DOMPurify. In React, avoid dangerouslySetInnerHTML."
    },
    {
        "name": "Command Injection",
        "regex": r"(?i)(os\.system|os\.popen|subprocess\.call|subprocess\.Popen|subprocess\.run)\s*\(.*(\+|\.format|f['\"]|\%)",
        "severity": "CRITICAL",
        "extensions": [".py"],
        "cwe": "CWE-78",
        "description": "Possible command injection via string concatenation in system command.",
        "remediation": "Use subprocess.run() with shell=False and pass arguments as a list: subprocess.run(['ls', '-la', path])"
    },
    {
        "name": "Command Injection (Node.js)",
        "regex": r"(?i)(child_process\.exec|child_process\.execSync|exec\(|execSync\()",
        "severity": "CRITICAL",
        "extensions": [".js", ".jsx", ".ts", ".tsx"],
        "cwe": "CWE-78",
        "description": "Possible command injection via child_process.exec which uses a shell.",
        "remediation": "Use child_process.execFile() or child_process.spawn() instead of exec(). These don't invoke a shell."
    },
    {
        "name": "Insecure Deserialization (Python)",
        "regex": r"(?i)(pickle\.loads|pickle\.load|yaml\.load\s*\([^)]*(?!Loader))",
        "severity": "HIGH",
        "extensions": [".py"],
        "cwe": "CWE-502",
        "description": "Insecure deserialization can lead to arbitrary code execution.",
        "remediation": "Use yaml.safe_load() instead of yaml.load(). Avoid pickle for untrusted data; use JSON instead."
    },
    {
        "name": "Eval Usage",
        "regex": r"(?<!\w)eval\s*\(",
        "severity": "HIGH",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".php"],
        "cwe": "CWE-95",
        "description": "Use of eval() can execute arbitrary code and is a critical security risk.",
        "remediation": "Remove eval(). Use JSON.parse() for data parsing or ast.literal_eval() in Python for safe evaluation."
    },
    {
        "name": "Weak Cryptography (MD5)",
        "regex": r"(?i)(hashlib\.md5|MD5\.Create|md5\(|crypto\.createHash\(['\"]md5)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".php", ".cs"],
        "cwe": "CWE-327",
        "description": "MD5 is cryptographically broken and should not be used for security purposes.",
        "remediation": "Use SHA-256 or SHA-3 for hashing. For passwords, use bcrypt, scrypt, or argon2."
    },
    {
        "name": "Weak Cryptography (SHA1)",
        "regex": r"(?i)(hashlib\.sha1|SHA1\.Create|sha1\(|crypto\.createHash\(['\"]sha1)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".cs"],
        "cwe": "CWE-327",
        "description": "SHA-1 has known collision attacks and should not be used for security purposes.",
        "remediation": "Use SHA-256 or SHA-3 for hashing. For passwords, use bcrypt, scrypt, or argon2."
    },
    {
        "name": "Path Traversal",
        "regex": r"(?i)(open\s*\(|readFile|readFileSync|fs\.read)\s*\(.*(\breq\b|\brequest\b|params|query|args|input)",
        "severity": "HIGH",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java"],
        "cwe": "CWE-22",
        "description": "Potential path traversal vulnerability allowing access to files outside the intended directory.",
        "remediation": "Validate and sanitize file paths. Use os.path.realpath() and verify the resolved path is within the allowed directory."
    },
    {
        "name": "Debug Mode Enabled",
        "regex": r"(?i)(DEBUG\s*=\s*True|app\.debug\s*=\s*True|debug\s*:\s*true)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".json", ".yml", ".yaml", ".env", ".cfg", ".ini"],
        "cwe": "CWE-489",
        "description": "Debug mode is enabled which may expose sensitive information in production.",
        "remediation": "Disable debug mode in production. Use environment variables to control debug settings: DEBUG=os.environ.get('DEBUG', False)"
    },
    {
        "name": "CORS Wildcard",
        "regex": r"""(?i)(Access-Control-Allow-Origin.*\*|cors\(\s*\)|allow_origins\s*=\s*\[.*['"]\*['"]\])""",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go"],
        "cwe": "CWE-942",
        "description": "CORS is configured with wildcard (*) origin, allowing any website to make requests.",
        "remediation": "Restrict CORS to specific trusted origins: allow_origins=['https://yourdomain.com']"
    },
    {
        "name": "Hardcoded IP Address",
        "regex": r"""(?<![0-9])(?:(?:25[0-5]|2[0-4]\d|1\d{2}|[1-9]\d|\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d{2}|[1-9]\d|\d)(?![0-9])""",
        "severity": "LOW",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rb"],
        "cwe": "CWE-798",
        "description": "Hardcoded IP address found. This can make infrastructure changes difficult and may expose internal network details.",
        "remediation": "Use environment variables or configuration files for IP addresses and hostnames."
    },
    {
        "name": "HTTP Without TLS",
        "regex": r"""(?i)http://(?!localhost|127\.0\.0\.1|0\.0\.0\.0)[\w.-]+""",
        "severity": "LOW",
        "extensions": [".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rb", ".yml", ".yaml"],
        "cwe": "CWE-319",
        "description": "HTTP URL found without TLS encryption. Data transmitted over HTTP can be intercepted.",
        "remediation": "Use HTTPS instead of HTTP for all external communications."
    },
]


def scan(repo_path: str) -> list:
    """Scan all files in a repo for code vulnerabilities."""
    findings = []
    files = get_all_files(repo_path)

    for file_info in files:
        ext = file_info["extension"]
        lines = file_info["content"].split("\n")

        for pattern in VULN_PATTERNS:
            # Only scan files with matching extensions
            if ext not in pattern["extensions"]:
                continue

            for line_num, line in enumerate(lines, 1):
                stripped = line.strip()

                # Skip empty lines and comments
                if not stripped or stripped.startswith('#') or stripped.startswith('//') or stripped.startswith('/*') or stripped.startswith('*'):
                    continue

                if re.search(pattern["regex"], line):
                    snippet = line.strip()
                    if len(snippet) > 200:
                        snippet = snippet[:200] + "..."

                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "code_vulnerabilities",
                        "severity": pattern["severity"],
                        "title": pattern["name"],
                        "description": pattern["description"],
                        "file_path": file_info["path"],
                        "line_number": line_num,
                        "code_snippet": snippet,
                        "remediation": pattern["remediation"],
                        "cwe_id": pattern["cwe"]
                    })

    return findings
