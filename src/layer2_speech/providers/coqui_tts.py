"""
Coqui TTS provider - Open-source, offline, no API keys
"""
import logging
import io
import wave
import asyncio
from typing import AsyncIterator, Optional

logger = logging.getLogger(__name__)

try:
    from TTS.api import TTS
    import numpy as np
    COQUI_AVAILABLE = True
except ImportError:
    COQUI_AVAILABLE = False


class CoquiTTS:
    """Coqui TTS - offline, no API keys"""

    def __init__(
        self,
        model_name: str = "tts_models/en/ljspeech/tacotron2-DDC",
    ):
        if not COQUI_AVAILABLE:
            raise ImportError(
                "Coqui TTS not installed. Install with: pip install TTS"
            )
        self.model_name = model_name
        self.tts = None
        self.cancel_flag = False

    def _load_model(self):
        """Lazy load TTS model"""
        if self.tts is None:
            try:
                import torch
                device = "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                device = "cpu"
            self.tts = TTS(model_name=self.model_name, progress_bar=False).to(device)
            logger.info(f"Loaded Coqui TTS model {self.model_name} on {device}")

    def _wav_from_wav_array(self, wav_array, sample_rate: int = 22050) -> bytes:
        """Convert numpy array to WAV bytes"""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes((wav_array * 32767).astype(np.int16).tobytes())
        return buf.getvalue()

    async def synthesize_stream(
        self,
        text: str,
        voice_id: Optional[str] = None,
        ssml: bool = False,
    ) -> AsyncIterator[bytes]:
        """Synthesize speech - yields full WAV as single chunk (Coqui doesn't stream)"""
        self.cancel_flag = False
        self._load_model()

        def _synthesize():
            wav = self.tts.tts(text=text)
            return wav

        loop = asyncio.get_event_loop()
        wav_array = await loop.run_in_executor(None, _synthesize)
        if self.cancel_flag:
            return
        wav_array = np.array(wav_array)
        sample_rate = getattr(
            getattr(self.tts, "synthesizer", None),
            "output_sample_rate",
            None,
        ) or 22050
        wav_bytes = self._wav_from_wav_array(wav_array, sample_rate)
        yield wav_bytes

    async def synthesize_file(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str] = None,
        ssml: bool = False,
    ) -> str:
        """Synthesize speech and save to file"""
        self._load_model()

        def _synthesize():
            self.tts.tts_to_file(text=text, file_path=output_path)

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _synthesize)
        return output_path

    def cancel_synthesis(self):
        self.cancel_flag = True
