import ast
import subprocess
import tempfile
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2] / "secmutbench"
IMAGE = "review-sandbox"


def load_conftest() -> str:
    """Read the benchmark's test setup as text, without running the file."""
    source = (BENCH / "evaluation" / "conftest_template.py").read_text(encoding="utf-8")
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and node.targets[0].id == "CONFTEST_TEMPLATE":
            return ast.literal_eval(node.value)
    raise RuntimeError("CONFTEST_TEMPLATE not found.")


CONFTEST = load_conftest()


def bind(source: Path, target: str) -> list[str]:
    return ["--mount", f"type=bind,source={source},target={target},readonly"]


def run_tests(code: str, tests: str) -> str:
    """Run tests inside a locked-down container. Returns pass, fail or error."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "target_module.py").write_text(code, encoding="utf-8")
        (work / "test_generated.py").write_text(
            "from target_module import *\n\n" + tests, encoding="utf-8"
        )
        (work / "conftest.py").write_text(CONFTEST, encoding="utf-8")

        command = [
            "docker", "run", "--rm", "--network", "none", "--read-only",
            "--tmpfs", "/tmp", "--memory", "256m", "--cpus", "1",
            "--pids-limit", "100", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--user", "1000",
            *bind(work, "/work"),
            *bind(BENCH / "evaluation", "/bench/evaluation"),
            *bind(BENCH / "operators", "/bench/operators"),
            "--workdir", "/work",
            "--env", "PYTHONPATH=/bench",
            "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "SECMUTBENCH_RESULTS_PATH=/tmp/results.json",
            IMAGE,
            "timeout", "60", "python", "-m", "pytest", "-q",
            "-p", "no:cacheprovider", "test_generated.py",
        ]
        result = subprocess.run(command, capture_output=True, timeout=120)

    return {0: "pass", 1: "fail"}.get(result.returncode, "error")