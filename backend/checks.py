import ast
from collections import Counter

from analyzer import run_bandit


def defined_names(code: str) -> set[str]:
    kinds = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    return {node.name for node in ast.walk(ast.parse(code)) if isinstance(node, kinds)}


def count_issues(code: str) -> Counter:
    return Counter((item["severity"], item["message"]) for item in run_bandit(code))


def check_fix(original: str, fixed: str, message: str) -> list[str]:
    """Return the reasons a fix failed. An empty list means it passed."""
    try:
        compile(fixed, "fixed.py", "exec")
    except (SyntaxError, ValueError):
        return ["The fixed code has a syntax error."]

    problems = []
    if fixed.count("nosec") > original.count("nosec"):
        problems.append("The fix hides warnings instead of solving them.")
    if defined_names(original) - defined_names(fixed):
        problems.append("The fix removed a function or class.")

    before = count_issues(original)
    after = count_issues(fixed)

    def total(counts: Counter) -> int:
        return sum(n for (_, text), n in counts.items() if text == message)

    if total(after) >= total(before):
        problems.append("The original warning is still there.")
    if any(severity != "LOW" for severity, _ in after - before):
        problems.append("The fix adds a new serious warning.")

    return problems