PENALTY = {"HIGH": 10, "MEDIUM": 5, "LOW": 1}


def quality_score(issues: list[dict]) -> int:
    total = sum(PENALTY.get(issue["severity"], 0) for issue in issues)
    return max(0, 100 - total)