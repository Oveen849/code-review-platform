from checks import check_fix

ORIGINAL = "import subprocess\n\ndef run(cmd):\n    subprocess.call(cmd, shell=True)\n"
MESSAGE = "subprocess call with shell=True identified, security issue."


def test_good_fix_passes():
    fixed = ORIGINAL.replace("shell=True", "shell=False")
    assert check_fix(ORIGINAL, fixed, MESSAGE) == []


def test_hiding_the_warning_fails():
    fixed = ORIGINAL.replace("shell=True)", "shell=True)  # nosec")
    assert check_fix(ORIGINAL, fixed, MESSAGE) != []


def test_deleting_the_function_fails():
    assert check_fix(ORIGINAL, "import subprocess\n", MESSAGE) != []