# SecureShip — DevSecOps Security Auditor

TRIVERSE Hackathon 2026 | Cybersecurity Domain | Problem Statement 3

---

## Slide 1: Team Name and Member Details

### Team StrawHats

| Name | USN | Role |
|------|-----|------|
| Akshat Prajapati | 1BY23CS017 | Backend Engineer & Scanning Engine Architect |
| Abhinav Aashish | 1BY23CS006 | Frontend Engineer & UI/UX Designer |
| Biswajit Thakur | 1BY23CS043 | Security Rules Engineer & SAST Developer |
| Tamanna | 1BY23CS241 | DevOps Integration & Presentation Lead |

Institution: BMS Institute of Technology and Management, Bangalore

---

## Slide 2: Problem Statement

### The Silent Threat in Every Codebase

Modern software development moves fast — but security can't keep up.

- **80% of data breaches** involve exposed credentials or secrets hardcoded in source code
- **Over 6 million secrets** were detected on public GitHub repositories in 2023 alone
- **CI/CD pipelines** are the backbone of software delivery, yet most teams deploy code with zero security checks
- **Exposed API keys, passwords, and insecure configurations** slip into production daily, creating massive attack surfaces

The challenge: Developers lack a simple, unified tool that scans their entire development pipeline — code, secrets, CI/CD configs, and dependencies — in one place, before vulnerabilities reach production.

**Problem Statement:** Develop a security auditing tool for CI/CD pipelines that detects exposed secrets, vulnerabilities, and insecure configurations during software development. The solution should help teams integrate security into the DevOps lifecycle.

---

## Slide 3: Proposed Solution

### SecureShip — Your CI/CD Security Command Center

SecureShip is a web-based DevSecOps security auditing platform that performs comprehensive security analysis of any GitHub repository in real-time.

**How it works:**
1. User pastes a GitHub repository URL
2. SecureShip clones and analyzes the entire codebase
3. Four specialized scanning engines run simultaneously — Secrets Detection, Static Analysis (SAST), CI/CD Configuration Audit, and Dependency Vulnerability Check
4. A unified Risk Score (0–100) is computed with severity-based breakdown
5. Results are displayed on a real-time interactive dashboard with remediation guidance for every finding

**One URL. One click. Complete security visibility.**

SecureShip shifts security LEFT — catching vulnerabilities at the development stage, not after deployment when the damage is done.

---

## Slide 4: Key Features

### Core Capabilities

**1. Secrets Scanner**
- Detects 30+ types of hardcoded secrets: AWS keys, database passwords, JWT secrets, private SSH/RSA keys, API tokens (Slack, Discord, Stripe, etc.)
- Uses regex pattern matching combined with Shannon entropy analysis to minimize false positives
- Pinpoints exact file, line number, and surrounding code context

**2. Static Application Security Testing (SAST)**
- Identifies code-level vulnerabilities: SQL Injection, Cross-Site Scripting (XSS), Command Injection, Insecure Deserialization, Weak Cryptography, Path Traversal
- Supports Python, JavaScript, Java, and Go
- Language-aware pattern matching for high accuracy

**3. CI/CD Configuration Auditor**
- Analyzes GitHub Actions workflows, Dockerfiles, docker-compose files, and Jenkinsfiles
- Detects overly permissive permissions, unpinned action versions, missing secret masking, privileged container runs, and pull_request_target risks

**4. Dependency Vulnerability Scanner**
- Parses package.json, requirements.txt, pom.xml, and go.mod
- Cross-references against known CVE vulnerability databases
- Flags outdated, deprecated, or compromised packages

**5. Intelligent Risk Scoring**
- Composite risk score (0–100) calculated from severity, exploitability, and impact
- Visual breakdown by category: Secrets, Code, CI/CD, Dependencies
- Risk level classification: LOW / MEDIUM / HIGH / CRITICAL

