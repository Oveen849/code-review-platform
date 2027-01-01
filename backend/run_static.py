import csv
from pathlib import Path

from analyzer import run_bandit

DATASET = Path(__file__).resolve().parents[2] / "review-dataset"


def main():
    counts = {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
    with open(DATASET / "labels.csv", encoding="utf-8") as labels:
        for row in csv.DictReader(labels):
            code = (DATASET / row["file"]).read_text(encoding="utf-8")
            flagged = any(i["severity"] != "LOW" for i in run_bandit(code))
            actual = row["vulnerable"] == "yes"
            result = ("T" if flagged == actual else "F") + ("P" if flagged else "N")
            counts[result] += 1
            print(row["file"], result)

    precision = counts["TP"] / max(1, counts["TP"] + counts["FP"])
    recall = counts["TP"] / max(1, counts["TP"] + counts["FN"])
    print(counts)
    print(f"Precision: {precision:.2f}  Recall: {recall:.2f}")


if __name__ == "__main__":
    main()
