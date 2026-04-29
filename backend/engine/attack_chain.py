"""
SecureShip — Attack Chain Analyzer
Chains individual findings into realistic attack scenarios.
"""

CHAIN_RULES = [
    {
        "id": "FULL_DB_COMPROMISE",
        "name": "Full Database Compromise",
        "severity": "CRITICAL",
        "icon": "💀",
        "conditions": {"categories": ["secrets"], "titles_contain": ["Database URL", "Password"]},
        "description": "Exposed database credentials allow an attacker to connect directly to the database, bypass all application-level security, and exfiltrate or modify all stored data.",
        "impact": "Complete data breach. All user data, credentials, and business data compromised.",
        "steps": [
            "Attacker discovers exposed database connection string in source code",
            "Attacker connects directly to the database using the exposed credentials",
            "Attacker dumps all collections/tables including user credentials and PII",
            "Attacker modifies or deletes data, causing integrity violations"
        ]
    },
    {
        "id": "RCE_VIA_INJECTION",
        "name": "Remote Code Execution via Injection",
        "severity": "CRITICAL",
        "icon": "🔥",
        "conditions": {"categories": ["code_vulnerabilities"], "titles_contain": ["Command Injection", "Eval Injection"]},
        "description": "Command or eval injection vulnerabilities allow an attacker to execute arbitrary system commands on the server, leading to full server compromise.",
        "impact": "Complete server takeover. Attacker gains shell access and can pivot to internal infrastructure.",
        "steps": [
            "Attacker identifies injection point in application endpoint",
            "Attacker crafts malicious payload to execute system commands",
            "Attacker establishes reverse shell for persistent access",
            "Attacker pivots to internal network and escalates privileges"
        ]
    },
    {
        "id": "CREDENTIAL_THEFT_CHAIN",
        "name": "Credential Theft & Account Takeover",
        "severity": "CRITICAL",
        "icon": "🔓",
        "conditions": {"categories": ["secrets", "code_vulnerabilities"], "titles_contain": ["Password", "API Key", "XSS", "SQL Injection"]},
        "description": "Combination of exposed credentials and injection vulnerabilities enables mass account takeover through credential stuffing or session hijacking.",
        "impact": "All user accounts compromised. Potential regulatory fines (GDPR, CCPA).",
        "steps": [
            "Attacker extracts hardcoded credentials or API keys from repository",
            "Attacker uses XSS/SQLi to steal active user sessions",
            "Attacker performs credential stuffing against other services",
            "Mass account takeover and data exfiltration"
        ]
    },
    {
        "id": "SUPPLY_CHAIN_ATTACK",
        "name": "Supply Chain Attack via CI/CD",
        "severity": "HIGH",
        "icon": "📦",
        "conditions": {"categories": ["cicd", "dependencies"]},
        "description": "Insecure CI/CD configurations combined with vulnerable dependencies create a supply chain attack vector. An attacker can inject malicious code through compromised dependencies or pipeline manipulation.",
        "impact": "Malicious code shipped to production. All downstream users affected.",
        "steps": [
            "Attacker identifies insecure CI/CD workflow (e.g., pull_request_target)",
            "Attacker exploits vulnerable dependency with known CVE",
            "Malicious code executes during build pipeline with elevated privileges",
            "Backdoor deployed to production environment"
        ]
    },
    {
        "id": "HISTORICAL_SECRET_EXPLOIT",
        "name": "Historical Secret Exploitation",
        "severity": "HIGH",
        "icon": "⏳",
        "conditions": {"categories": ["git_history"]},
        "description": "Secrets found in git history are still exploitable even if removed from current code. Attackers routinely scan public git history for rotated credentials.",
        "impact": "Previously 'deleted' credentials used to access systems. Often these credentials were never actually rotated.",
        "steps": [
            "Attacker clones public repository",
            "Attacker scans git history using tools like truffleHog or gitleaks",
            "Attacker extracts credentials from historical commits",
            "Attacker tests credentials against production services (often still valid)"
        ]
    },
    {
        "id": "DATA_EXFIL_XSS",
        "name": "Data Exfiltration via XSS",
        "severity": "HIGH",
        "icon": "🕷",
        "conditions": {"categories": ["code_vulnerabilities"], "titles_contain": ["XSS", "Cross-Site"]},
        "description": "Cross-Site Scripting vulnerabilities enable attackers to steal user cookies, session tokens, and sensitive data displayed in the browser.",
        "impact": "User session hijacking, credential theft, defacement.",
        "steps": [
            "Attacker identifies reflected or stored XSS vulnerability",
            "Attacker crafts payload to steal session cookies",
            "Attacker sends phishing link to victim users",
            "Stolen sessions used to impersonate users and access sensitive data"
        ]
    }
]


def analyze_attack_chains(findings: list) -> list:
    """Analyze findings and identify possible attack chains."""
    chains = []
    for rule in CHAIN_RULES:
        conds = rule["conditions"]
        required_cats = conds.get("categories", [])
        required_titles = conds.get("titles_contain", [])
        
        matching = [f for f in findings if f.get("category") in required_cats]
        if required_titles:
            title_matches = [f for f in matching if any(t.lower() in f.get("title", "").lower() for t in required_titles)]
            if not title_matches and not any(f.get("category") in required_cats for f in findings if f.get("category") not in ["secrets", "code_vulnerabilities"]):
                continue
            matching = title_matches if title_matches else matching
        
        if len(matching) > 0:
            chains.append({
                "id": rule["id"],
                "name": rule["name"],
                "severity": rule["severity"],
                "icon": rule["icon"],
                "description": rule["description"],
                "impact": rule["impact"],
                "attack_steps": rule["steps"],
                "evidence_count": len(matching),
                "evidence_files": list(set(f.get("file_path", "") for f in matching[:5]))
            })
    
    return chains
