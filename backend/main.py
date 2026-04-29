"""
SecureShip — DevSecOps Security Auditor
Main FastAPI application with the /api/scan endpoint.
"""

import time
import uuid
import re
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from engine.repo_handler import clone_repo, cleanup_repo
from engine.risk_scorer import calculate_score
from scanners.secrets_scanner import scan as scan_secrets
from scanners.sast_scanner import scan as scan_sast
from scanners.cicd_scanner import scan as scan_cicd
from scanners.dependency_scanner import scan as scan_dependencies


app = FastAPI(
    title="SecureShip API",
    description="DevSecOps Security Auditor — Scan GitHub repositories for secrets, vulnerabilities, and insecure configurations.",
    version="1.0.0"
)

# CORS — allow all origins for hackathon demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ScanRequest(BaseModel):
    repo_url: str


class ScanResponse(BaseModel):
    scan_id: str
    repo_url: str
    repo_name: str
    scan_duration_seconds: float
    risk_score: int
    risk_level: str
    summary: dict
    category_scores: dict
    findings: list


GITHUB_URL_PATTERN = re.compile(r"https?://github\.com/[\w.\-]+/[\w.\-]+/?$")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "SecureShip API"}


@app.post("/api/scan", response_model=ScanResponse)
async def scan_repository(request: ScanRequest):
    """
    Scan a public GitHub repository for security vulnerabilities.
    Runs 4 scanning engines: Secrets, SAST, CI/CD, Dependencies.
    """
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

        # Step 2: Run all 4 scanners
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

        # Step 3: Combine all findings
        all_findings = secrets_findings + sast_findings + cicd_findings + dep_findings

        # Step 4: Calculate risk score
        score_result = calculate_score(all_findings)

        # Step 5: Calculate duration
        duration = round(time.time() - start_time, 2)
        print(f"[SecureShip] Scan complete in {duration}s. Total findings: {len(all_findings)}, Risk: {score_result['risk_level']} ({score_result['risk_score']})")

        return ScanResponse(
            scan_id=scan_id,
            repo_url=repo_url,
            repo_name=repo_name,
            scan_duration_seconds=duration,
            risk_score=score_result["risk_score"],
            risk_level=score_result["risk_level"],
            summary=score_result["summary"],
            category_scores=score_result["category_scores"],
            findings=all_findings
        )

    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")
    finally:
        # Always cleanup
        if repo_path:
            cleanup_repo(repo_path)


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
    print(f"🛡️  SecureShip starting on http://localhost:{port}")
    print(f"📄 API docs: http://localhost:{port}/docs")
    uvicorn.run(app, host="0.0.0.0", port=port)
