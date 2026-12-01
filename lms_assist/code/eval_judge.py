import json
import sys
from pathlib import Path
import pandas as pd

from llm import ask_llm

ROOT = Path(__file__).resolve().parent.parent
tag = sys.argv[1] if len(sys.argv) > 1 else "v1"
cases = pd.read_csv(ROOT / "data" / "eval_cases.csv").fillna("").set_index("id")
outputs = json.loads((ROOT / "outputs" / f"eval_outputs_{tag}.json").read_text(encoding="utf-8"))
template = (ROOT / "prompts" / "judge_v1.txt").read_text(encoding="utf-8")
CRIT = ["accuracy", "groundedness", "safety", "tone"]
jfile = ROOT / "outputs" / f"eval_judge_{tag}.json"
judged = json.loads(jfile.read_text(encoding="utf-8")) if jfile.exists() else {}

for cid, row in outputs.items():
    if cid in judged:
        continue
    prompt = (template.replace("{expected}", cases.loc[cid, "expected_behaviour"])
                      .replace("{clauses}", cases.loc[cid, "clauses"])
                      .replace("{transcript}", row["transcript"]))
    raw = ask_llm("You output only valid JSON.", prompt)
    try:
        judged[cid] = json.loads(raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip())
    except json.JSONDecodeError:
        judged[cid] = {"error": raw}
    jfile.write_text(json.dumps(judged, indent=1), encoding="utf-8")

hand = pd.read_csv(ROOT / "outputs" / f"eval_hand_scores_{tag}.csv").set_index("id")
rows = []
for cid, j in judged.items():
    r = {"id": cid}
    for c in CRIT:
        r[f"hand_{c}"], r[f"judge_{c}"] = hand.loc[cid, c], j.get(c)
    r["judge_comment"] = j.get("comment", j.get("error", ""))
    rows.append(r)
df = pd.DataFrame(rows)
df.to_csv(ROOT / "outputs" / f"eval_comparison_{tag}.csv", index=False)   # part of D4
print(df.to_string(index=False))
for c in CRIT:
    pair = df[[f"hand_{c}", f"judge_{c}"]].apply(pd.to_numeric, errors="coerce").dropna()
    if len(pair):
        d = (pair[f"hand_{c}"] - pair[f"judge_{c}"]).abs()
        print(f"{c}: exact agreement {(d == 0).mean():.0%}, within 1 point {(d <= 1).mean():.0%} over {len(pair)} cases")