import asyncio
import logging
from lk_interrupt_handler.middleware import InterruptMiddleware
from lk_interrupt_handler.interrupts import ASREvent

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("demo")

async def main():
    intr = InterruptMiddleware()

    # Listen to outputs from the middleware
    intr.events.on("user_interrupt", lambda p: log.info("USER_INTERRUPT: %s", p))
    intr.events.on("user_speech", lambda p: log.info("USER_SPEECH: %s", p))
    intr.events.on("ignored", lambda p: log.info("IGNORED: %s", p))

    # Simulate agent TTS speaking
    await intr.on_tts_start()
    await asyncio.sleep(0.2)

    # 1) Filler-only during TTS -> ignored
    await intr.on_asr_partial({"text": "umm hmm haan", "confidence": 0.95})
    await asyncio.sleep(0.2)

    # 2) Mixed filler + keyword during TTS -> interrupt immediately (keyword wins)
    await intr.on_asr_final({"text": "umm okay stop", "confidence": 0.30})
    await asyncio.sleep(0.2)

    # Agent stops speaking now (in real life your app would call on_tts_end after stop)
    await intr.on_tts_end()
    await asyncio.sleep(0.2)

    # 3) When silent, even filler is accepted as user_speech
    await intr.on_asr_final({"text": "umm", "confidence": 0.10})

    log.info("Demo complete.")

if __name__ == "__main__":
    asyncio.run(main())
