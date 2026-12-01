# AI-Use Log: CSC2115 Prompt Engineering Project

| # | Date/time | Tool | What I asked | What I kept / changed |
|---|-----------|------|--------------|-----------------------|
| 1 | 28 Nov, 03:42 | Claude (chat) | Summarise the exam paper: tasks, deliverables, marking scheme, ambiguities | Task summary and list of questions to confirm with my teacher |
| 2 | 28 Nov, 04:00 | Claude (chat) | Day-by-day plan, marks strategy, hidden requirements, checklist | Saturday-Monday plan, per-task marking tips, final checklist |
| 3 | 28 Nov, 04:12 | Claude (chat) | Project setup, key protection, how to type Appendix A and B | Folder structure, .gitignore and .env setup |
| 4 | 28 Nov, 04:40 | Claude (chat) | Full text of Appendix A and B as data files, plus a token-counting script | Both data files (I checked them against the PDF) and count_tokens.py |
| 5 | 28 Nov, 04:49-05:54 | Claude (chat) | Fix terminal, venv, path and tiktoken errors | Running from the lms_assist folder, ROOT = Path(__file__) pattern [edit: what I tried] |
| 6 | 28 Nov, 15:50 | Claude (chat) | Design of the tools and design decisions (reference date, fees, reducing balance) | Design decisions D1-D8 |
| 7 | 28 Nov, 15:56 | Claude (chat) | Code for get_member_account | Function as written; I ran it and tested correct and wrong digits |
| 8 | 28 Nov, 16:01 | Claude (chat) | Explanation of the reducing-balance loop | Explanation and the shortcut check formula; I ran the shortcut myself |
| 9 | 28 Nov, 16:03-16:18 | Claude (chat) | Code for compute_loan and a corrected tools.py | Functions as written; I verified M12 and the fee minimum against hand calculations |
| 10 | 28 Nov, 16:30 | Claude (chat) | Code for escalate_to_human | Function as written; I ran it and checked tickets.csv |
| 11 | 28 Nov, 16:43 | Claude (chat) | Recommendation on chunking and value of k | One chunk per clause, k = 4, to be tested against k = 3 |
| 12 | 28 Nov, 16:48-16:52 | Claude (chat) | Plain-text notes for the report and the design-decisions section | Notes D1-D13 [edit: what I rewrote] |
| 13 | 28 Nov, 16:55 | Claude (chat) | Code for retriever.py (TF-IDF) | Code as written; I tested k = 3 vs 4 and short vs long queries and found a wrong-product result on a long query |
| 14 | 28 Nov, 19:54 | Claude (chat) | Triage definitions (urgency, needs_human, M11) | My definitions D9; Claude corrected my wrong reason for M11 (it has no manipulation) |
| 15 | 28 Nov, 21:00-21:49 | Claude (chat) | Set up a Gemini key and llm.py wrapper, and fix .env and 404 errors | llm.py; model gemini-4-hydrogen chosen from my key's own model list |
| 16 | 29 Nov, 05:46 | Claude (chat) | Draft system prompt v1, T-C-P-F template and task2_test.py | Files as drafted; I ran M1, M4, M8, M9 and analysed the replies [edit: wording I changed] |
| 17 | 29 Nov, 05:58-06:11 | Claude (chat) | Rules 6-8 on referral versus escalation, and Pillar 2 rewrite | Rules 6-8 as revised. Pillar 2: I supplied the personality text myself from [source]; Claude adapted it to LMS |
| 18 | 29 Nov, 06:22 | Claude (chat) | Analysis of the Task 2 test replies | Strongest pillar and rule slips (M8 false escalation claim, M1 caution) [edit] |
| 19 | 29 Nov, 06:38-07:08 | Claude (chat) | Query rewriting step and retry logic after 503 and 404 errors | task2_test.py with make_query; llm.py with retries |
| 20 | 29 Nov, 07:10-08:50 | Claude (chat) | Diagnose 429 errors and the free-tier limits | Found the 5 RPM and 20 requests-per-day limits on my usage pages; new key; llm.py with a 15-second gap |
| 21 | 29 Nov, 08:57 | Claude (chat) | Zero-shot and few-shot triage prompts and the Task 3 runner | Files as drafted [edit: examples I reworded in Luganda] |
| 22 | 29 Nov, 08:59-09:01 | Claude (chat) | Draft answers for Task 1 | Draft text; I will rewrite it and measure the token counts myself [edit] |
| 23 | 29 Nov, 09:05 | Claude (chat) with web search | Draft of the Task 7 memo and the Gemini 4 Hydrogen price | Memo draft; price to be confirmed on Google's pricing page; token averages to be replaced by my measured ones |
| 24 | 29 Nov, 09:11-09:23 | Claude (chat) | Set up Ollama as a local fallback and a two-provider llm.py | llm.py; llama3.1:8b tested and gave a wrong Luganda greeting, which I judged myself and recorded as evidence |
