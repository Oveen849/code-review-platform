from pathlib import PurePosixPath


def is_test_file(path: str) -> bool:
    file = PurePosixPath(path)
    return (
        file.name.startswith("test_")
        or file.name.endswith("_test.py")
        or "tests" in file.parts
    )


def remove_noise(path: str, issues: list[dict]) -> list[dict]:
    if not is_test_file(path):
        return issues
    return [i for i in issues if not i["message"].startswith("Use of assert detected")]