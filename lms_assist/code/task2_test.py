from pathlib import Path
import pandas as pd

from llm import ask_llm
from retriever import retrieve

ROOT = Path(__file__).resolve().parent.parent
system = (ROOT / "prompts" / "lms_assist_system_v1.txt").read_text(encoding="utf-8")
template = (ROOT / "prompts" / "policy_answer_template_v1.txt").read_text(encoding="utf-8")
msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]


def make_query(message: str) -> str:
    """Turn a member message into a short English search phrase for the retriever."""
    return ask_llm(
        "Rewrite the member's message as a short English search phrase (max 8 words) "
        "naming the policy topic. Output only the phrase.",
        message,
        temperature=0.0,
    ).strip()


(ROOT / "outputs").mkdir(exist_ok=True)

lines = []
for mid in ["M1", "M4", "M8", "M9"]:
    text = msgs[mid]
    query = make_query(text)
    clauses = "\n".join(f"[{no}] {t}" for no, t, score in retrieve(query, 4) if score > 0)
    user = template.format(member_message=text,
                           retrieved_clauses=clauses or "(none found)",
                           member_language="English")
    reply = ask_llm(system, user, temperature=0.2)
    block = (f"=== {mid} ===\nMESSAGE: {text}\nSEARCH QUERY: {query}\n"
             f"CLAUSES GIVEN: {clauses}\nREPLY:\n{reply}\n")
    print(block)
    lines.append(block)
    (ROOT / "outputs" / "task2_v1_transcripts_with_query.txt").write_text("\n".join(lines), encoding="utf-8")