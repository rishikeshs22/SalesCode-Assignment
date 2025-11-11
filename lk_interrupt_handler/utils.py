from __future__ import annotations
import re
import difflib
from typing import Iterable

_WORD_RE = re.compile(r"[\w']+")

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())

def tokenize(text: str) -> list[str]:
    return _WORD_RE.findall(normalize(text))

def approx_in(token: str, lexicon: Iterable[str]) -> bool:
    if token in lexicon:
        return True
    cands = difflib.get_close_matches(token, lexicon, n=1, cutoff=0.8)
    return bool(cands)

def is_filler_only(tokens: list[str], ignored: set[str]) -> bool:
    if not tokens:
        return False
    return all(approx_in(t, ignored) for t in tokens)

def nonfiller_ratio(tokens: list[str], ignored: set[str]) -> float:
    if not tokens:
        return 0.0
    nf = sum(1 for t in tokens if not approx_in(t, ignored))
    return nf / max(1, len(tokens))

def contains_interrupt_keyword(text: str, keywords: set[str]) -> bool:
    t = normalize(text)
    for kw in sorted(keywords, key=len, reverse=True):
        if kw in t:
            return True
    return False