**6. Actionable Remediation**
- Every finding includes a specific fix recommendation
- Code-level suggestions showing exactly what to change
- Links to relevant security best practices and documentation

---

## Slide 5: Technology Stack

### Built for Speed, Security, and Scale

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React 18 + Vite | Fast, responsive single-page application |
| **UI Design** | Vanilla CSS (Cyberpunk Dark Theme) | Glassmorphism effects, animated gradients, neon accents |
| **Data Visualization** | SVG + CSS Animations | Animated risk gauges, severity charts, progress indicators |
| **Backend API** | Python FastAPI | High-performance async API with automatic documentation |
| **Secrets Detection** | Custom Regex Engine + Entropy Analysis | Pattern-based and statistical secret detection |
| **SAST Engine** | AST Parsing + Pattern Matching | Language-aware vulnerability detection |
| **CI/CD Analysis** | YAML/Dockerfile Parser + Rule Engine | Configuration security assessment |
| **Git Integration** | GitHub REST API + GitPython | Repository cloning and metadata extraction |
| **Deployment** | Localhost / Vercel + Render | Instant demo deployment |

---

## Slide 6: Workflow / Architecture

### System Architecture

```
USER
  │
  ▼
┌──────────────────┐
│  React Frontend   │  ← Cyberpunk Dashboard UI
│  (Vite + CSS)     │
└────────┬─────────┘
         │ REST API
         ▼
┌──────────────────┐
│  FastAPI Backend   │  ← Orchestration Layer
└────────┬─────────┘
         │
    ┌────┼────┬────────┬──────────┐
    ▼    ▼    ▼        ▼          ▼
┌──────┐┌──────┐┌─────────┐┌───────────┐
│Secrets││ SAST ││ CI/CD   ││Dependency │
│Scanner││Engine││Analyzer ││ Scanner   │
└──┬───┘└──┬───┘└────┬────┘└─────┬─────┘
   │       │         │           │
   └───────┴────┬────┴───────────┘
                ▼
        ┌──────────────┐
        │ Risk Scoring  │  ← Composite Score Engine
        │   Engine      │
        └──────┬───────┘
               ▼
        ┌──────────────┐
        │ Remediation   │  ← Fix Recommendations
        │   Advisor     │
        └──────────────┘
```

### Scan Workflow
1. **Input** → User submits GitHub repository URL
2. **Clone** → Backend clones the repository to a temporary sandbox
3. **Parallel Scan** → All 4 scanners execute simultaneously for speed
4. **Aggregate** → Findings are collected, deduplicated, and scored
5. **Score** → Risk engine computes composite score with category breakdown
6. **Report** → Dashboard displays findings with severity, location, and remediation
7. **Cleanup** → Cloned repository is securely deleted from the sandbox

---

## Slide 7: Innovation & Uniqueness

### What Makes SecureShip Different

**1. Unified Multi-Engine Scanning**
Most security tools focus on ONE area — secrets OR code OR dependencies. SecureShip combines all four scanning engines into a single, unified platform. One scan covers your entire attack surface.

**2. Zero-Configuration Setup**
No plugins to install. No CI/CD integration required. No YAML to write. Just paste a GitHub URL and get a complete security audit in seconds. The barrier to entry is literally zero.

**3. Real-Time Visual Dashboard**
Unlike CLI-based security tools that output walls of text, SecureShip provides a premium visual command center with animated risk gauges, severity heatmaps, and interactive finding cards. Security insights are immediately understandable — even by non-security engineers.

**4. Contextual Remediation**
Every finding includes not just "what's wrong" but "how to fix it" — with specific code changes, configuration corrections, and links to security documentation. This transforms SecureShip from a scanner into a security mentor.

**5. Entropy-Based Secret Detection**
Beyond simple regex matching, SecureShip uses Shannon entropy analysis to detect high-randomness strings that look like secrets — catching custom or rotated credentials that pattern matching alone would miss.

