import pytest
from lk_interrupt_handler.interrupts import InterruptFilter, ASREvent
from lk_interrupt_handler.config import InterruptConfig

@pytest.mark.asyncio
async def test_filler_ignored_during_tts():
    cfg = InterruptConfig()
    f = InterruptFilter(cfg)
    ignored = []
    f.events.on("ignored", lambda p: ignored.append(p))
    await f.set_tts_active(True)
    await f.handle_asr(ASREvent("umm hmm", 0.9, False))
    assert ignored and ignored[0]["reason"] == "filler_only"
