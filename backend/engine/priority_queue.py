"""
SecureShip — Remediation Priority Engine
Creates a smart priority queue: what to fix first for maximum security improvement.
"""

CATEGORY_FIX_EFFORT = {
    "secrets": {"effort": "LOW", "time": "5-15 min", "description": "Rotate credential and move to env vars"},
    "code_vulnerabilities": {"effort": "MEDIUM", "time": "30-60 min", "description": "Refactor code to use safe patterns"},
    "cicd": {"effort": "LOW", "time": "10-20 min", "description": "Update CI/CD configuration files"},
    "dependencies": {"effort": "LOW", "time": "5-10 min", "description": "Run npm audit fix or update package versions"},
    "git_history": {"effort": "HIGH", "time": "1-2 hours", "description": "Rotate credentials + purge git history with BFG"},
}

SEVERITY_IMPACT = {"CRITICAL": 10, "HIGH": 7, "MEDIUM": 4, "LOW": 1}


def generate_priority_queue(findings: list) -> list:
    """Generate prioritized remediation actions."""
    # Group findings by remediation action
    action_groups = {}
    for f in findings:
        # Group by category + title pattern
        key = f"{f.get('category', '')}:{f.get('title', '').split('(')[0].strip()}"
        if key not in action_groups:
            action_groups[key] = {
                "title": f.get("title", ""),
                "category": f.get("category", ""),
                "severity": f.get("severity", "LOW"),
                "findings": [],
                "files": set(),
                "remediation": f.get("remediation", ""),
            }
        action_groups[key]["findings"].append(f)
        action_groups[key]["files"].add(f.get("file_path", ""))
        # Keep highest severity
        if SEVERITY_IMPACT.get(f.get("severity", "LOW"), 0) > SEVERITY_IMPACT.get(action_groups[key]["severity"], 0):
            action_groups[key]["severity"] = f.get("severity", "LOW")

    # Score each action
    priorities = []
    for key, group in action_groups.items():
        count = len(group["findings"])
        severity_score = SEVERITY_IMPACT.get(group["severity"], 1)
        effort_info = CATEGORY_FIX_EFFORT.get(group["category"], {"effort": "MEDIUM", "time": "30 min", "description": "Review and fix"})
        
        # Priority = (impact * count) / effort
        effort_divisor = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}.get(effort_info["effort"], 2)
        priority_score = (severity_score * min(count, 10)) / effort_divisor

        priorities.append({
            "action": group["title"],
            "category": group["category"],
            "severity": group["severity"],
            "finding_count": count,
            "affected_files": list(group["files"])[:5],
            "effort": effort_info["effort"],
            "estimated_time": effort_info["time"],
            "effort_description": effort_info["description"],
            "remediation": group["remediation"],
            "priority_score": round(priority_score, 1),
            "impact": f"Fixes {count} finding{'s' if count > 1 else ''}, eliminates {group['severity']} risk"
        })

    # Sort by priority score (highest first)
    priorities.sort(key=lambda x: x["priority_score"], reverse=True)
    
    # Add rank
    for i, p in enumerate(priorities):
        p["rank"] = i + 1

    return priorities[:10]  # Top 10 actions
