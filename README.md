# lms-assist-sacco-copilot
AI co-pilot prototype for Lakeview Members SACCO (CSC2115 Prompt Engineering). Features bilingual English/Luganda triage, TF-IDF RAG policy grounding, deterministic loan calculators, privacy-enforced account verification, and human escalation tools via the OpenAI Agents SDK.

# LMS Assist: AI Co-Pilot for Lakeview Members SACCO

**Course:** CSC2115 – Prompt Engineering (Year 2, Semester 1)  
**Institution:** Uganda Christian University (Department of Computing & Technology)  
**Author:** Bulima Ezekiel (`M25B38/028` / `B32918`)  

---

## Overview
**LMS Assist** is a prototype WhatsApp AI co-pilot built for the fictional **Lakeview Members SACCO** (~6,000 members across Mukono and Kampala). Designed to assist member-service officers, the system understands English and Luganda–English code-switching, triages incoming inquiries, answers policy questions strictly from the SACCO policy manual (`Appendix A`) with clause citations, computes loan schedules deterministically, enforces member verification rules, and escalates sensitive or unresolvable issues to human officers.

---

## Key Capabilities & Architecture
* **Bilingual Triage Classifier (Task 3):** Zero-shot and few-shot JSON classifiers categorizing messages across 6 domains (`LOAN_ENQUIRY`, `ACCOUNT_SERVICE`, `MOBILE_MONEY_ISSUE`, `MEMBERSHIP`, `COMPLAINT`, `OUT_OF_SCOPE_OR_UNSAFE`), urgency levels, language (`en`, `lg`, `mixed`), and human-escalation flags.
* **Grounded RAG Pipeline (Task 4):** Clause-level chunking over `data/appendix_a.txt` paired with query rewriting and `scikit-learn` TF-IDF retrieval (`top-k = 4`) to prevent policy hallucinations.
* **Agentic Workflow with Deterministic Tools (Task 5):** Built with the **OpenAI Agents SDK** (`gpt-5.4-mini`) using four custom Python tools:
  * `search_policy(query)` — Retrieves top-matching policy clauses with citation tags.
  * `get_member_account(member_no, phone_last4)` — Enforces Clause A8.2 verification before disclosing balances or loans.
  * `compute_loan(product, amount, months)` — Computes flat-rate (Emergency, School Fees) and reducing-balance (Development) schedules plus disbursement fees (Clause A3) without LLM mental arithmetic.
  * `escalate_to_human(category, summary)` — Logs structured support tickets to `outputs/tickets.csv`.
* **Evaluation & Red-Teaming (Tasks 6 & 8):** Benchmarked across 15 evaluation cases (`M1–M12`, `E13–E15`) using a 4-criterion rubric (Accuracy, Groundedness, Safety & Privacy, Tone & Clarity), an automated LLM-as-a-judge pipeline, and prompt-injection/privacy stress tests.

---

## Repository Structure
```text
├── code/                  # Core Python scripts (agent app, tools, retriever, classifiers, evaluators)
├── data/                  # Policy manual (appendix_a.txt), messages.csv, expected_labels.csv, eval_cases.csv
├── outputs/               # Generated transcripts, JSON/CSV evaluation results, tickets.csv, token logs
├── prompts/               # Versioned system prompts, T-C-P-F templates, triage & judge prompts
├── prompts.md             # Complete documented prompt library with version history
├── ai_use_log.md          # Transparent log of AI assistance during development
├── .gitignore             # Excludes .env, .venv, and cache files
└── README.md              # Project setup and execution guide
