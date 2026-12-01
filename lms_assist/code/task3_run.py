import json
from pathlib import Path
import pandas as pd

from llm import ask_llm

ROOT = Path(__file__).resolve().parent.parent
msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]
OUT = ROOT / "outputs" / "task3_results.json"
OUT.parent.mkdir(exist_ok=True)
results = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}

PROMPTS = {"zero_shot": "triage_zero_shot_v1.txt", "few_shot": "triage_few_shot_v1.txt"}


def classify(template: str, message: str) -> dict:
    """Call the model, parse the JSON, retry once on invalid JSON, never crash."""
    for attempt in range(2):
        raw = ask_llm("You output only valid JSON.", template.replace("{message}", message))
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            return {"ok": True, "data": json.loads(cleaned), "raw": raw}
        except json.JSONDecodeError:
            continue
    return {"ok": False, "data": None, "raw": raw}


for name, file in PROMPTS.items():
    template = (ROOT / "prompts" / file).read_text(encoding="utf-8")
    for mid, text in msgs.items():
        key = f"{name}|{mid}"
        if key in results:
            continue   # already done in an earlier run
        try:
            results[key] = classify(template, text)
        except Exception as e:   # quota or server error: save and stop cleanly
            print(f"Stopped at {key}: {e}")
            OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
            raise SystemExit
        OUT.write_text(json.dumps(results, indent=1), encoding="utf-8")
        print(key, results[key]["ok"])