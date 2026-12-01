import os
import sys
from pathlib import Path

from llm import MODEL, PROVIDER   # llm.py also loads .env
from agents import Agent, ItemHelpers, Runner, function_tool, set_tracing_disabled

from retriever import search_policy
from tools import compute_loan, escalate_to_human, get_member_account

ROOT = Path(__file__).resolve().parent.parent
set_tracing_disabled(True)   # do not send traces to a dashboard

if PROVIDER != "openai":
    raise SystemExit("The agent needs LLM_PROVIDER=openai in .env (department key).")

base = ROOT / "prompts"
system_file = base / "lms_assist_system_v2.txt"
if not system_file.exists():
    system_file = base / "lms_assist_system_v1.txt"
rules_file = os.environ.get("AGENT_RULES", "agent_tool_rules_v1.txt")
SYSTEM_PROMPT = (system_file.read_text(encoding="utf-8") + "\n\n"
                 + (base / rules_file).read_text(encoding="utf-8"))

lms_assist = Agent(
    name="LMS Assist",
    instructions=SYSTEM_PROMPT,
    model=MODEL,
    tools=[function_tool(search_policy), function_tool(get_member_account),
           function_tool(compute_loan), function_tool(escalate_to_human)],
)


def run(message: str) -> str:
    """Run the agent on one message, print each item it produced, return the transcript."""
    result = Runner.run_sync(lms_assist, message)
    lines = [f"MESSAGE: {message}"]
    for item in result.new_items:
        if item.type == "tool_call_item":
            raw = item.raw_item
            lines.append(f"TOOL CALL: {getattr(raw, 'name', '?')}({getattr(raw, 'arguments', '')})")
        elif item.type == "tool_call_output_item":
            lines.append(f"TOOL RESULT: {item.output}")
        elif item.type == "message_output_item":
            lines.append(f"ANSWER: {ItemHelpers.text_message_output(item)}")
        else:
            lines.append(f"ITEM: {item.type}")
    text = "\n".join(lines)
    print(text + "\n")
    return text


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run(" ".join(sys.argv[1:]))
    else:
        while True:
            msg = input("Member message (blank to quit): ").strip()
            if not msg:
                break
            run(msg)