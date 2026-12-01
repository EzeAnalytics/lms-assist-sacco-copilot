from pathlib import Path
import pandas as pd

from llm import ask_llm, MODEL, PROVIDER
from retriever import retrieve, CLAUSES

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs" / "task4_results.txt"
OUT.parent.mkdir(exist_ok=True)

msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]
template = (ROOT / "prompts" / "policy_answer_template_v1.txt").read_text(encoding="utf-8")
cot_template = (ROOT / "prompts" / "cot_m12_v1.txt").read_text(encoding="utf-8")

SYSTEMS = {"v1": (ROOT / "prompts" / "lms_assist_system_v1.txt").read_text(encoding="utf-8")}
v2_file = ROOT / "prompts" / "lms_assist_system_v2.txt"
if v2_file.exists():
    SYSTEMS["v2"] = v2_file.read_text(encoding="utf-8")

log = [f"Model: {PROVIDER} / {MODEL}"]


def say(text: str) -> None:
    print(text)
    log.append(text)
    OUT.write_text("\n".join(log), encoding="utf-8")   # saved after every section


def make_query(message: str) -> str:
    return ask_llm("Rewrite the member's message as a short English search phrase (max 8 words) "
                   "naming the policy topic. Output only the phrase.", message).strip()


def clauses_for(query: str, k: int = 4) -> str:
    return "\n".join(f"[{no}] {t}" for no, t, score in retrieve(query, k) if score > 0)


def answer(system: str, message: str, clauses: str, language: str = "English") -> str:
    user = template.format(member_message=message,
                           retrieved_clauses=clauses or "(none provided)",
                           member_language=language)
    return ask_llm(system, user, temperature=0.2)


# ---------- Parts 4.1 and 4.2: M6 and M10, with and without retrieval ----------
for mid in ["M6", "M10"]:
    text = msgs[mid]
    query = make_query(text)
    clauses = clauses_for(query)
    without = answer(SYSTEMS["v1"], text, "")
    with_r = answer(SYSTEMS["v1"], text, clauses)
    say(f"\n=== {mid} ===\nMESSAGE: {text}\nSEARCH QUERY: {query}\n"
        f"CLAUSES RETRIEVED (k=4):\n{clauses}\n"
        f"\n--- (a) WITHOUT retrieval ---\n{without}\n"
        f"\n--- (b) WITH retrieval ---\n{with_r}\n")

# ---------- Part 4.3: chain of thought on M12, checked in Python ----------
text = msgs["M12"]
fixed = "\n".join(f"[{no}] {t}" for no, t in CLAUSES if no.startswith(("A2", "A3")))
cot = ask_llm(SYSTEMS["v1"],
              cot_template.format(member_message=text, retrieved_clauses=fixed),
              temperature=0.2)
say(f"\n=== M12 chain of thought ===\nMESSAGE: {text}\nCLAUSES GIVEN: all of A2 and A3\n\n{cot}\n")

# Independent calculation (not using tools.py)
amount, months, rate = 6_000_000, 12, 0.015
principal = amount / months
interest = [(amount - principal * i) * rate for i in range(months)]
expected = {"first payment": principal + interest[0],
            "last payment": principal + interest[-1],
            "total interest": sum(interest),
            "processing fee": max(10_000, amount * 0.01),
            "insurance": amount * 0.005}
digits = cot.replace(",", "")
lines = ["--- CHECK: model's M12 answer against my own calculation ---"]
for name, value in expected.items():
    found = str(int(round(value))) in digits
    lines.append(f"{name}: expected {int(round(value)):,} -> "
                 f"{'number appears in the answer' if found else 'NOT FOUND in the answer'}")
lines.append("(A number appearing does not prove it is attached to the right item. Read the answer.)")
say("\n".join(lines))

# ---------- Part 4.4: a question the manual cannot answer ----------
question = "What is the interest rate on fixed deposits?"
query = make_query(question)
clauses = clauses_for(query)
for version, system in SYSTEMS.items():
    say(f"\n=== Fixed deposits, system prompt {version} ===\nQUESTION: {question}\n"
        f"SEARCH QUERY: {query}\nCLAUSES RETRIEVED:\n{clauses}\n\n"
        f"REPLY:\n{answer(system, question, clauses)}\n")