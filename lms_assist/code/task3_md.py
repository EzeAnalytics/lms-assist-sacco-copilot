from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "outputs" / "task3_results_table.csv")

lines = ["| ID | Expected | Zero-shot | Few-shot |", "|---|---|---|---|"]
for _, r in df.iterrows():
    z = r["zero_shot_category"] + ("" if r["zero_shot_category"] == r["expected_category"] else " (wrong)")
    f = r["few_shot_category"] + ("" if r["few_shot_category"] == r["expected_category"] else " (wrong)")
    lines.append(f"| {r['id']} | {r['expected_category']} | {z} | {f} |")

out = ROOT / "outputs" / "task3_table.md"
out.write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
print("\nSaved to", out)