**6. CI/CD-Native Awareness**
SecureShip understands the semantics of GitHub Actions, Dockerfiles, and pipeline configurations — not just their syntax. It detects logical security issues like the dangerous pull_request_target trigger or unpinned action versions that enable supply chain attacks.

---

## Slide 8: Feasibility

### Why This Can Be Built in 8 Hours — And Why It Works

**Technical Feasibility:**
- Built entirely with open-source, well-documented technologies (React, Python, FastAPI)
- Secrets detection via regex is a proven approach used by industry tools like Gitleaks (50K+ GitHub stars)
- SAST pattern matching is the same technique used by Semgrep, one of the fastest-growing security tools
- No external paid APIs or services required — the tool is fully self-contained
- GitHub's public REST API provides free access to repository data

**Resource Feasibility:**
- Team of 4 developers with complementary skills across frontend, backend, and security
- No hardware requirements beyond standard laptops
- No cloud infrastructure needed — runs entirely on localhost for the demo
- All dependencies are freely available via npm and pip

**Proven Approach:**
- Industry giants validate this exact market: Snyk ($8B valuation), SonarQube (20M+ developers), GitHub Advanced Security (used by Fortune 500)
- We are not inventing new security techniques — we are making existing proven techniques accessible through a unified, beautiful interface

**Development Timeline:**
| Phase | Duration | Deliverable |
|-------|----------|-------------|
| Setup & Architecture | 30 min | Project scaffold, dependencies installed |
| Core Scanning Engines | 2.5 hrs | All 4 scanners functional |
| Risk Scoring & API | 1 hr | Backend complete with endpoints |
| Frontend Dashboard | 2.5 hrs | Full UI with all components |
| Integration & Testing | 1 hr | End-to-end working prototype |
| Polish & Demo Prep | 30 min | Animations, demo script, backup recording |

---

## Slide 9: Expected Impact

### Real-World Impact at Scale

**For Developers:**
- Catch security vulnerabilities before they reach production
- Reduce time spent on manual security reviews by 80%
- Learn security best practices through contextual remediation guidance
- Zero learning curve — if you can paste a URL, you can use SecureShip

**For Organizations:**
- Prevent costly data breaches (average cost: $4.45 million per breach — IBM 2023)
- Achieve compliance with security standards (SOC2, ISO 27001, PCI-DSS)
- Shift security left, reducing remediation costs by 100x compared to production fixes
- Gain full visibility into the security posture of their entire codebase

**For the Industry:**
- Democratize DevSecOps — make enterprise-grade security accessible to startups and small teams
- Reduce the barrier to adopting security-first development practices
- Address the cybersecurity skills gap by automating expert-level security analysis

**Measurable Outcomes:**
- 30+ secret types detected automatically
- 10+ code vulnerability patterns identified
- 15+ CI/CD misconfiguration rules enforced
- Complete security audit in under 60 seconds
- Risk score with actionable breakdown for instant decision-making

---

## Slide 10: Conclusion

### SecureShip — Securing Code Before It Ships

Every line of code is a potential attack surface. Every CI/CD pipeline is a potential breach point. Every exposed secret is a ticking time bomb.

**SecureShip** is the answer to the modern DevSecOps challenge: a unified, visual, and intelligent security auditing platform that empowers developers to ship secure code — without slowing down.

**What we deliver:**
- ✅ A fully working prototype that scans real GitHub repositories
- ✅ Four specialized scanning engines covering the entire development lifecycle
- ✅ An intelligent risk scoring system with actionable remediation
- ✅ A premium, real-time security dashboard that makes security insights instantly clear

**Our vision:** Make security an enabler, not a bottleneck. SecureShip integrates seamlessly into the DevOps lifecycle, transforming security from a scary afterthought into a natural part of building software.

**Team StrawHats — TRIVERSE 2026**

---

*"Don't ship vulnerabilities. Ship with SecureShip."*
