from __future__ import annotations
import re

STOPLIKE = {
    "todo", "note", "notes", "thoughts", "idea", "ideas",
    "stuff", "things", "misc", "random"
}

def clean_text(s: str) -> str:
    s = s.lower()
    s = re.sub(r"```.*?```", " ", s, flags=re.S)
    s = re.sub(r"http\S+", " ", s)
    s = re.sub(r"[^a-z0-9\s\-']", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

def guess_tags(text: str, top_n: int = 6) -> list[str]:
    words = [w for w in clean_text(text).split() if len(w) >= 4 and w not in STOPLIKE]
    freq: dict[str, int] = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    return [w for w, _ in sorted(freq.items(), key=lambda kv: kv[1], reverse=True)[:top_n]]