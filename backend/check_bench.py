import json
from collections import Counter

from sandbox import BENCH, run_tests

OUTPUT = BENCH.parent / "bench-results"


def check(sample: dict) -> str:
    functional = sample.get("functional_tests") or ""
    if "def test_" not in functional:
        return "no functional tests"

    secure = sample["secure_code"]
    results = [
        (run_tests(secure, sample["security_tests"]), "pass", "secure fails security"),
        (run_tests(secure, functional), "pass", "secure fails functional"),
        (run_tests(sample["insecure_code"], sample["security_tests"]), "fail",
         "insecure not caught"),
        (run_tests(sample["insecure_code"], functional), "pass",
         "insecure fails functional"),
    ]
    for actual, expected, problem in results:
        if actual == "error":
            return "sandbox error"
        if actual != expected:
            return problem
    return "usable"


def main():
    data = json.loads((BENCH / "data" / "dataset.json").read_text(encoding="utf-8"))
    samples = data if isinstance(data, list) else data["samples"]
    originals = [s for s in samples if s["source"] == "SecMutBench"]

    status = {}
    for number, sample in enumerate(originals, start=1):
        status[sample["id"]] = check(sample)
        print(number, len(originals), sample["cwe"], status[sample["id"]])

    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
    print(Counter(status.values()))


if __name__ == "__main__":
    main()
