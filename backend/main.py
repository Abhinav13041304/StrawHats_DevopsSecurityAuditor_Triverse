"""
SecureShip — DevSecOps Security Auditor
Main FastAPI application with scanning, OWASP mapping, compliance, and report endpoints.
"""

# Load .env before anything else
from dotenv import load_dotenv
load_dotenv()

import time
import uuid
import re
import os
import json
import traceback
from pathlib import Path
from collections import OrderedDict
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from engine.repo_handler import clone_repo, cleanup_repo
from engine.risk_scorer import calculate_score
from engine.owasp_mapper import get_owasp_summary, map_finding_to_owasp
from engine.compliance_mapper import get_compliance_summary
from engine.attack_chain import analyze_attack_chains
from engine.breach_cost import estimate_breach_cost
from engine.priority_queue import generate_priority_queue
from scanners.secrets_scanner import scan as scan_secrets
from scanners.sast_scanner import scan as scan_sast
from scanners.cicd_scanner import scan as scan_cicd
from scanners.dependency_scanner import scan as scan_dependencies
from scanners.git_history_scanner import scan as scan_git_history


# ── Startup validation ──
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    print("⚠️  WARNING: OPENAI_API_KEY not set. AI fix endpoint will be disabled.")
else:
    print("✅ OPENAI_API_KEY loaded.")


app = FastAPI(
    title="SecureShip API",
    description="DevSecOps Security Auditor — Scan GitHub repositories for secrets, vulnerabilities, and insecure configurations.",
    version="2.0.0"
)

# ── CORS — restricted origins ──
ALLOWED_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ScanRequest(BaseModel):
    repo_url: str


class AIFixRequest(BaseModel):
    title: str
    severity: str
    file_path: str = ""
    line_number: int = 0
    cwe_id: str = ""
    description: str = ""
    code_snippet: str = ""


GITHUB_URL_PATTERN = re.compile(r"https?://github\.com/[\w.\-]+/[\w.\-]+/?$")


# ── Bounded LRU store (max 100 scans, ~20MB cap) ──
class LRUStore(OrderedDict):
    def __init__(self, maxsize=100):
        super().__init__()
        self.maxsize = maxsize
    def __setitem__(self, key, value):
        if key in self:
            self.move_to_end(key)
        super().__setitem__(key, value)
        if len(self) > self.maxsize:
            self.popitem(last=False)

scan_store = LRUStore(maxsize=100)

# ── Simple in-memory rate limiter ──
_rate_limit_map = {}  # ip -> (count, window_start)
RATE_LIMIT_MAX = 5
RATE_LIMIT_WINDOW = 60  # seconds

def check_rate_limit(client_ip: str):
    """Raise 429 if client exceeds rate limit."""
    now = time.time()
    if client_ip in _rate_limit_map:
        count, window_start = _rate_limit_map[client_ip]
        if now - window_start < RATE_LIMIT_WINDOW:
            if count >= RATE_LIMIT_MAX:
                raise HTTPException(
                    status_code=429,
                    detail=f"Rate limit exceeded. Max {RATE_LIMIT_MAX} scans per minute."
                )
            _rate_limit_map[client_ip] = (count + 1, window_start)
            return
    _rate_limit_map[client_ip] = (1, now)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "SecureShip API", "version": "2.0.0"}


