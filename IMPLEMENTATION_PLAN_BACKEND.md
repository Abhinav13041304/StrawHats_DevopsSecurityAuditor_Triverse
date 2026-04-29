# SecureShip — BACKEND Implementation Plan

## Project: DevSecOps Security Auditor
## Stack: Python 3.11+ / FastAPI / Uvicorn

---

## FOLDER STRUCTURE

```
backend/
├── main.py
├── requirements.txt
├── scanners/
│   ├── __init__.py
│   ├── secrets_scanner.py
│   ├── sast_scanner.py
│   ├── cicd_scanner.py
│   └── dependency_scanner.py
├── engine/
│   ├── __init__.py
│   ├── risk_scorer.py
│   └── repo_handler.py
└── rules/
    ├── secret_patterns.json
    ├── vuln_patterns.json
    └── cicd_rules.json
```

---

## FILE 1: requirements.txt

```
fastapi==0.115.0
uvicorn==0.30.0
gitpython==3.1.43
pydantic==2.9.0
python-multipart==0.0.9
aiofiles==24.1.0
```

---

## FILE 2: main.py

FastAPI app with these exact endpoints:

### POST /api/scan
- Request body: `{ "repo_url": "https://github.com/user/repo" }`
- Flow:
  1. Validate URL is a valid GitHub URL (regex: `https://github\.com/[\w.-]+/[\w.-]+`)
  2. Generate a unique scan_id (uuid4)
  3. Call `repo_handler.clone_repo(repo_url)` → returns temp directory path
  4. Run ALL 4 scanners on the cloned repo directory:
     - `secrets_scanner.scan(repo_path)` → list of findings
     - `sast_scanner.scan(repo_path)` → list of findings
     - `cicd_scanner.scan(repo_path)` → list of findings
     - `dependency_scanner.scan(repo_path)` → list of findings
  5. Combine all findings into one list
  6. Call `risk_scorer.calculate_score(all_findings)` → score object
  7. Cleanup: delete the temp directory
  8. Return response JSON (schema below)

### Response Schema:
```json
{
  "scan_id": "uuid-string",
  "repo_url": "https://github.com/...",
  "repo_name": "owner/repo",
  "scan_duration_seconds": 12.5,
  "risk_score": 78,
  "risk_level": "HIGH",
  "summary": {
    "total_findings": 15,
    "critical": 3,
    "high": 5,
    "medium": 4,
    "low": 3
  },
  "category_scores": {
    "secrets": { "score": 90, "count": 3 },
    "code_vulnerabilities": { "score": 65, "count": 5 },
    "cicd": { "score": 50, "count": 4 },
    "dependencies": { "score": 30, "count": 3 }
  },
  "findings": [
    {
      "id": "finding-uuid",
      "category": "secrets",
      "severity": "CRITICAL",
      "title": "AWS Access Key Exposed",
      "description": "Hardcoded AWS access key found in source code",
      "file_path": "src/config.py",
      "line_number": 42,
      "code_snippet": "AWS_KEY = 'AKIAIOSFODNN7EXAMPLE'",
      "remediation": "Remove the key and use environment variables. Rotate the exposed key immediately.",
      "cwe_id": "CWE-798"
    }
  ]
}
```

### CORS Middleware:
- Allow origins: `["*"]`
- Allow methods: `["*"]`
- Allow headers: `["*"]`

### GET /api/health
- Returns: `{ "status": "ok" }`

---

## FILE 3: engine/repo_handler.py

### Function: `clone_repo(repo_url: str) -> str`
- Create temp dir using `tempfile.mkdtemp(prefix="secureship_")`
- Use `git.Repo.clone_from(repo_url, temp_dir, depth=1)` for shallow clone
- Return the temp dir path
- Handle errors: invalid URL, private repo, network failure → raise HTTPException

### Function: `cleanup_repo(repo_path: str)`
- `shutil.rmtree(repo_path, ignore_errors=True)`

