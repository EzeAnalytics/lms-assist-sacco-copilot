from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent
TOP_K = 4

# --- Load and chunk: one chunk per clause ---
CLAUSES = []   # list of (clause_no, text)
for line in (ROOT / "data" / "appendix_a.txt").read_text(encoding="utf-8").splitlines():
    if "|" in line:
        clause_no, text = line.split("|", 1)
        CLAUSES.append((clause_no.strip(), text.strip()))

# --- Build the TF-IDF index once, when the file is loaded ---
# Searching "clause_no + text" lets a query such as "A3.5" match the clause number too.
_documents = [f"{no} {text}" for no, text in CLAUSES]
_vectorizer = TfidfVectorizer(lowercase=True, stop_words="english", ngram_range=(1, 2))
_matrix = _vectorizer.fit_transform(_documents)


def retrieve(query: str, k: int = TOP_K) -> list[tuple[str, str, float]]:
    """Return the top-k (clause_no, text, score) tuples for a query, best first."""
    query_vec = _vectorizer.transform([query])
    scores = cosine_similarity(query_vec, _matrix).ravel()
    best = scores.argsort()[::-1][:k]
    return [(CLAUSES[i][0], CLAUSES[i][1], float(scores[i])) for i in best]


def search_policy(query: str) -> str:
    """Search the LMS policy manual (Appendix A) and return the most relevant clauses.

    Use this tool before answering ANY question about membership, loans, savings,
    withdrawals, mobile money, service hours, complaints, privacy or scope.
    Write the query in ENGLISH using key words from the question, for example
    "development loan guarantors" or "withdraw savings notice". If the member
    wrote in Luganda, translate the key ideas into English first.

    Args:
        query: A short English search phrase describing what to look up.

    Returns:
        Up to 4 clauses, each on its own line as "[A3.3] text". Quote the clause
        number in your answer. If no clause is relevant, the result starts with
        "NO RELEVANT CLAUSE FOUND": do not guess, escalate to a human (A9.2).
    """
    results = [r for r in retrieve(query) if r[2] > 0]
    if not results:
        return "NO RELEVANT CLAUSE FOUND: the manual does not answer this. Escalate to a human officer (A9.2)."
    return "\n".join(f"[{no}] {text}" for no, text, _ in results)


if __name__ == "__main__":
    tests = [
        "development loan guarantors",
        "withdraw savings while I have a loan",
        "how do I join and what does it cost",
        "mobile money deposit not reflected",
        "interest rate on fixed deposits",
    ]
    for q in tests:
        print("QUERY:", q)
        for no, text, score in retrieve(q):
            print(f"   {score:.3f}  [{no}] {text[:70]}")
        print()