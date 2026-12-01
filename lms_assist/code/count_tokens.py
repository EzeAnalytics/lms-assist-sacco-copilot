import tiktoken
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent   # the lms_assist folder
enc = tiktoken.get_encoding("o200k_base")

manual = (ROOT / "data" / "appendix_a.txt").read_text(encoding="utf-8")
msgs = pd.read_csv(ROOT / "data" / "messages.csv").set_index("id")["text"]