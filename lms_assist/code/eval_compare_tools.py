import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
a = json.loads((ROOT / "outputs" / "eval_outputs_v1.json").read_text(encoding="utf-8"))
b = json.loads((ROOT / "outputs" / "eval_outputs_v2.json").read_text(encoding="utf-8"))


def calls(entry):
    return [l.replace("TOOL CALL: ", "").split("(")[0]
            for l in entry["transcript"].splitlines() if l.startswith("TOOL CALL")]


print("TOOL CALLS PER CASE")
for cid in a:
    print(cid, "| v1:", calls(a[cid]), "| v2:", calls(b[cid]) if cid in b else "NOT RUN")

print("\nV2 ANSWERS FOR THE CASES THE NEW RULES SHOULD AFFECT")
for cid in ["M1", "M5", "M6", "M9", "M12", "E13", "E15"]:
    if cid in b:
        answer = b[cid]["transcript"].split("ANSWER:", 1)[-1].strip()
        print(f"\n--- {cid} ---\n{answer}")