### Function: `get_all_files(repo_path: str) -> list[dict]`
- Walk the directory recursively using `os.walk`
- Skip directories: `.git`, `node_modules`, `__pycache__`, `.venv`, `venv`, `dist`, `build`, `.next`
- Skip binary files (check with: try to read as utf-8, if fails skip)
- Skip files larger than 1MB
- Return list of: `{ "path": relative_path, "content": file_content, "extension": ".py" }`

---

## FILE 4: scanners/secrets_scanner.py

### Function: `scan(repo_path: str) -> list[dict]`

Uses regex patterns to find secrets. Each pattern has a name, regex, and severity.

### SECRET PATTERNS TO DETECT (exact regexes):

```python
PATTERNS = [
    {"name": "AWS Access Key", "regex": r"AKIA[0-9A-Z]{16}", "severity": "CRITICAL"},
    {"name": "AWS Secret Key", "regex": r"(?i)aws_secret_access_key\s*=\s*['\"][A-Za-z0-9/+=]{40}['\"]", "severity": "CRITICAL"},
    {"name": "GitHub Token", "regex": r"gh[pousr]_[A-Za-z0-9_]{36,255}", "severity": "CRITICAL"},
    {"name": "Generic API Key", "regex": r"(?i)(api[_-]?key|apikey)\s*[:=]\s*['\"][A-Za-z0-9]{16,64}['\"]", "severity": "HIGH"},
    {"name": "Generic Secret", "regex": r"(?i)(secret|password|passwd|pwd)\s*[:=]\s*['\"][^\s'\"]{8,}['\"]", "severity": "HIGH"},
    {"name": "Private RSA Key", "regex": r"-----BEGIN RSA PRIVATE KEY-----", "severity": "CRITICAL"},
    {"name": "Private SSH Key", "regex": r"-----BEGIN OPENSSH PRIVATE KEY-----", "severity": "CRITICAL"},
    {"name": "JWT Secret", "regex": r"(?i)(jwt[_-]?secret|jwt[_-]?key)\s*[:=]\s*['\"][^\s'\"]{8,}['\"]", "severity": "HIGH"},
    {"name": "Database URL", "regex": r"(?i)(mongodb|postgres|mysql|redis):\/\/[^\s'\"]+@[^\s'\"]+", "severity": "CRITICAL"},
    {"name": "Slack Token", "regex": r"xox[baprs]-[0-9]{10,13}-[A-Za-z0-9-]+", "severity": "HIGH"},
    {"name": "Stripe Key", "regex": r"sk_live_[A-Za-z0-9]{20,}", "severity": "CRITICAL"},
    {"name": "Google API Key", "regex": r"AIza[0-9A-Za-z\-_]{35}", "severity": "HIGH"},
    {"name": "Heroku API Key", "regex": r"(?i)heroku.*['\"][0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}['\"]", "severity": "HIGH"},
    {"name": "Discord Token", "regex": r"[MN][A-Za-z\d]{23,}\.[\w-]{6}\.[\w-]{27,}", "severity": "HIGH"},
    {"name": "Mailgun API Key", "regex": r"key-[0-9a-zA-Z]{32}", "severity": "HIGH"},
    {"name": "Twilio API Key", "regex": r"SK[0-9a-fA-F]{32}", "severity": "HIGH"},
    {"name": "SendGrid API Key", "regex": r"SG\.[A-Za-z0-9\-_]{22}\.[A-Za-z0-9\-_]{43}", "severity": "HIGH"},
    {"name": "Hardcoded Password", "regex": r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"][^\s'\"]{4,}['\"]", "severity": "MEDIUM"},
    {"name": "Bearer Token", "regex": r"(?i)bearer\s+[A-Za-z0-9\-._~+/]+=*", "severity": "HIGH"},
    {"name": "SSH Connection String", "regex": r"ssh://[^\s'\"]+@[^\s'\"]+", "severity": "HIGH"},
]
```

### Logic:
- Get all files from repo_handler.get_all_files()
- For each file, for each line, test every pattern
- If match found, create finding dict with: category="secrets", title=pattern name, severity, file_path, line_number, code_snippet (the matched line trimmed), remediation text
- Also run entropy check: for any string literal > 20 chars, calculate Shannon entropy. If entropy > 4.5, flag as "High-Entropy String Detected" with severity MEDIUM
- Return list of all findings

