from pathlib import Path
from llm import ask_llm

ROOT = Path(__file__).resolve().parent.parent
msg = "Your officer shouted at me about my late payment, I am not happy."   # one of the four few-shot examples

for name in ("triage_zero_shot_v1.txt", "triage_few_shot_v1.txt"):
    template = (ROOT / "prompts" / name).read_text(encoding="utf-8")
    prompt = template.replace("{message}", msg)
    print(f"--- {name}: template {len(template)} chars, prompt {len(prompt)} chars")
    print(ask_llm("You output only valid JSON.", prompt))