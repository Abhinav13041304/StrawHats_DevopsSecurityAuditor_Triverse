"""
SecureShip — OWASP Top 10 Mapper
Maps CWE IDs and finding categories to OWASP Top 10 2021 categories.
"""

# OWASP Top 10 2021
OWASP_TOP_10 = {
    "A01": {"name": "Broken Access Control", "description": "Restrictions on authenticated users are not properly enforced"},
    "A02": {"name": "Cryptographic Failures", "description": "Failures related to cryptography leading to sensitive data exposure"},
    "A03": {"name": "Injection", "description": "User-supplied data is sent to an interpreter as part of a command or query"},
    "A04": {"name": "Insecure Design", "description": "Missing or ineffective security controls in application design"},
    "A05": {"name": "Security Misconfiguration", "description": "Missing security hardening or improper permissions on cloud services"},
    "A06": {"name": "Vulnerable & Outdated Components", "description": "Using components with known vulnerabilities"},
    "A07": {"name": "Identification & Authentication Failures", "description": "Weaknesses in authentication and session management"},
    "A08": {"name": "Software & Data Integrity Failures", "description": "Code and infrastructure not protecting against integrity violations"},
    "A09": {"name": "Security Logging & Monitoring Failures", "description": "Insufficient logging and monitoring enabling attacks to go undetected"},
    "A10": {"name": "Server-Side Request Forgery", "description": "Web application fetches a remote resource without validating the URL"},
}

# CWE to OWASP mapping
CWE_TO_OWASP = {
    "CWE-798": "A07",  # Hardcoded credentials → Auth failures
    "CWE-89": "A03",   # SQL Injection
    "CWE-79": "A03",   # XSS → Injection
    "CWE-78": "A03",   # Command Injection
    "CWE-502": "A08",  # Insecure Deserialization → Data Integrity
    "CWE-327": "A02",  # Weak Crypto
    "CWE-22": "A01",   # Path Traversal → Access Control
    "CWE-489": "A05",  # Debug Mode → Misconfiguration
    "CWE-942": "A05",  # CORS → Misconfiguration
    "CWE-95": "A03",   # Eval Injection
    "CWE-319": "A02",  # HTTP no TLS → Crypto Failures
    "CWE-250": "A05",  # Excessive privileges → Misconfiguration
    "CWE-1032": "A05", # CI/CD issues → Misconfiguration
    "CWE-1104": "A06", # Vulnerable components
}

# Category-based mapping fallback
CATEGORY_TO_OWASP = {
    "secrets": "A07",
    "code_vulnerabilities": "A03",
    "cicd": "A05",
    "dependencies": "A06",
}


def map_finding_to_owasp(finding: dict) -> str:
    """Map a single finding to an OWASP Top 10 category."""
    cwe = finding.get("cwe_id", "")
    if cwe in CWE_TO_OWASP:
        return CWE_TO_OWASP[cwe]
    category = finding.get("category", "")
    return CATEGORY_TO_OWASP.get(category, "A04")


def get_owasp_summary(findings: list) -> dict:
    """
    Generate OWASP Top 10 coverage summary.
    Returns a dict with each OWASP category, its finding count, and status.
    """
    owasp_counts = {k: 0 for k in OWASP_TOP_10}

    for finding in findings:
        owasp_id = map_finding_to_owasp(finding)
        if owasp_id in owasp_counts:
            owasp_counts[owasp_id] += 1

    result = {}
    for owasp_id, info in OWASP_TOP_10.items():
        count = owasp_counts[owasp_id]
        result[owasp_id] = {
            "name": info["name"],
            "description": info["description"],
            "count": count,
            "status": "fail" if count > 0 else "pass"
        }

    return result
