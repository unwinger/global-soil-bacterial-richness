"""Check validation metrics from grouped sums. Run with Python 3.9+."""
import csv
from collections import defaultdict
from math import fsum, isclose, sqrt
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
SUMS = "n sum_y sum_y2 sum_error sum_abs_error sum_sq_error".split()
METRICS = "r2 rmse mae bias".split()


def read(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def metrics(rows):
    n, y, yy, e, ae, ee = [fsum(float(r[key]) for r in rows) for key in SUMS]
    return dict(r2=1 - ee / (yy - y*y/n), rmse=sqrt(ee/n), mae=ae/n, bias=e/n)


def check(row, reference):
    for key, value in reference.items():
        if not isclose(float(row[key]), value, rel_tol=1e-10, abs_tol=1e-10):
            raise ValueError(f"{row['model']} {key} mismatch, expected {value}")


def main():
    grouped = defaultdict(list)
    for row in read("folds.csv"):
        check(row, metrics([row]))
        grouped[row["cv"], row["model"]].append(row)
    summaries = read("scores.csv")
    if len(grouped) != len(summaries) or len(grouped) != 42:
        raise ValueError("Unexpected number of comparisons")
    scores = {}
    counts = dict(spatial5=5, knndm5=5, knndm10=10, random10=10, holdout=100,
                  fit=1, oob=1, oob_grid=1)
    for row in summaries:
        cv, model = row["cv"], row["model"]
        data = grouped.pop((cv, model))
        splits = counts[cv]
        start = 0 if cv == "holdout" else 1
        if sorted(int(r["split"]) for r in data) != list(range(start, start+splits)):
            raise ValueError("Incomplete split list")
        if cv == "holdout":
            if any(int(r["n"]) != 364 for r in data):
                raise ValueError("Incorrect holdout size")
        elif sum(int(r["n"]) for r in data) != 3634:
            raise ValueError("Incomplete study-cell support")
        parts = [metrics([r]) for r in data]
        result = ({k: mean(s[k] for s in parts) for k in METRICS}
                  if cv == "holdout" else metrics(data))
        if splits > 1:
            result.update({k+"_sd": stdev(s[k] for s in parts) for k in METRICS})
        result.update(n=364 if cv == "holdout" else 3634, splits=splits)
        check(row, result)
        scores[cv, model] = result["r2"]
        print(f"{model:16} {cv:10} R² = {result['r2']:.6f}")
    for row in read("R2.csv"):
        for cv in counts:
            if row[cv] != "":
                check(row, {cv: scores.pop((cv, row["model"]))})
    if scores:
        raise ValueError("Missing R² matrix entries")
    print("All metrics verified.")


if __name__ == "__main__":
    main()

