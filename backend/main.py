from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from analyzer import run_bandit, run_radon

app = FastAPI(title="Code Review Platform")


class CodeRequest(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)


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
