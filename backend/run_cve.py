import csv
import textwrap
import time
from datetime import datetime
from pathlib import Path

from analyzer import run_bandit
from run_ai import MODEL, ask_ai

FOLDER = Path(__file__).resolve().parents[2] / "cve-pairs"
csv.field_size_limit(10_000_000)


def parses(code: str) -> bool:
    try:
        compile(code, "snippet.py", "exec")
        return True
    except (SyntaxError, ValueError):
        return False


def load_pairs():
    with open(FOLDER / "cve_fix_pairs.csv", encoding="utf-8-sig", newline="") as file:
        rows = [r for r in csv.DictReader(file) if r["language"] == "Python"]

    pairs = []
    for row in rows:
        old = textwrap.dedent(row["vulnerable_code"])
        new = textwrap.dedent(row["fixed_code"])
        if parses(old) and parses(new):
            pairs.append((row["cve_id"], old, new))
    print(f"Python pairs: {len(rows)}, usable: {len(pairs)}")
    return pairs


def static_flag(code: str) -> bool:
    return any(issue["severity"] != "LOW" for issue in run_bandit(code))


def report(name: str, results: list[tuple[bool, bool]]):
    tp = sum(old for old, _ in results)
    fp = sum(new for _, new in results)
    both = sum(old and not new for old, new in results)
    total = len(results)
    print(f"\n{name}")
    print(f"TP {tp}  FP {fp}  FN {total - tp}  TN {total - fp}")
    print(f"Precision: {tp / max(1, tp + fp):.2f}  Recall: {tp / max(1, total):.2f}")
    print(f"Pairs fully correct: {both} of {total}")


def main():
    static, ai = [], []
    output_path = FOLDER / f"results_{datetime.now():%Y%m%d_%H%M%S}.csv"

    with open(output_path, "w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(
            ["cve_id", "static_old", "static_new", "ai_old", "ai_new", "model"]
        )
        for number, (cve_id, old, new) in enumerate(load_pairs(), start=1):
            static_result = (static_flag(old), static_flag(new))
            ai_old = ask_ai(old)
            time.sleep(5)
            ai_new = ask_ai(new)
            time.sleep(5)

            static.append(static_result)
            ai.append((ai_old, ai_new))
            writer.writerow([cve_id, *static_result, ai_old, ai_new, MODEL])
            output.flush()
            print(number, cve_id, "done")

    report("Static only", static)
    report("AI only", ai)


if __name__ == "__main__":
    main()