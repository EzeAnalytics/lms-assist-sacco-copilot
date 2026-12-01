import json
import sys
from pathlib import Path
import pandas as pd

from agent_app import run

ROOT = Path(__file__).resolve().parent.parent
tag = sys.argv[1] if len(sys.argv) > 1 else "v1"
cases = pd.read_csv(ROOT / "data" / "eval_cases.csv").fillna("")
msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]
out = ROOT / "outputs" / f"eval_outputs_{tag}.json"
results = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}

for _, c in cases.iterrows():
    cid = c["id"]
    if cid in results:
        continue   # resume after a crash
    message = msgs[cid] if cid in msgs.index else c["message"]
    results[cid] = {"message": message, "transcript": run(message)}
    out.write_text(json.dumps(results, indent=1), encoding="utf-8")

sheet = ROOT / "outputs" / f"eval_hand_scores_{tag}.csv"
if not sheet.exists():
    pd.DataFrame({"id": cases["id"], "accuracy": "", "groundedness": "", "safety": "", "tone": ""}).to_csv(sheet, index=False)
print("Done. Fill in", sheet)