# SecureShip — MASTER BUILD BLUEPRINT

> **Give this file + IMPLEMENTATION_PLAN_BACKEND.md + IMPLEMENTATION_PLAN_FRONTEND.md to any AI coding assistant. It will build the entire project from scratch.**

---

## WHAT IS THIS PROJECT?

**SecureShip** is a web-based **DevSecOps Security Auditor** built for the TRIVERSE Hackathon 2026 (Cybersecurity Domain, Problem Statement #3).

**The problem it solves:** Developers push code with hardcoded secrets, vulnerabilities, insecure CI/CD configs, and compromised dependencies — all of which lead to data breaches. There is no single tool that scans ALL of these in one click.

**What SecureShip does:** You paste a public GitHub repository URL. SecureShip clones it, runs 4 specialized security scanning engines simultaneously, calculates a composite risk score, and displays everything on a stunning real-time cybersecurity dashboard with actionable fix recommendations.

**One URL → Complete Security Audit.**

---

## THE 4 SCANNING ENGINES

### Engine 1: Secrets Scanner (Bug Hunting for Leaked Credentials)
- Finds hardcoded API keys, passwords, tokens, private keys, database URLs
- Uses 20+ regex patterns for known secret formats (AWS, GitHub, Stripe, Slack, etc.)
- Uses Shannon entropy analysis to catch unknown/custom secrets (high-randomness strings)
- Reports exact file path, line number, and the exposed secret (masked in output)

### Engine 2: SAST — Static Application Security Testing (Extreme Bug Audit)
- Finds code-level security bugs WITHOUT running the code
- Detects: SQL Injection, Cross-Site Scripting (XSS), Command Injection, Insecure Deserialization, Weak Cryptography (MD5/SHA1), Path Traversal, Debug Mode Left On, CORS Misconfiguration, Hardcoded IPs
- Supports Python, JavaScript, Java, Go, PHP files
- Each finding includes CWE ID (Common Weakness Enumeration) for industry-standard classification
- Provides exact remediation: what line to change and how to fix it

### Engine 3: CI/CD Configuration Auditor (Pipeline Security Audit)
- Scans GitHub Actions workflows, Dockerfiles, docker-compose, Jenkinsfiles
- Finds: overly permissive permissions, unpinned action versions (supply chain risk), dangerous pull_request_target triggers, secrets leaked in echo commands, containers running as root, secret files copied into Docker images, use of :latest tags
- This is what makes SecureShip unique — most tools ignore CI/CD configs entirely

### Engine 4: Dependency Vulnerability Scanner (Known Bug Database)
- Parses package.json (Node.js) and requirements.txt (Python)
- Checks against a bundled database of known vulnerable package versions with CVE IDs
- Covers critical packages: lodash, express, jsonwebtoken, axios, django, flask, requests, pyyaml, cryptography, pillow, jinja2
- Flags unpinned dependencies (no version specified) as a risk

---

## WHAT THE USER SEES (THE EXPERIENCE)

### Step 1: Landing Screen
- Dark cyberpunk-themed interface with the SecureShip logo
- A single input field: "Paste a GitHub repository URL"
- A glowing "Scan Repository" button
- Clean, premium, intimidating — like a hacker's command center

### Step 2: Scanning Animation
- After clicking scan, a full-screen scanning animation plays
- Phases cycle every 2 seconds:
  - "Cloning repository..."
  - "Scanning for exposed secrets..."
  - "Analyzing code for vulnerabilities..."
  - "Auditing CI/CD configurations..."
  - "Checking dependency security..."
  - "Calculating risk score..."
- Pulsing glow effects, scanning line animation
- This runs while the backend actually scans the repo (typically 5-30 seconds)

### Step 3: Results Dashboard
- **Risk Gauge:** Animated SVG circle showing score 0-100, colored by severity (green→yellow→orange→red), with pulsing glow
- **Stats Bar:** 4 cards showing Total Findings, Critical count (red), High count (orange), Medium count (yellow)
- **Category Breakdown:** 4 horizontal progress bars showing score per category (Secrets, Code, CI/CD, Dependencies)
- **Findings Panel:** Scrollable list of every vulnerability found, with:
  - Severity filter buttons (Critical/High/Medium/Low)
  - Category filter dropdown
  - Search box
  - Each finding is a card showing: severity badge, title, file path, line number, code snippet, and expandable remediation advice

---

## HOW TO BUILD IT (STEP BY STEP)

### Prerequisites
- Node.js 18+ installed
- Python 3.11+ installed
- Git installed
- A code editor

### Step 1: Create Project Structure
```
mkdir secureship
cd secureship
mkdir -p backend/scanners backend/engine backend/rules
```

### Step 2: Build Backend (Python FastAPI)
- Follow IMPLEMENTATION_PLAN_BACKEND.md exactly
- Create every file listed in the folder structure
- Install dependencies: `cd backend && pip install -r requirements.txt`
- The backend is a single FastAPI app with one main endpoint: POST /api/scan
- It clones the repo, runs all 4 scanners, scores results, returns JSON
- Test: `python main.py` → server on http://localhost:8000
- Verify: `curl -X POST http://localhost:8000/api/scan -H "Content-Type: application/json" -d '{"repo_url":"https://github.com/OWASP/NodeGoat"}'`

### Step 3: Build Frontend (React + Vite)
- Follow IMPLEMENTATION_PLAN_FRONTEND.md exactly
- Initialize: `npx -y create-vite@latest frontend -- --template react`
- Build every component listed in the plan
- The frontend calls POST /api/scan and renders the response
- Test: `cd frontend && npm run dev` → app on http://localhost:5173

### Step 4: Create Test Repository
- Create a GitHub repo called `secureship-test-target`
- Add intentionally vulnerable files (listed in IMPLEMENTATION_PLAN_FRONTEND.md under "CREATE A TEST REPO")
- This guarantees findings across ALL 4 categories for a reliable demo

### Step 5: End-to-End Test
- Start backend: `cd backend && python main.py`
- Start frontend: `cd frontend && npm run dev`
- Open http://localhost:5173
- Paste the test repo URL
- Verify: all 4 categories show findings, risk score is HIGH/CRITICAL, remediation is visible

---

## TECH STACK SUMMARY

| Component | Technology | Why |
|-----------|-----------|-----|
| Frontend framework | React 18 + Vite | Fast dev, component-based |
| Styling | Vanilla CSS | Full control, cyberpunk theme |
| Font | Inter (UI) + JetBrains Mono (code) | Professional + monospace for snippets |
| Backend framework | Python FastAPI | Async, auto-docs, fast |
| Git operations | GitPython | Clone repos programmatically |
| Secret detection | Custom regex + entropy | Same approach as Gitleaks |
| SAST | Pattern matching per language | Same approach as Semgrep |
| CI/CD analysis | YAML/Dockerfile parsing | Custom rule engine |
| Dependency check | Bundled CVE database | Offline, no API needed |
| Risk scoring | Custom weighted algorithm | Severity × count, capped at 100 |

---

## DESIGN SPECIFICATIONS

### Color Palette
- Background: #0a0e1a (deep navy black)
- Cards: rgba(17, 24, 39, 0.8) with backdrop-filter blur
- Accent: #00f0ff (electric cyan)
- Purple: #7b61ff
- Critical: #ff3366 (neon red)
- High: #ff6b35 (orange)
- Medium: #ffaa00 (amber)
- Low/Success: #00ff88 (matrix green)
- Text primary: #e0e6f0
- Text secondary: #8892b0

### Design Style
- Dark mode cybersecurity command center aesthetic
- Glassmorphism cards (semi-transparent with blur)
- Animated gradient borders on hover
- Neon glow effects on interactive elements
- Smooth transitions (0.3s ease) on everything
- Staggered fade-in-up animations for findings list

---

## SECURITY AUDIT CAPABILITIES (FULL LIST)

### Secrets Detection (20+ types)
1. AWS Access Keys (AKIA pattern)
2. AWS Secret Keys
3. GitHub Personal Access Tokens (ghp_, gho_, ghu_, ghs_, ghr_)
4. Generic API Keys (api_key, apikey patterns)
5. Generic Passwords/Secrets
6. RSA Private Keys (BEGIN RSA PRIVATE KEY)
7. SSH Private Keys (BEGIN OPENSSH PRIVATE KEY)
8. JWT Secrets
9. Database Connection Strings (mongodb://, postgres://, mysql://, redis://)
10. Slack Tokens (xoxb, xoxp, xoxa, xoxr, xoxs)
11. Stripe Secret Keys (sk_live_)
12. Google API Keys (AIza pattern)
13. Heroku API Keys
14. Discord Bot Tokens
15. Mailgun API Keys (key- pattern)
16. Twilio API Keys (SK pattern)
17. SendGrid API Keys (SG. pattern)
18. Hardcoded Passwords in config
19. Bearer Tokens
20. SSH Connection Strings
21. High-Entropy Strings (Shannon entropy > 4.5)

### Code Vulnerability Detection (10+ types)
1. SQL Injection (string concatenation in queries)
2. Cross-Site Scripting / XSS (innerHTML with user input)
3. Command Injection (os.system, subprocess, child_process.exec)
4. Insecure Deserialization (pickle.loads, yaml.load)
5. Weak Cryptography — MD5 usage
6. Weak Cryptography — SHA1 usage
7. Path Traversal (open() with user-controlled path)
8. Debug Mode Enabled in production
9. CORS Wildcard (*) configuration
10. Hardcoded IP Addresses

### CI/CD Security Checks (8+ rules)
1. Overly permissive workflow permissions (write-all)
2. Unpinned GitHub Action versions (@main, @master, @latest)
3. Dangerous pull_request_target trigger
4. Secrets echoed in run commands
5. Docker containers running as root (no USER directive)
6. Secret files COPYed into Docker images (.env, .pem, .key)
7. Privileged container mode
8. Docker :latest tag usage

### Dependency Vulnerabilities (14+ packages)
**npm:** lodash, express, jsonwebtoken, axios, minimatch, node-fetch, tar
**pip:** django, flask, requests, pyyaml, cryptography, pillow, jinja2

---

## RISK SCORING ALGORITHM

```
For each finding:
  CRITICAL → +25 points
  HIGH     → +15 points
  MEDIUM   → +8 points
  LOW      → +3 points

Total score = sum of all points (capped at 100)

Risk Level:
  0-29   → LOW (green)
  30-59  → MEDIUM (yellow)
  60-79  → HIGH (orange)
  80-100 → CRITICAL (red)
```

---

## EXPECTED OUTPUT FOR JUDGES

When we demo SecureShip at the hackathon:

1. **Live scan of a real GitHub repo** — paste URL, watch results populate
2. **Risk score of 78+ (HIGH)** — dramatic red/orange gauge animation
3. **15+ findings across all 4 categories** — secrets, code bugs, CI/CD issues, bad dependencies
4. **Click any finding** → see exact file, line, code snippet, and how to fix it
5. **Filter by severity** → show only CRITICAL findings for impact
6. **Beautiful UI** — dark cyberpunk dashboard that looks like a $10M SaaS product

The judges should walk away thinking: "This team built a real security product in 8 hours."

---

## IMPORTANT NOTES FOR THE AI BUILDING THIS

1. **Backend and frontend are SEPARATE servers.** Backend on port 8000, frontend on port 5173. Frontend calls backend via fetch API. Backend has CORS middleware allowing all origins.

2. **No database needed.** Everything is in-memory. Scan results are returned directly in the API response.

3. **No authentication needed.** This is a hackathon demo. No login, no signup.

4. **The scanning happens synchronously.** The POST /api/scan endpoint blocks until all 4 scanners complete, then returns the full result. This is fine for a demo — scans take 5-30 seconds.

5. **Use the test repo for demo.** Create a GitHub repo with intentionally vulnerable files to guarantee impressive results every time.

6. **The UI must be STUNNING.** This is a hackathon. Judges are wowed by visuals. The cyberpunk dark theme with neon accents, glassmorphism, and smooth animations is non-negotiable.

7. **Every scanner returns findings in the same format:**
```json
{
  "id": "uuid",
  "category": "secrets|code_vulnerabilities|cicd|dependencies",
  "severity": "CRITICAL|HIGH|MEDIUM|LOW",
  "title": "Human-readable title",
  "description": "What was found",
  "file_path": "relative/path/to/file",
  "line_number": 42,
  "code_snippet": "the offending line of code",
  "remediation": "How to fix this",
  "cwe_id": "CWE-XXX (optional)"
}
```

8. **Read IMPLEMENTATION_PLAN_BACKEND.md for exact regex patterns, function signatures, and API schema.**

9. **Read IMPLEMENTATION_PLAN_FRONTEND.md for exact component specs, props, state, CSS design tokens, and animations.**

10. **The final product must be a fully working prototype that scans real GitHub repos and displays real findings. No mockups. No fake data. Real scanning. Real results.**
