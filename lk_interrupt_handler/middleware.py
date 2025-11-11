from __future__ import annotations
import asyncio
from .interrupts import InterruptFilter, ASREvent

class InterruptMiddleware:
    def __init__(self, filt: InterruptFilter | None = None) -> None:
        self.filter = filt or InterruptFilter()
        self.events = self.filter.events
        self._lock = asyncio.Lock()

    async def on_tts_start(self, *_):
        await self.filter.set_tts_active(True)

    async def on_tts_end(self, *_):
        await self.filter.set_tts_active(False)

    async def on_asr_partial(self, payload: dict):
        ev = ASREvent(text=payload.get("text", ""), confidence=float(payload.get("confidence", 0.0)), is_final=False)
        await self.filter.handle_asr(ev)

    async def on_asr_final(self, payload: dict):
        ev = ASREvent(text=payload.get("text", ""), confidence=float(payload.get("confidence", 0.0)), is_final=True)
        await self.filter.handle_asr(ev)
