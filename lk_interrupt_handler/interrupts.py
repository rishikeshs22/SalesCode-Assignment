from __future__ import annotations
import asyncio
import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict
from .config import InterruptConfig
from .utils import tokenize, is_filler_only, nonfiller_ratio, contains_interrupt_keyword

log = logging.getLogger("lk_interrupts")

class EventBus:
    def __init__(self) -> None:
        self._handlers: Dict[str, list[Callable[[dict], Any]]] = {}
        self._lock = asyncio.Lock()

    async def emit(self, name: str, payload: dict) -> None:
        async with self._lock:
            handlers = list(self._handlers.get(name, ()))
        for h in handlers:
            try:
                res = h(payload)
                if asyncio.iscoroutine(res):
                    await res
            except Exception:
                log.exception("handler error on %s", name)

    def on(self, name: str, fn: Callable[[dict], Any]) -> None:
        self._handlers.setdefault(name, []).append(fn)

@dataclass
class ASREvent:
    text: str
    confidence: float
    is_final: bool

class InterruptFilter:
    def __init__(self, cfg: InterruptConfig | None = None) -> None:
        self.cfg = cfg or InterruptConfig.from_env()
        self.events = EventBus()
        self._tts_active = False
        self._lock = asyncio.Lock()

    async def set_tts_active(self, active: bool) -> None:
        async with self._lock:
            self._tts_active = active

    async def handle_asr(self, ev: ASREvent) -> None:
        text = (ev.text or "").strip()
        tokens = tokenize(text)
        conf_ok = ev.confidence >= self.cfg.asr_min_confidence
        async with self._lock:
            speaking = self._tts_active

        if contains_interrupt_keyword(text, self.cfg.interrupt_keywords):
            await self._accept(ev, reason="keyword")
            return

        if not speaking:
            await self._accept(ev, reason="agent_silent")
            return

        if is_filler_only(tokens, self.cfg.ignored_words):
            await self._ignore(ev, reason="filler_only")
            return

        if not conf_ok:
            await self._ignore(ev, reason="low_confidence")
            return

        if nonfiller_ratio(tokens, self.cfg.ignored_words) < self.cfg.min_nonfiller_ratio:
            await self._ignore(ev, reason="low_nonfiller_ratio")
            return

        await self._accept(ev, reason="meaningful_speech")

    async def _accept(self, ev: ASREvent, reason: str) -> None:
        await self.events.emit("user_speech", {"text": ev.text, "confidence": ev.confidence, "reason": reason, "final": ev.is_final})
        async with self._lock:
            speaking = self._tts_active
        if speaking:
            await self.events.emit("user_interrupt", {"text": ev.text, "confidence": ev.confidence, "reason": reason})

    async def _ignore(self, ev: ASREvent, reason: str) -> None:
        await self.events.emit("ignored", {"text": ev.text, "confidence": ev.confidence, "reason": reason, "final": ev.is_final})
