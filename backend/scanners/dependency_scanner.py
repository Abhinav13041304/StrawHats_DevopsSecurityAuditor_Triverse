"""
SecureShip — Dependency Vulnerability Scanner
Checks package manifests against a bundled database of known vulnerable package versions.
"""

import os
import re
import uuid
from engine.repo_handler import get_all_files


# Bundled vulnerability database for demo
VULNERABLE_PACKAGES = {
    "npm": {
        "lodash": {"below": "4.17.21", "severity": "CRITICAL", "cve": "CVE-2021-23337", "desc": "Command Injection in lodash"},
        "express": {"below": "4.19.2", "severity": "HIGH", "cve": "CVE-2024-29041", "desc": "Open Redirect vulnerability"},
        "jsonwebtoken": {"below": "9.0.0", "severity": "HIGH", "cve": "CVE-2022-23529", "desc": "Insecure key handling allows JWT forgery"},
        "axios": {"below": "1.6.0", "severity": "MEDIUM", "cve": "CVE-2023-45857", "desc": "CSRF token exposure via cross-site requests"},
        "minimatch": {"below": "3.1.2", "severity": "HIGH", "cve": "CVE-2022-3517", "desc": "ReDoS (Regular Expression Denial of Service)"},
        "node-fetch": {"below": "2.6.7", "severity": "HIGH", "cve": "CVE-2022-0235", "desc": "Information exposure through redirect"},
        "tar": {"below": "6.2.1", "severity": "HIGH", "cve": "CVE-2024-28863", "desc": "Denial of Service via crafted tar file"},
        "qs": {"below": "6.11.0", "severity": "HIGH", "cve": "CVE-2022-24999", "desc": "Prototype pollution vulnerability"},
        "semver": {"below": "7.5.2", "severity": "MEDIUM", "cve": "CVE-2022-25883", "desc": "ReDoS in semver range parsing"},
        "underscore": {"below": "1.13.6", "severity": "CRITICAL", "cve": "CVE-2021-23358", "desc": "Arbitrary code execution via template"},
        "moment": {"below": "2.29.4", "severity": "HIGH", "cve": "CVE-2022-31129", "desc": "ReDoS in string parsing"},
        "shell-quote": {"below": "1.7.3", "severity": "CRITICAL", "cve": "CVE-2021-42740", "desc": "Command injection via unescaped input"},
    },
    "pip": {
        "django": {"below": "4.2.11", "severity": "HIGH", "cve": "CVE-2024-27351", "desc": "ReDoS in django.utils.text.Truncator"},
        "flask": {"below": "2.3.2", "severity": "MEDIUM", "cve": "CVE-2023-30861", "desc": "Session cookie exposure on redirect"},
        "requests": {"below": "2.32.0", "severity": "MEDIUM", "cve": "CVE-2024-35195", "desc": "Certificate verification bypass on redirect"},
        "pyyaml": {"below": "6.0.1", "severity": "CRITICAL", "cve": "CVE-2020-14343", "desc": "Arbitrary code execution via yaml.load()"},
        "cryptography": {"below": "42.0.0", "severity": "HIGH", "cve": "CVE-2023-49083", "desc": "NULL pointer dereference in PKCS7 parsing"},
        "pillow": {"below": "10.2.0", "severity": "HIGH", "cve": "CVE-2023-50447", "desc": "Arbitrary code execution in ImageMath.eval"},
        "jinja2": {"below": "3.1.3", "severity": "MEDIUM", "cve": "CVE-2024-22195", "desc": "Cross-site scripting in xmlattr filter"},
        "werkzeug": {"below": "3.0.1", "severity": "HIGH", "cve": "CVE-2023-46136", "desc": "Denial of Service in multipart parser"},
        "urllib3": {"below": "2.0.7", "severity": "MEDIUM", "cve": "CVE-2023-45803", "desc": "Request body leakage on redirect"},
        "setuptools": {"below": "70.0.0", "severity": "MEDIUM", "cve": "CVE-2024-6345", "desc": "Remote code execution via package URL"},
        "certifi": {"below": "2023.7.22", "severity": "LOW", "cve": "CVE-2023-37920", "desc": "Removal of e-Tugra root certificate"},
        "sqlalchemy": {"below": "2.0.25", "severity": "MEDIUM", "cve": "CVE-2024-26130", "desc": "SQL injection in specific ORM patterns"},
    }
}


def _parse_version(version_str: str) -> tuple:
    """Parse a version string into a comparable tuple."""
    # Remove leading operators
    version_str = re.sub(r'^[~^>=<!\s]+', '', version_str.strip())
    # Extract just numbers
    parts = re.findall(r'\d+', version_str)
    if not parts:
        return (0, 0, 0)
    # Pad to 3 parts
    while len(parts) < 3:
        parts.append('0')
    return tuple(int(p) for p in parts[:3])


