"""
SecureShip — Compliance Mapper
Maps findings to SOC 2 and ISO 27001 compliance frameworks.
"""

# SOC 2 Trust Service Criteria relevant to security findings
SOC2_CONTROLS = {
    "CC6.1": {
        "name": "Logical Access Security",
        "description": "The entity implements logical access security over protected information assets",
        "categories": ["secrets", "code_vulnerabilities"],
        "severity_threshold": ["CRITICAL", "HIGH"]
    },
    "CC6.6": {
        "name": "Security Against Threats Outside System Boundaries",
        "description": "The entity implements controls to prevent or detect threats outside system boundaries",
        "categories": ["cicd", "dependencies"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "CC6.7": {
        "name": "Data Transmission Protection",
        "description": "The entity restricts the transmission of data to authorized channels",
        "categories": ["secrets"],
        "severity_threshold": ["CRITICAL", "HIGH"]
    },
    "CC6.8": {
        "name": "Vulnerability Management",
        "description": "The entity implements controls to prevent or detect and act upon vulnerabilities",
        "categories": ["code_vulnerabilities", "dependencies"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "CC7.1": {
        "name": "Infrastructure & Software Monitoring",
        "description": "The entity monitors the infrastructure and software for vulnerabilities",
        "categories": ["code_vulnerabilities", "cicd", "dependencies", "git_history"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    },
    "CC8.1": {
        "name": "Change Management",
        "description": "The entity authorizes, designs, develops, configures, documents, tests, approves, and implements changes",
        "categories": ["cicd"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
}

# ISO 27001 Annex A controls
ISO27001_CONTROLS = {
    "A.9.2": {
        "name": "User Access Management",
        "description": "Ensure authorized user access and prevent unauthorized access to systems",
        "categories": ["secrets"],
        "severity_threshold": ["CRITICAL", "HIGH"]
    },
    "A.10.1": {
        "name": "Cryptographic Controls",
        "description": "Ensure proper and effective use of cryptography to protect confidentiality and integrity",
        "categories": ["secrets", "code_vulnerabilities"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "A.12.6": {
        "name": "Technical Vulnerability Management",
        "description": "Prevent exploitation of technical vulnerabilities in information systems",
        "categories": ["code_vulnerabilities", "dependencies"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "A.14.1": {
        "name": "Security Requirements of Information Systems",
        "description": "Ensure security is an integral part of information systems across the lifecycle",
        "categories": ["code_vulnerabilities", "cicd"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "A.14.2": {
        "name": "Security in Development & Support Processes",
        "description": "Ensure security is designed and implemented within the development lifecycle",
        "categories": ["cicd", "code_vulnerabilities"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM"]
    },
    "A.18.2": {
        "name": "Information Security Reviews",
        "description": "Ensure information security is implemented and operated in accordance with policies",
        "categories": ["secrets", "code_vulnerabilities", "cicd", "dependencies"],
        "severity_threshold": ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    },
}


def get_compliance_summary(findings: list) -> dict:
    """
    Map findings to compliance frameworks and return pass/fail status per control.
    """
    def evaluate_controls(controls_def, findings):
        results = {}
        for ctrl_id, ctrl in controls_def.items():
            violations = [
                f for f in findings
                if f.get("category") in ctrl["categories"]
                and f.get("severity") in ctrl["severity_threshold"]
            ]
            results[ctrl_id] = {
                "name": ctrl["name"],
                "description": ctrl["description"],
                "status": "fail" if len(violations) > 0 else "pass",
                "violation_count": len(violations),
            }
        return results

    soc2 = evaluate_controls(SOC2_CONTROLS, findings)
    iso27001 = evaluate_controls(ISO27001_CONTROLS, findings)

    soc2_pass = sum(1 for v in soc2.values() if v["status"] == "pass")
    iso_pass = sum(1 for v in iso27001.values() if v["status"] == "pass")

    return {
        "soc2": {
            "controls": soc2,
            "total": len(soc2),
            "passed": soc2_pass,
            "failed": len(soc2) - soc2_pass,
            "score": round(soc2_pass / len(soc2) * 100) if soc2 else 0
        },
        "iso27001": {
            "controls": iso27001,
            "total": len(iso27001),
            "passed": iso_pass,
            "failed": len(iso27001) - iso_pass,
            "score": round(iso_pass / len(iso27001) * 100) if iso27001 else 0
        }
    }
