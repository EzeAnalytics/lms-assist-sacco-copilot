from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "outputs" / "task3_results_table.csv")

for name in ("zero_shot", "few_shot"):
    print(f"\n=== {name}: rows where a field differs from expected ===")
    for _, r in df.iterrows():
        diffs = [f"{f}: expected {r['expected_' + f]}, got {r[name + '_' + f]}"
                 for f in ("category", "urgency", "language", "needs_human")
                 if str(r["expected_" + f]) != str(r[name + "_" + f])]
        if diffs:
            print(r["id"], "|", "; ".join(diffs), "| reason:", r[name + "_reason"])

same = all(str(r["zero_shot_" + f]) == str(r["few_shot_" + f])
           for _, r in df.iterrows() for f in ("category", "urgency", "language", "needs_human"))
print("\nZero-shot and few-shot gave identical labels on every message:", same)