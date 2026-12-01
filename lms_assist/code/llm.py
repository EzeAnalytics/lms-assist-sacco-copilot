import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI, InternalServerError, RateLimitError, APIConnectionError, APITimeoutError

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

PROVIDER = os.environ.get("LLM_PROVIDER", "openai").strip().lower()

if PROVIDER == "ollama":
    BASE_URL, API_KEY = "http://localhost:11434/v1", "ollama"
    MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1:8b").strip()
    MIN_GAP, TIMEOUT = 0, 300
elif PROVIDER == "gemini":
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
    MODEL = "gemini-4-hydrogen"
    API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
    MIN_GAP, TIMEOUT = 15, 60
else:   # openai (department key)
    BASE_URL = None   # default OpenAI endpoint
    MODEL = os.environ.get("OPENAI_MODEL", "gpt-5.4-mini").strip()   # model name from the exam's starter code
    API_KEY = os.environ.get("OPENAI_API_KEY", "").strip()
    MIN_GAP, TIMEOUT = 0, 60

if PROVIDER != "ollama" and not API_KEY:
    raise SystemExit(f"No API key found for provider '{PROVIDER}'. Check lms_assist/.env.")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL, max_retries=0, timeout=TIMEOUT)
RETRY_ERRORS = (InternalServerError, RateLimitError, APIConnectionError, APITimeoutError)
_last_call = 0.0
TOKEN_LOG = ROOT / "outputs" / "token_log.csv"


def _log_tokens(response) -> None:
    """Append token usage to outputs/token_log.csv (needed for Task 7)."""
    try:
        TOKEN_LOG.parent.mkdir(exist_ok=True)
        is_new = not TOKEN_LOG.exists()
        with open(TOKEN_LOG, "a", encoding="utf-8") as f:
            if is_new:
                f.write("provider,model,prompt_tokens,completion_tokens\n")
            u = response.usage
            f.write(f"{PROVIDER},{MODEL},{u.prompt_tokens},{u.completion_tokens}\n")
    except Exception:
        pass


def ask_llm(system: str, user: str, temperature: float = 0.0) -> str:
    """Send one system + user message and return the reply; retries temporary errors twice."""
    global _last_call
    for attempt in range(2):
        wait_needed = MIN_GAP - (time.time() - _last_call)
        if wait_needed > 0:
            time.sleep(wait_needed)
        _last_call = time.time()
        try:
            response = client.chat.completions.create(
                model=MODEL, temperature=temperature,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}])
            _log_tokens(response)
            return response.choices[0].message.content
        except RETRY_ERRORS as e:
            print(f"[retry {attempt + 1}/2] {type(e).__name__}")
            if attempt == 0:
                time.sleep(5 if PROVIDER != "gemini" else 60)
    raise RuntimeError("Model call failed (rate limit, server busy, or provider unreachable).")


if __name__ == "__main__":
    print(f"Provider: {PROVIDER}, model: {MODEL}")
    print(ask_llm("You are a helpful assistant.", "Say hello in Luganda."))