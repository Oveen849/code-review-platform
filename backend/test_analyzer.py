from analyzer import run_bandit, run_radon


def test_bandit_finds_shell_true():
    code = "import subprocess\nsubprocess.call(input(), shell=True)\n"
    issues = run_bandit(code)
    assert any(issue["severity"] == "HIGH" for issue in issues)


def test_bandit_safe_code_has_no_issues():
    assert run_bandit("total = 1 + 2\n") == []


def test_radon_counts_branches():
    code = "def check(x):\n    if x > 0:\n        return 1\n    return 0\n"
    result = run_radon(code)
    assert result[0]["complexity"] == 2