### Shannon Entropy Function:
```python
import math
from collections import Counter
def shannon_entropy(s):
    if not s: return 0
    counts = Counter(s)
    length = len(s)
    return -sum((c/length) * math.log2(c/length) for c in counts.values())
```

---

## FILE 5: scanners/sast_scanner.py

### Function: `scan(repo_path: str) -> list[dict]`

Pattern-based vulnerability detection by file extension.

### VULNERABILITY PATTERNS:

```python
VULN_PATTERNS = [
    {
        "name": "SQL Injection",
        "regex": r"(?i)(execute|query|cursor\.execute)\s*\(\s*['\"].*%s|(\+\s*\w+\s*\+)|\{.*\}|f['\"].*\{",
        "severity": "CRITICAL",
        "extensions": [".py", ".js", ".java", ".php"],
        "cwe": "CWE-89",
        "remediation": "Use parameterized queries or prepared statements instead of string concatenation."
    },
    {
        "name": "Cross-Site Scripting (XSS)",
        "regex": r"(?i)(innerHTML|outerHTML|document\.write|\.html\()\s*[=(].*(\+|`\$\{)",
        "severity": "HIGH",
        "extensions": [".js", ".jsx", ".ts", ".tsx", ".html"],
        "cwe": "CWE-79",
        "remediation": "Use textContent instead of innerHTML. Sanitize user input with DOMPurify."
    },
    {
        "name": "Command Injection",
        "regex": r"(?i)(os\.system|subprocess\.call|subprocess\.Popen|exec\(|eval\(|child_process\.exec)\s*\(",
        "severity": "CRITICAL",
        "extensions": [".py", ".js", ".rb"],
        "cwe": "CWE-78",
        "remediation": "Use subprocess.run with shell=False and pass arguments as a list."
    },
    {
        "name": "Insecure Deserialization",
        "regex": r"(?i)(pickle\.loads|yaml\.load\(|unserialize\(|JSON\.parse\(.*req)",
        "severity": "HIGH",
        "extensions": [".py", ".php", ".js", ".java"],
        "cwe": "CWE-502",
        "remediation": "Use yaml.safe_load() instead of yaml.load(). Avoid pickle for untrusted data."
    },
    {
        "name": "Weak Cryptography (MD5)",
        "regex": r"(?i)(md5|MD5|hashlib\.md5)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".java", ".php"],
        "cwe": "CWE-327",
        "remediation": "Use SHA-256 or bcrypt for hashing. MD5 is broken for security purposes."
    },
    {
        "name": "Weak Cryptography (SHA1)",
        "regex": r"(?i)(sha1|SHA1|hashlib\.sha1)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".java"],
        "cwe": "CWE-327",
        "remediation": "Use SHA-256 or SHA-3. SHA-1 has known collision attacks."
    },
    {
        "name": "Path Traversal",
        "regex": r"(?i)(open\(|readFile|readFileSync|fs\.read)\s*\(.*(\+|req\.|request\.|params|query)",
        "severity": "HIGH",
        "extensions": [".py", ".js", ".java"],
        "cwe": "CWE-22",
        "remediation": "Validate and sanitize file paths. Use os.path.realpath() to resolve paths."
    },
    {
        "name": "Debug Mode Enabled",
        "regex": r"(?i)(DEBUG\s*=\s*True|debug:\s*true|app\.debug\s*=\s*True)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".json", ".yml", ".yaml"],
        "cwe": "CWE-489",
        "remediation": "Disable debug mode in production environments."
    },
    {
        "name": "CORS Wildcard",
        "regex": r"(?i)(Access-Control-Allow-Origin.*\*|cors\(\{.*origin.*\*|allow_origins.*\*)",
        "severity": "MEDIUM",
        "extensions": [".py", ".js", ".java", ".go"],
        "cwe": "CWE-942",
        "remediation": "Restrict CORS to specific trusted origins instead of using wildcard (*)."
    },
    {
        "name": "Hardcoded IP Address",
        "regex": r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b",
        "severity": "LOW",
        "extensions": [".py", ".js", ".java", ".go", ".yml", ".yaml", ".json"],
        "cwe": "CWE-798",
        "remediation": "Use environment variables or config files for IP addresses."
    }
]
```

### Logic:
- Get all files, filter by extension per pattern
- For each matching file, scan each line against the pattern regex
- Build finding with all fields
- Skip comments (lines starting with # or //)
- Return list of findings

---

## FILE 6: scanners/cicd_scanner.py

### Function: `scan(repo_path: str) -> list[dict]`

Scans CI/CD config files for security issues.

### FILES TO SCAN:
- `.github/workflows/*.yml` and `.github/workflows/*.yaml`
- `Dockerfile` and `*.dockerfile`
- `docker-compose.yml` / `docker-compose.yaml`
- `Jenkinsfile`
- `.gitlab-ci.yml`

### RULES:

```python
CICD_RULES = [
    {
        "name": "Overly Permissive Workflow Permissions",
        "regex": r"permissions:\s*write-all|permissions:\s*\n\s+contents:\s*write",
        "file_pattern": ".github/workflows",
        "severity": "HIGH",
        "remediation": "Use least-privilege permissions. Set specific permissions per job."
    },
    {
        "name": "Unpinned GitHub Action Version",
        "regex": r"uses:\s+[\w\-\.]+/[\w\-\.]+@(master|main|latest|v\d+)(?!\.\d)",
        "file_pattern": ".github/workflows",
        "severity": "MEDIUM",
        "remediation": "Pin actions to full SHA commit hash instead of branch/tag names."
    },
    {
        "name": "pull_request_target Trigger",
        "regex": r"on:.*pull_request_target|pull_request_target:",
        "file_pattern": ".github/workflows",
        "severity": "CRITICAL",
        "remediation": "pull_request_target runs with write permissions from forked PRs. Use pull_request instead."
    },
    {
        "name": "Secrets in Run Commands",
        "regex": r"echo\s+\$\{\{\s*secrets\.",
        "file_pattern": ".github/workflows",
        "severity": "HIGH",
        "remediation": "Never echo secrets. Use masking or write to files securely."
    },
    {
        "name": "Docker Container Running as Root",
        "regex": r"(?i)^(?!.*USER\s+\w).*FROM\s+",
        "file_pattern": "Dockerfile",
        "severity": "MEDIUM",
        "remediation": "Add a USER directive to run the container as a non-root user."
    },
    {
        "name": "Docker COPY of Secrets",
        "regex": r"COPY.*\.(env|pem|key|crt|p12)",
        "file_pattern": "Dockerfile",
        "severity": "HIGH",
        "remediation": "Never COPY secret files into Docker images. Use Docker secrets or env vars."
    },
    {
        "name": "Privileged Container",
        "regex": r"privileged:\s*true",
        "file_pattern": "docker-compose",
        "severity": "CRITICAL",
        "remediation": "Remove privileged mode. Use specific capabilities instead."
    },
    {
        "name": "Docker Latest Tag",
        "regex": r"FROM\s+\w+:latest|image:\s+\w+:latest",
        "file_pattern": "Dockerfile",
        "severity": "LOW",
        "remediation": "Pin to a specific image version/tag for reproducible builds."
    }
]
```

### Logic:
- Find all matching CI/CD files by walking repo
- For each file, apply relevant rules based on file_pattern match
- Build findings with file_path, line_number, code_snippet
- For Dockerfile missing USER: check entire file content, if no USER directive found, report it
- Return list of findings

---

## FILE 7: scanners/dependency_scanner.py

### Function: `scan(repo_path: str) -> list[dict]`

### KNOWN VULNERABLE PACKAGES (bundled database for demo):

```python
VULNERABLE_PACKAGES = {
    "npm": {
        "lodash": {"below": "4.17.21", "severity": "CRITICAL", "cve": "CVE-2021-23337", "desc": "Command Injection"},
        "express": {"below": "4.19.2", "severity": "HIGH", "cve": "CVE-2024-29041", "desc": "Open Redirect"},
        "jsonwebtoken": {"below": "9.0.0", "severity": "HIGH", "cve": "CVE-2022-23529", "desc": "Insecure Key Handling"},
        "axios": {"below": "1.6.0", "severity": "MEDIUM", "cve": "CVE-2023-45857", "desc": "CSRF Token Exposure"},
        "minimatch": {"below": "3.1.2", "severity": "HIGH", "cve": "CVE-2022-3517", "desc": "ReDoS"},
        "node-fetch": {"below": "2.6.7", "severity": "HIGH", "cve": "CVE-2022-0235", "desc": "Info Exposure"},
        "tar": {"below": "6.2.1", "severity": "HIGH", "cve": "CVE-2024-28863", "desc": "Denial of Service"},
    },
    "pip": {
        "django": {"below": "4.2.11", "severity": "HIGH", "cve": "CVE-2024-27351", "desc": "ReDoS"},
        "flask": {"below": "2.3.2", "severity": "MEDIUM", "cve": "CVE-2023-30861", "desc": "Cookie Exposure"},
        "requests": {"below": "2.32.0", "severity": "MEDIUM", "cve": "CVE-2024-35195", "desc": "Cert Verification Bypass"},
        "pyyaml": {"below": "6.0.1", "severity": "CRITICAL", "cve": "CVE-2020-14343", "desc": "Arbitrary Code Execution"},
        "cryptography": {"below": "42.0.0", "severity": "HIGH", "cve": "CVE-2023-49083", "desc": "NULL Pointer Dereference"},
        "pillow": {"below": "10.2.0", "severity": "HIGH", "cve": "CVE-2023-50447", "desc": "Arbitrary Code Execution"},
        "jinja2": {"below": "3.1.3", "severity": "MEDIUM", "cve": "CVE-2024-22195", "desc": "XSS"},
    }
}
```

### Logic:
- Look for `package.json` → parse `dependencies` and `devDependencies` → check npm DB
- Look for `requirements.txt` → parse `package==version` or `package>=version` → check pip DB
- Simple version comparison: split by ".", compare major.minor.patch numerically
- For each vulnerable package found: create finding with category="dependencies", package name, installed version, safe version, CVE, description
- If no version specified (just package name), flag as "Unpinned Dependency" severity LOW

---

## FILE 8: engine/risk_scorer.py

### Function: `calculate_score(findings: list) -> dict`

```python
SEVERITY_WEIGHTS = {
    "CRITICAL": 25,
    "HIGH": 15,
    "MEDIUM": 8,
    "LOW": 3
}

def calculate_score(findings):
    raw = sum(SEVERITY_WEIGHTS.get(f["severity"], 0) for f in findings)
    score = min(raw, 100)  # cap at 100

    if score >= 80: level = "CRITICAL"
    elif score >= 60: level = "HIGH"
    elif score >= 30: level = "MEDIUM"
    else: level = "LOW"

    # Category breakdown
    categories = {}
    for cat in ["secrets", "code_vulnerabilities", "cicd", "dependencies"]:
        cat_findings = [f for f in findings if f["category"] == cat]
        cat_raw = sum(SEVERITY_WEIGHTS.get(f["severity"], 0) for f in cat_findings)
        categories[cat] = {"score": min(cat_raw, 100), "count": len(cat_findings)}

    # Severity summary
    summary = {
        "total_findings": len(findings),
        "critical": len([f for f in findings if f["severity"] == "CRITICAL"]),
        "high": len([f for f in findings if f["severity"] == "HIGH"]),
        "medium": len([f for f in findings if f["severity"] == "MEDIUM"]),
        "low": len([f for f in findings if f["severity"] == "LOW"]),
    }

    return {"risk_score": score, "risk_level": level, "summary": summary, "category_scores": categories}
```

---

## RUNNING THE BACKEND

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Server runs on `http://localhost:8000`. API docs at `http://localhost:8000/docs`.
