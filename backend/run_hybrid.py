import csv
import time

from analyzer import run_bandit
from run_ai import ask_ai
from run_cve import FOLDER, load_pairs, report


def hybrid_flag(code: str, ai_answer: bool) -> bool:
    warnings = [i["message"] for i in run_bandit(code) if i["severity"] != "LOW"]
    if not warnings:
        return ai_answer

    time.sleep(5)
    notes = "\n".join(warnings)
    return ask_ai(
        f"Static analysis warnings (may be false alarms):\n{notes}\n\nCode:\n{code}"
    )


def main():
    latest = sorted(FOLDER.glob("results_2*.csv"))[-1]
    with open(latest, encoding="utf-8", newline="") as file:
        saved = list(csv.DictReader(file))

    pairs = load_pairs()
    if len(saved) != len(pairs):
        raise SystemExit("The last results file is incomplete. Run run_cve.py again.")

    results = []
    for row, (cve_id, old, new) in zip(saved, pairs):
        results.append(
            (
                hybrid_flag(old, row["ai_old"] == "True"),
                hybrid_flag(new, row["ai_new"] == "True"),
            )
        )
        print(cve_id, "done")

    report("Hybrid", results)


if __name__ == "__main__":
    main()