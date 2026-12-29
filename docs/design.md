# Design (v1)

## Architecture
```
React dashboard
      |
FastAPI backend ---- PostgreSQL
      |
      |-- Download public GitHub repository
      |-- Bandit and Semgrep (security, bugs)
      |-- Radon (complexity)
      |-- LLM (explanation, suggested fix)
      |-- Docker sandbox (verify fix)
```

## Database tables

scans: id, repo_url, status, score, created_at

issues: id, scan_id, file_path, line_number, tool,
severity, message, explanation, suggested_fix,
verification_status

One scan has many issues.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Check the server |
| POST | /api/scans | Start a scan |
| GET | /api/scans/{id} | Scan status and score |
| GET | /api/scans/{id}/issues | List of issues |

## Screens
1. Home: repository link box and Scan button
2. Results: score, issue list, filter by severity
3. Issue detail: code, explanation, fix, verified label

## Quality score (first version)
100 - (10 x high) - (5 x medium) - (1 x low), minimum 0

## Decisions
- No login in version 1
- Verification status: Not checked, Verified, Not verified
