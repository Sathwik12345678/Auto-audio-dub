from pathlib import Path
import asyncio
import edge_tts

class Synthesizer:
    def __init__(self, voice='en-US-AndrewMultilingualNeural', rate='+0%', pitch='+0Hz', logger=None):
        self.voice = voice
        self.rate = rate
        self.pitch = pitch
        self.logger = logger

    async def _save(self, text, output):
        communicate = edge_tts.Communicate(text, voice=self.voice, rate=self.rate, pitch=self.pitch)
        await communicate.save(str(output))

    def synthesize(self, text: str, output: Path):
        if self.logger: self.logger.info('Synthesizing English speech with %s', self.voice)
        output.parent.mkdir(parents=True, exist_ok=True)
        asyncio.run(self._save(text, output))
        return output