def _is_vulnerable(installed_version: str, safe_version: str) -> bool:
    """Check if installed version is below the safe version."""
    try:
        installed = _parse_version(installed_version)
        safe = _parse_version(safe_version)
        return installed < safe
    except (ValueError, TypeError):
        return False


def _scan_package_json(file_info: dict) -> list:
    """Scan a package.json file for vulnerable npm dependencies."""
    findings = []
    try:
        import json
        data = json.loads(file_info["content"])

        all_deps = {}
        for dep_key in ["dependencies", "devDependencies", "peerDependencies"]:
            if dep_key in data and isinstance(data[dep_key], dict):
                all_deps.update(data[dep_key])

        for pkg_name, version in all_deps.items():
            # Check for unpinned
            if version in ["*", "latest", ""]:
                findings.append({
                    "id": str(uuid.uuid4()),
                    "category": "dependencies",
                    "severity": "LOW",
                    "title": f"Unpinned Dependency: {pkg_name}",
                    "description": f"Package '{pkg_name}' has no version constraint ('{version}'), which may install insecure versions.",
                    "file_path": file_info["path"],
                    "line_number": 0,
                    "code_snippet": f'"{pkg_name}": "{version}"',
                    "remediation": f"Pin {pkg_name} to a specific version: \"{pkg_name}\": \"x.y.z\"",
                    "cwe_id": "CWE-1104"
                })
                continue

            # Check against known vulnerabilities
            if pkg_name.lower() in VULNERABLE_PACKAGES["npm"]:
                vuln = VULNERABLE_PACKAGES["npm"][pkg_name.lower()]
                if _is_vulnerable(version, vuln["below"]):
                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "dependencies",
                        "severity": vuln["severity"],
                        "title": f"Vulnerable Package: {pkg_name} ({vuln['cve']})",
                        "description": f"{vuln['desc']}. Installed: {version}, Safe: >={vuln['below']}",
                        "file_path": file_info["path"],
                        "line_number": 0,
                        "code_snippet": f'"{pkg_name}": "{version}"',
                        "remediation": f"Update {pkg_name} to version {vuln['below']} or later: npm install {pkg_name}@latest",
                        "cwe_id": "CWE-1104"
                    })
    except (json.JSONDecodeError, KeyError):
        pass

    return findings


def _scan_requirements_txt(file_info: dict) -> list:
    """Scan a requirements.txt file for vulnerable Python packages."""
    findings = []
    lines = file_info["content"].split("\n")

    for line_num, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith('#') or stripped.startswith('-'):
            continue

        # Parse package==version or package>=version
        match = re.match(r'^([A-Za-z0-9_-]+)\s*[=<>!~]+\s*([0-9][A-Za-z0-9._-]*)', stripped)
        if match:
            pkg_name = match.group(1).lower()
            version = match.group(2)

            if pkg_name in VULNERABLE_PACKAGES["pip"]:
                vuln = VULNERABLE_PACKAGES["pip"][pkg_name]
                if _is_vulnerable(version, vuln["below"]):
                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "dependencies",
                        "severity": vuln["severity"],
                        "title": f"Vulnerable Package: {pkg_name} ({vuln['cve']})",
                        "description": f"{vuln['desc']}. Installed: {version}, Safe: >={vuln['below']}",
                        "file_path": file_info["path"],
                        "line_number": line_num,
                        "code_snippet": stripped,
                        "remediation": f"Update {pkg_name} to version {vuln['below']} or later: pip install {pkg_name}>={vuln['below']}",
                        "cwe_id": "CWE-1104"
                    })
        else:
            # Package without version constraint
            pkg_only = re.match(r'^([A-Za-z0-9_-]+)\s*$', stripped)
            if pkg_only:
                findings.append({
                    "id": str(uuid.uuid4()),
                    "category": "dependencies",
                    "severity": "LOW",
                    "title": f"Unpinned Dependency: {pkg_only.group(1)}",
                    "description": f"Package '{pkg_only.group(1)}' has no version constraint, which may install insecure versions.",
                    "file_path": file_info["path"],
                    "line_number": line_num,
                    "code_snippet": stripped,
                    "remediation": f"Pin to a specific version: {pkg_only.group(1)}==x.y.z",
                    "cwe_id": "CWE-1104"
                })

    return findings


def scan(repo_path: str) -> list:
    """Scan dependency manifests for known vulnerabilities."""
    findings = []
    files = get_all_files(repo_path)

    for file_info in files:
        filename = os.path.basename(file_info["path"])

        if filename == "package.json":
            findings.extend(_scan_package_json(file_info))
        elif filename == "requirements.txt":
            findings.extend(_scan_requirements_txt(file_info))

    return findings