@app.post("/api/scan")
async def scan_repository(request: ScanRequest, req: Request):
    """
    Scan a public GitHub repository for security vulnerabilities.
    Runs 5 scanning engines: Secrets, SAST, CI/CD, Dependencies, Git History.
    Returns OWASP Top 10 mapping and compliance analysis.
    """
    # Rate limit by client IP
    client_ip = req.client.host if req.client else "unknown"
    check_rate_limit(client_ip)

    repo_url = request.repo_url.strip().rstrip("/")

    # Validate GitHub URL
    if not GITHUB_URL_PATTERN.match(repo_url):
        raise HTTPException(
            status_code=400,
            detail="Invalid GitHub URL. Please provide a valid public repository URL (e.g., https://github.com/owner/repo)"
        )

    # Extract repo name
    parts = repo_url.replace("https://github.com/", "").replace("http://github.com/", "").split("/")
    repo_name = f"{parts[0]}/{parts[1]}" if len(parts) >= 2 else repo_url

    scan_id = str(uuid.uuid4())
    start_time = time.time()
    repo_path = None

    try:
        # Step 1: Clone the repository
        print(f"[SecureShip] Cloning {repo_url}...")
        repo_path = clone_repo(repo_url)
        print(f"[SecureShip] Clone complete. Scanning...")

        # Step 2: Run all 5 scanners
        print("[SecureShip] Running secrets scanner...")
        secrets_findings = scan_secrets(repo_path)
        print(f"[SecureShip] Secrets: {len(secrets_findings)} findings")

        print("[SecureShip] Running SAST scanner...")
        sast_findings = scan_sast(repo_path)
        print(f"[SecureShip] SAST: {len(sast_findings)} findings")

        print("[SecureShip] Running CI/CD scanner...")
        cicd_findings = scan_cicd(repo_path)
        print(f"[SecureShip] CI/CD: {len(cicd_findings)} findings")

        print("[SecureShip] Running dependency scanner...")
        dep_findings = scan_dependencies(repo_path)
        print(f"[SecureShip] Dependencies: {len(dep_findings)} findings")

        print("[SecureShip] Running git history scanner...")
        git_findings = scan_git_history(repo_path)
        print(f"[SecureShip] Git History: {len(git_findings)} findings")

        # Step 3: Combine all findings
        all_findings = secrets_findings + sast_findings + cicd_findings + dep_findings + git_findings

        # Step 4: Add OWASP mapping to each finding
        for finding in all_findings:
            finding["owasp_category"] = map_finding_to_owasp(finding)

        # Step 5: Calculate risk score
        score_result = calculate_score(all_findings)

        # Step 6: Generate OWASP Top 10 summary
        owasp_summary = get_owasp_summary(all_findings)

        # Step 7: Generate compliance summary
        compliance = get_compliance_summary(all_findings)
        
        # Step 8: Analyze attack chains
        attack_chains = analyze_attack_chains(all_findings)
        
        # Step 9: Estimate breach cost
        breach_cost = estimate_breach_cost(all_findings, score_result["risk_score"])
        
        # Step 10: Generate remediation priority queue
        priority_queue = generate_priority_queue(all_findings)

        # Step 11: Calculate duration
        duration = round(time.time() - start_time, 2)
        print(f"[SecureShip] Scan complete in {duration}s. Total findings: {len(all_findings)}, Risk: {score_result['risk_level']} ({score_result['risk_score']})")

        response_data = {
            "scan_id": scan_id,
            "repo_url": repo_url,
            "repo_name": repo_name,
            "scan_duration_seconds": duration,
            "scan_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "risk_score": score_result["risk_score"],
            "risk_level": score_result["risk_level"],
            "summary": score_result["summary"],
            "category_scores": score_result["category_scores"],
            "owasp_top_10": owasp_summary,
            "compliance": compliance,
            "attack_chains": attack_chains,
            "breach_cost": breach_cost,
            "priority_queue": priority_queue,
            "findings": all_findings
        }

        # Store for report generation
        scan_store[scan_id] = response_data

        return response_data

    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        traceback.print_exc()  # Log internally only
        raise HTTPException(status_code=500, detail="An internal error occurred during scanning. Please try again.")
    finally:
        # Always cleanup
        if repo_path:
            cleanup_repo(repo_path)


@app.post("/api/report/pdf")
async def generate_pdf_report(data: dict):
    """
    Generate a PDF security audit report from scan results.
    Accepts the full scan result JSON and returns a PDF.
    """
    try:
        from report_generator import generate_pdf
        # Sanitize repo_name to prevent path injection in filename
        repo_name = re.sub(r'[^a-zA-Z0-9_\-]', '_', data.get('repo_name', 'repo'))
        pdf_bytes = generate_pdf(data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=SecureShip_Report_{repo_name}.pdf"}
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Report generation failed. Please try again.")


@app.post("/api/ai-fix")
async def get_ai_fix(request: AIFixRequest, req: Request):
    """
    Generate an AI-powered remediation for a security finding.
    Proxies the request to OpenAI so the API key stays server-side.
    """
    if not OPENAI_API_KEY:
        raise HTTPException(status_code=503, detail="AI fix service is not configured.")

    # Rate limit AI requests too
    client_ip = req.client.host if req.client else "unknown"
    check_rate_limit(f"ai_{client_ip}")

    prompt = f"""You are a senior application security engineer. A SAST/secrets/dependency scan found the following vulnerability. Provide a concise, actionable remediation with a corrected code snippet if applicable.

**Title:** {request.title}
**Severity:** {request.severity}
**File:** {request.file_path}{(':' + str(request.line_number)) if request.line_number > 0 else ''}
**CWE:** {request.cwe_id or 'N/A'}
**Description:** {request.description}
{('**Vulnerable Code:**' + chr(10) + '```' + chr(10) + request.code_snippet + chr(10) + '```') if request.code_snippet else ''}

Respond with:
1. A brief explanation of why this is dangerous (2-3 sentences)
2. The exact fix (corrected code or configuration change)
3. Any additional hardening recommendations (1-2 bullet points)"""

    try:
        import urllib.request
        import json as _json

        req_data = _json.dumps({
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 600,
            "temperature": 0.3,
        }).encode()

        http_req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=req_data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {OPENAI_API_KEY}",
            },
        )
        with urllib.request.urlopen(http_req, timeout=30) as resp:
            result = _json.loads(resp.read())
            return {"fix": result["choices"][0]["message"]["content"]}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=502, detail="AI service temporarily unavailable.")


