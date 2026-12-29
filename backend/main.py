from urllib.error import HTTPError, URLError

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from analyzer import run_bandit, run_radon
from github_scanner import scan_repository

app = FastAPI(title="Code Review Platform")


class CodeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)


class RepoRequest(BaseModel):
    repo_url: str = Field(min_length=1, max_length=300)


@app.get("/api/health")
def health():
    return {"status": "ok", "message": "Backend is running"}


@app.post("/api/analyze")
def analyze(request: CodeRequest):
    try:
        complexity = run_radon(request.code)
        issues = run_bandit(request.code)
    except (SyntaxError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {"issues": issues, "complexity": complexity}


@app.post("/api/scans")
def scan(request: RepoRequest):
    try:
        return scan_repository(request.repo_url)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except HTTPError as error:
        detail = f"GitHub returned error {error.code}. Check that the repository is public."
        raise HTTPException(status_code=502, detail=detail)
    except URLError:
        raise HTTPException(status_code=502, detail="Could not connect to GitHub.")