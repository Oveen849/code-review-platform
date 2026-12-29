import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from radon.complexity import cc_rank, cc_visit


def run_bandit(code: str) -> list[dict]:
    with tempfile.TemporaryDirectory() as folder:
        file_path = Path(folder) / "submitted.py"
        file_path.write_text(code, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "bandit", "-f", "json", "-q", str(file_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
            timeout=60,
        )

    report = json.loads(result.stdout)

    if report["errors"]:
        raise ValueError("Bandit could not read this code. Check for syntax errors.")

    return [
        {
            "line_number": item["line_number"],
            "tool": "bandit",
            "severity": item["issue_severity"],
            "message": item["issue_text"],
        }
        for item in report["results"]
    ]


def run_radon(code: str) -> list[dict]:
    return [
        {
            "name": block.name,
            "line_number": block.lineno,
            "complexity": block.complexity,
            "rank": cc_rank(block.complexity),
        }
        for block in cc_visit(code)
    ]
