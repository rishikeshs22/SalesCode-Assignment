from __future__ import annotations
import os
from dataclasses import dataclass, field

def _csv_env(name: str) -> list[str]:
    raw = os.getenv(name, "").strip()
    if not raw:
        return []
    return [x.strip().lower() for x in raw.split(",") if x.strip()]

@dataclass
class InterruptConfig:
    ignored_words: set[str] = field(default_factory=lambda: {
        "uh", "umm", "hmm", "haan", "huh", "erm", "mm", "hmmm"
    })
    interrupt_keywords: set[str] = field(default_factory=lambda: {
        "stop", "wait", "hold on", "no", "not that", "pause", "hang on"
    })
    asr_min_confidence: float = float(os.getenv("LK_ASR_MIN_CONFIDENCE", 0.5))
    min_nonfiller_ratio: float = float(os.getenv("LK_MIN_NONFILLER_RATIO", 0.2))

    @classmethod
    def from_env(cls) -> "InterruptConfig":
        cfg = cls()
        ign = _csv_env("LK_IGNORED_WORDS")
        kw = _csv_env("LK_INTERRUPT_KEYWORDS")
        if ign:
            cfg.ignored_words = set(ign)
        if kw:
            cfg.interrupt_keywords = set(kw)
        return cfg
