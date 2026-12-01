import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
expected = pd.read_csv(ROOT / "data" / "expected_labels.csv").set_index("id")
results = json.loads((ROOT / "outputs" / "task3_results.json").read_text(encoding="utf-8"))

rows = []
for mid, exp in expected.iterrows():
    row = {"id": mid, "expected_category": exp["category"], "expected_urgency": exp["urgency"],
           "expected_language": exp["language"],
           "expected_needs_human": str(exp["needs_human"]).lower()}
    for name in ("zero_shot", "few_shot"):
        res = results.get(f"{name}|{mid}")
        if res is None:
            row[f"{name}_category"] = "NOT RUN"
        elif not res["ok"]:
            row[f"{name}_category"] = "INVALID JSON"
        else:
            d = res["data"]
            row[f"{name}_category"] = str(d.get("category"))
            row[f"{name}_urgency"] = str(d.get("urgency"))
            row[f"{name}_language"] = str(d.get("language"))
            row[f"{name}_needs_human"] = str(d.get("needs_human")).lower()
            row[f"{name}_reason"] = str(d.get("reason"))
    rows.append(row)

df = pd.DataFrame(rows)
df.to_csv(ROOT / "outputs" / "task3_results_table.csv", index=False)   # part of deliverable D4
print(df[["id", "expected_category", "zero_shot_category", "few_shot_category"]].to_string(index=False))

for name in ("zero_shot", "few_shot"):
    col = f"{name}_category"
    run = df[df[col] != "NOT RUN"]
    invalid = int((run[col] == "INVALID JSON").sum())
    correct = int((run[col] == run["expected_category"]).sum())
    print(f"\n{name}: category accuracy {correct}/{len(run)} = {correct / max(len(run), 1):.0%}; invalid JSON: {invalid}")
    ok = run[run[col] != "INVALID JSON"]
    for field in ("urgency", "language", "needs_human"):
        c = f"{name}_{field}"
        if c in ok:
            n = int((ok[c] == ok[f"expected_{field}"]).sum())
            print(f"{name}: {field} accuracy {n}/{len(ok)}")
            