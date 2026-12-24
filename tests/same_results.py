"""Compare the results that were just computed with the ones saved in the repository. Run it after study/measure.py."""
import io
import subprocess
import sys

import pandas as pd

ALLOWED = {"weighted": 0.5, "as_is": 0.5, "weight": 0.005, "lasts": 0.005, "concordance": 0.002, "gain": 1, "died": 0.01, "risk": 0.005, "without_noise": 0.005, "correlation": 0.002, "ratio": 0.01, "average": 0.1, "without_an_answer": 0.01}  # each machine rounds in its own way
failed = False
for name in ("people", "day", "left", "whole", "adds", "risks", "lines", "noise", "fifths", "tenths", "chosen", "doubts_left", "doubts_adds", "doubts_risks"):
    path = f"results/{name}.csv"
    saved = pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"HEAD:{path}"], capture_output=True, text=True, check=True).stdout), keep_default_na=False)
    new = pd.read_csv(path, keep_default_na=False)
    numbers = [c for c in saved if c.startswith(tuple(ALLOWED))]
    keys = [c for c in saved if c not in numbers]
    both = saved.merge(new, on=keys, how="outer", suffixes=("", "_new"), indicator=True)
    lost = int((both["_merge"] != "both").sum()) + int(list(saved) != list(new))
    worst = 0
    for column in numbers:
        allowed = next(v for k, v in ALLOWED.items() if column.startswith(k))
        times = (pd.to_numeric(both[column]) - pd.to_numeric(both[f"{column}_new"])).abs().fillna(float("inf")) / allowed  # an empty number is not a match
        worst = max(worst, times.max())
        for _, row in both[times > 1].iterrows():
            print(f"{name}: {[row[k] for k in keys]} {column} was {row[column]}, now {row[f'{column}_new']}")
    failed |= lost > 0 or worst > 1
    print(f"{name}: {len(both)} rows, {lost} without a pair, largest difference {worst:.0%} of what is allowed")
sys.exit(int(failed))
