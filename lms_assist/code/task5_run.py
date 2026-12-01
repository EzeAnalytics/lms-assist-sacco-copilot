import pandas as pd
from pathlib import Path

from agent_app import run

ROOT = Path(__file__).resolve().parent.parent
msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]
out = ROOT / "outputs" / "task5_runs.txt"
blocks = []
for mid in ["M2", "M3", "M12"]:
    blocks.append(f"=== {mid} ===\n" + run(msgs[mid]))
    out.write_text("\n\n".join(blocks), encoding="utf-8")   # saved after each run