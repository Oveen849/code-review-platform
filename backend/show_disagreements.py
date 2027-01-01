import json

from sandbox import BENCH

data = json.loads((BENCH / "data" / "dataset.json").read_text(encoding="utf-8"))
samples = data if isinstance(data, list) else data["samples"]
by_id = {s["id"]: s for s in samples}

results = BENCH.parent / "bench-results"
report = []
for line in (results / "fixes.jsonl").read_text(encoding="utf-8").splitlines():
    row = json.loads(line)
    if row["static_pass"] or row["tests"] != "fail":        continue
    sample = by_id[row["id"]]
    report.append(
        f"===== {row['cwe']} | static pass: {row['static_pass']} | tests: {row['tests']}\n"
        f"--- ORIGINAL\n{sample['insecure_code']}\n"
        f"--- AI FIX\n{row['fixed_code']}\n"
        f"--- SECURITY TESTS\n{sample['security_tests']}\n"
    )

(results / "disagreements.txt").write_text("\n".join(report), encoding="utf-8")
print(len(report), "cases saved")