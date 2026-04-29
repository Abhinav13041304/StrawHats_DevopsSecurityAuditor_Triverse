"""
SecureShip — Breach Cost Estimator
Estimates potential financial impact based on IBM Cost of Data Breach Report 2024.
"""

# Based on IBM Cost of a Data Breach Report 2024
# Average cost: $4.88M globally, $9.36M in US
COST_PER_RECORD = 165  # USD per compromised record
BASE_COSTS = {
    "detection": 1_580_000,    # Detection & escalation
    "notification": 370_000,   # Notification costs
    "response": 1_580_000,     # Post-breach response
    "lost_business": 1_470_000 # Lost business cost
}

SEVERITY_MULTIPLIERS = {
    "CRITICAL": 1.8,
    "HIGH": 1.3,
    "MEDIUM": 0.8,
    "LOW": 0.3
}

CATEGORY_RISK_WEIGHTS = {
    "secrets": 2.0,       # Direct credential exposure = highest risk
    "code_vulnerabilities": 1.5,
    "git_history": 1.8,   # Historical leaks often unrotated
    "cicd": 1.2,
    "dependencies": 1.0
}


def estimate_breach_cost(findings: list, risk_score: int) -> dict:
    """Estimate potential breach cost based on findings."""
    if not findings:
        return {"estimated_min": 0, "estimated_max": 0, "risk_factors": [], "methodology": "IBM Cost of Data Breach Report 2024"}

    # Calculate weighted severity score
    severity_score = sum(SEVERITY_MULTIPLIERS.get(f.get("severity", "LOW"), 0.3) for f in findings)
    
    # Category diversity multiplier (more categories = broader attack surface)
    categories_hit = len(set(f.get("category") for f in findings))
    diversity_mult = 1 + (categories_hit - 1) * 0.15

    # Category-weighted risk
    cat_risk = sum(CATEGORY_RISK_WEIGHTS.get(f.get("category", ""), 1.0) for f in findings) / max(len(findings), 1)
    
    # Risk score factor (0-100 mapped to 0.3-2.0)
    risk_factor = 0.3 + (risk_score / 100) * 1.7

    # Estimate records at risk (based on typical app database sizes)
    estimated_records = int(10000 * risk_factor * cat_risk)
    
    # Calculate costs
    record_cost = estimated_records * COST_PER_RECORD
    base_cost = sum(BASE_COSTS.values())
    
    # Apply multipliers
    total_min = int((base_cost * 0.4 + record_cost * 0.3) * risk_factor * 0.6)
    total_max = int((base_cost * 0.8 + record_cost * 0.7) * risk_factor * diversity_mult)

    # Ensure reasonable range
    total_min = max(total_min, 50_000)
    total_max = max(total_max, total_min * 2)

    # Key risk factors
    risk_factors = []
    crit_count = len([f for f in findings if f.get("severity") == "CRITICAL"])
    if crit_count > 0:
        risk_factors.append(f"{crit_count} critical vulnerabilities dramatically increase breach probability")
    
    secret_count = len([f for f in findings if f.get("category") == "secrets"])
    if secret_count > 0:
        risk_factors.append(f"{secret_count} exposed secrets provide direct access to systems")
    
    git_count = len([f for f in findings if f.get("category") == "git_history"])
    if git_count > 0:
        risk_factors.append(f"{git_count} historical secrets in git (likely never rotated)")
    
    if categories_hit >= 4:
        risk_factors.append(f"Vulnerabilities span {categories_hit} categories — broad attack surface")

    return {
        "estimated_min": total_min,
        "estimated_max": total_max,
        "estimated_records_at_risk": estimated_records,
        "currency": "USD",
        "risk_factors": risk_factors,
        "methodology": "Based on IBM Cost of Data Breach Report 2024 ($4.88M average)"
    }