@app.get("/api/badge/{owner}/{repo}")
async def get_security_badge(owner: str, repo: str):
    """
    Returns an SVG badge representing the security score of the repository.
    Searches the in-memory store for the latest scan of this repo.
    """
    repo_name = f"{owner}/{repo}"
    
    # Find the most recent scan for this repo
    latest_scan = None
    for scan_id, data in scan_store.items():
        if data["repo_name"] == repo_name:
            if not latest_scan or data["scan_timestamp"] > latest_scan["scan_timestamp"]:
                latest_scan = data
                
    if not latest_scan:
        # Default badge if not scanned
        svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="130" height="20">
            <linearGradient id="b" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>
            <mask id="a"><rect width="130" height="20" rx="3" fill="#fff"/></mask>
            <g mask="url(#a)"><path fill="#555" d="M0 0h75v20H0z"/><path fill="#9f9f9f" d="M75 0h55v20H75z"/><path fill="url(#b)" d="M0 0h130v20H0z"/></g>
            <g fill="#fff" text-anchor="middle" font-family="DejaVu Sans,Verdana,Geneva,sans-serif" font-size="11">
                <text x="37.5" y="15" fill="#010101" fill-opacity=".3">secureship</text>
                <text x="37.5" y="14">secureship</text>
                <text x="101.5" y="15" fill="#010101" fill-opacity=".3">unscanned</text>
                <text x="101.5" y="14">unscanned</text>
            </g>
        </svg>'''
        return Response(content=svg, media_type="image/svg+xml")

    # Generate badge based on score
    score = latest_scan["risk_score"]
    level = latest_scan["risk_level"]
    
    # Map level to color
    color_map = {
        "CRITICAL": "#e05d44",  # Red
        "HIGH": "#fe7d37",      # Orange
        "MEDIUM": "#dfb317",    # Yellow
        "LOW": "#4c1"           # Green
    }
    color = color_map.get(level, "#9f9f9f")
    
    text_right = f"{level} ({score}/100)"
    
    # Simple calculation for width based on text length
    right_width = max(len(text_right) * 7 + 10, 55)
    total_width = 75 + right_width
    
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="20">
        <linearGradient id="b" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>
        <mask id="a"><rect width="{total_width}" height="20" rx="3" fill="#fff"/></mask>
        <g mask="url(#a)"><path fill="#555" d="M0 0h75v20H0z"/><path fill="{color}" d="M75 0h{right_width}v20H75z"/><path fill="url(#b)" d="M0 0h{total_width}v20H0z"/></g>
        <g fill="#fff" text-anchor="middle" font-family="DejaVu Sans,Verdana,Geneva,sans-serif" font-size="11">
            <text x="37.5" y="15" fill="#010101" fill-opacity=".3">secureship</text>
            <text x="37.5" y="14">secureship</text>
            <text x="{75 + right_width/2}" y="15" fill="#010101" fill-opacity=".3">{text_right}</text>
            <text x="{75 + right_width/2}" y="14">{text_right}</text>
        </g>
    </svg>'''
    
    return Response(content=svg, media_type="image/svg+xml")


# Serve frontend static files
FRONTEND_DIR = Path(__file__).parent.parent / "frontend" / "dist"
if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="static")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve the React SPA for any non-API route."""
        file_path = FRONTEND_DIR / full_path
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))
        return FileResponse(str(FRONTEND_DIR / "index.html"))


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    print(f"🛡️  SecureShip v2.0 starting on http://localhost:{port}")
    print(f"📄 API docs: http://localhost:{port}/docs")
    uvicorn.run(app, host="0.0.0.0", port=port)
