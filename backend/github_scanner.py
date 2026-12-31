import io
import re
import urllib.request
import zipfile

from analyzer import run_bandit, run_radon
from noise import remove_noise

MAX_ZIP_BYTES = 10_000_000
MAX_FILES = 50
MAX_FILE_BYTES = 100_000
URL_PATTERN = re.compile(r"https://github\.com/([\w-]+)/([\w.-]+?)(?:\.git)?/?")


def download_zip(repo_url: str) -> bytes:
    match = URL_PATTERN.fullmatch(repo_url.strip())
    if not match:
        raise ValueError("Use a link like https://github.com/owner/repository")

    owner, repo = match.groups()
    request = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repo}/zipball",
        headers={"User-Agent": "code-review-platform"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = response.read(MAX_ZIP_BYTES + 1)

    if len(data) > MAX_ZIP_BYTES:
        raise ValueError("Repository is too large for version 1.")
    return data


def scan_repository(repo_url: str) -> dict:
    archive = zipfile.ZipFile(io.BytesIO(download_zip(repo_url)))
    files = [item for item in archive.infolist() if item.filename.endswith(".py")]

    if len(files) > MAX_FILES:
        raise ValueError(f"Repository has more than {MAX_FILES} Python files.")

    issues, complexity, skipped = [], [], []
    hidden = 0

    for item in files:
        # Remove the top folder name that GitHub adds
        path = item.filename.split("/", 1)[-1]

        if item.file_size > MAX_FILE_BYTES:
            skipped.append(path)
            continue

        try:
            code = archive.read(item).decode("utf-8")
            file_complexity = run_radon(code)
            found = run_bandit(code)
            file_issues = remove_noise(path, found)
            hidden += len(found) - len(file_issues)
        except (SyntaxError, ValueError):
            skipped.append(path)
            continue

        issues += [{"file_path": path, **issue} for issue in file_issues]
        complexity += [{"file_path": path, **block} for block in file_complexity]

    return {
        "files_scanned": len(files) - len(skipped),
        "skipped": skipped,
        "issues": issues,
        "complexity": complexity,
        "hidden_noise": hidden,
    }