"""
SecureShip — CI/CD Configuration Scanner
Audits GitHub Actions, Dockerfiles, docker-compose, and Jenkinsfiles for security issues.
"""

import re
import os
import uuid
from engine.repo_handler import get_all_files


CICD_RULES = [
    # GitHub Actions rules
    {
        "name": "Overly Permissive Workflow Permissions",
        "regex": r"permissions:\s*write-all",
        "file_match": lambda p: ".github/workflows" in p and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "HIGH",
        "description": "GitHub Actions workflow has write-all permissions, granting excessive access to the repository.",
        "remediation": "Use least-privilege permissions. Set specific permissions per job: permissions: { contents: read, pull-requests: write }"
    },
    {
        "name": "Unpinned GitHub Action Version",
        "regex": r"uses:\s+[\w\-\.]+/[\w\-\.]+@(master|main|latest|v\d+)\s*$",
        "file_match": lambda p: ".github/workflows" in p and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "MEDIUM",
        "description": "GitHub Action is pinned to a branch or major version tag, which is vulnerable to supply chain attacks.",
        "remediation": "Pin actions to a full SHA commit hash: uses: actions/checkout@a5ac7e51b41094c92402da3b24376905380afc29"
    },
    {
        "name": "Dangerous pull_request_target Trigger",
        "regex": r"pull_request_target",
        "file_match": lambda p: ".github/workflows" in p and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "CRITICAL",
        "description": "pull_request_target runs workflows with write permissions even for forked PRs, enabling code injection.",
        "remediation": "Use 'pull_request' trigger instead. If pull_request_target is required, never checkout the PR head code."
    },
    {
        "name": "Secrets Exposed in Echo/Log",
        "regex": r"echo\s+.*\$\{\{\s*secrets\.",
        "file_match": lambda p: ".github/workflows" in p and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "HIGH",
        "description": "Secrets are being echoed to logs, potentially exposing them in workflow run outputs.",
        "remediation": "Never echo secrets. Use '::add-mask::' to mask values or write to files securely."
    },
    {
        "name": "Workflow Triggered on All Branches",
        "regex": r"on:\s*\[?\s*push\s*\]?(?!\s*\n\s+branches)",
        "file_match": lambda p: ".github/workflows" in p and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "LOW",
        "description": "Workflow runs on push to all branches, which may waste resources and create security risks.",
        "remediation": "Restrict workflow triggers to specific branches: on: { push: { branches: [main] } }"
    },
    # Dockerfile rules
    {
        "name": "Docker Container Running as Root",
        "regex": None,  # Special handling: check if USER directive is missing
        "file_match": lambda p: p.lower().endswith("dockerfile") or p.lower().endswith(".dockerfile"),
        "severity": "MEDIUM",
        "description": "Dockerfile does not specify a non-root USER. The container will run as root by default.",
        "remediation": "Add a USER directive to run the container as a non-root user: RUN adduser -D appuser && USER appuser"
    },
    {
        "name": "Secret Files Copied into Docker Image",
        "regex": r"(?i)COPY\s+.*\.(env|pem|key|crt|p12|pfx|jks|keystore|id_rsa)",
        "file_match": lambda p: p.lower().endswith("dockerfile") or p.lower().endswith(".dockerfile"),
        "severity": "HIGH",
        "description": "Sensitive files (keys, certificates, env files) are being copied into the Docker image.",
        "remediation": "Never COPY secret files into Docker images. Use Docker secrets, build args, or mount volumes at runtime."
    },
    {
        "name": "Docker Using Latest Tag",
        "regex": r"FROM\s+\w[\w.-]*:latest",
        "file_match": lambda p: p.lower().endswith("dockerfile") or p.lower().endswith(".dockerfile"),
        "severity": "LOW",
        "description": "Docker image uses 'latest' tag which is unpredictable and may break builds.",
        "remediation": "Pin to a specific image version: FROM node:20.11-alpine"
    },
    {
        "name": "Docker ADD Instead of COPY",
        "regex": r"^ADD\s+",
        "file_match": lambda p: p.lower().endswith("dockerfile") or p.lower().endswith(".dockerfile"),
        "severity": "LOW",
        "description": "Using ADD instead of COPY. ADD has additional functionality (URL fetch, tar extraction) that can be a security risk.",
        "remediation": "Use COPY instead of ADD unless you specifically need tar extraction or URL downloading."
    },
    # docker-compose rules
    {
        "name": "Privileged Container Mode",
        "regex": r"privileged:\s*true",
        "file_match": lambda p: "docker-compose" in p.lower() and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "CRITICAL",
        "description": "Container is running in privileged mode, granting full access to the host system.",
        "remediation": "Remove 'privileged: true'. Use specific 'cap_add' capabilities if needed."
    },
    {
        "name": "Exposed Database Port",
        "regex": r"""ports:\s*\n\s*-\s*['"]?(3306|5432|27017|6379|1433)""",
        "file_match": lambda p: "docker-compose" in p.lower() and (p.endswith(".yml") or p.endswith(".yaml")),
        "severity": "MEDIUM",
        "description": "Database port is exposed to the host, potentially accessible from outside the container network.",
        "remediation": "Remove port mapping for databases or bind to localhost only: '127.0.0.1:5432:5432'"
    },
]


def scan(repo_path: str) -> list:
    """Scan CI/CD configuration files for security issues."""
    findings = []
    files = get_all_files(repo_path)

    for file_info in files:
        file_path = file_info["path"]

        for rule in CICD_RULES:
            # Check if this rule applies to this file
            if not rule["file_match"](file_path):
                continue

            # Special case: Dockerfile missing USER directive
            if rule["name"] == "Docker Container Running as Root":
                content = file_info["content"]
                if "FROM" in content and not re.search(r"^\s*USER\s+\w", content, re.MULTILINE):
                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "cicd",
                        "severity": rule["severity"],
                        "title": rule["name"],
                        "description": rule["description"],
                        "file_path": file_path,
                        "line_number": 1,
                        "code_snippet": "# No USER directive found in Dockerfile",
                        "remediation": rule["remediation"],
                        "cwe_id": "CWE-250"
                    })
                continue

            # Standard regex matching
            if rule["regex"] is None:
                continue

            lines = file_info["content"].split("\n")
            for line_num, line in enumerate(lines, 1):
                if re.search(rule["regex"], line):
                    snippet = line.strip()
                    if len(snippet) > 200:
                        snippet = snippet[:200] + "..."

                    findings.append({
                        "id": str(uuid.uuid4()),
                        "category": "cicd",
                        "severity": rule["severity"],
                        "title": rule["name"],
                        "description": rule["description"],
                        "file_path": file_path,
                        "line_number": line_num,
                        "code_snippet": snippet,
                        "remediation": rule["remediation"],
                        "cwe_id": "CWE-1032"
                    })

    return findings
