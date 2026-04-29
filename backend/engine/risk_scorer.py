"""
SecureShip — Risk Scoring Engine
Calculates composite risk scores from scan findings.
"""


SEVERITY_WEIGHTS = {
    "CRITICAL": 25,
    "HIGH": 15,
    "MEDIUM": 8,
    "LOW": 3
}


def calculate_score(findings: list) -> dict:
    """
    Calculate a composite risk score from all findings.
    Returns risk_score (0-100), risk_level, summary, and category breakdown.
    """
    # Overall score
    raw_score = sum(SEVERITY_WEIGHTS.get(f.get("severity", "LOW"), 0) for f in findings)
    score = min(raw_score, 100)

    # Risk level
    if score >= 80:
        level = "CRITICAL"
    elif score >= 60:
        level = "HIGH"
    elif score >= 30:
        level = "MEDIUM"
    else:
        level = "LOW"

    # Severity summary
    summary = {
        "total_findings": len(findings),
        "critical": len([f for f in findings if f.get("severity") == "CRITICAL"]),
        "high": len([f for f in findings if f.get("severity") == "HIGH"]),
        "medium": len([f for f in findings if f.get("severity") == "MEDIUM"]),
        "low": len([f for f in findings if f.get("severity") == "LOW"]),
    }

    # Category breakdown
    category_scores = {}
    for cat in ["secrets", "code_vulnerabilities", "cicd", "dependencies", "git_history"]:
        cat_findings = [f for f in findings if f.get("category") == cat]
        cat_raw = sum(SEVERITY_WEIGHTS.get(f.get("severity", "LOW"), 0) for f in cat_findings)
        category_scores[cat] = {
            "score": min(cat_raw, 100),
            "count": len(cat_findings)
        }

    return {
        "risk_score": score,
        "risk_level": level,
        "summary": summary,
        "category_scores": category_scores
    }
