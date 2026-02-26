"""
Faster-Whisper STT provider - Open-source, offline, no API keys
Uses OpenAI Whisper via faster-whisper (CTranslate2)
"""
import logging
import asyncio
from typing import AsyncIterator, Optional

logger = logging.getLogger(__name__)

try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False


class FasterWhisperSTT:
    """Faster-Whisper Speech-to-Text - offline, no API keys"""

    def __init__(
        self,
        model_size: str = "base",
        device: str = "auto",
        compute_type: str = "default",
    ):
        if not FASTER_WHISPER_AVAILABLE:
            raise ImportError(
                "faster-whisper not installed. Install with: pip install faster-whisper"
            )
        self.model_size = model_size
        self.device_pref = device
        self.compute_type = compute_type
        self.model = None
        self.wer = 0.0

    def _get_device_and_compute(self):
        """Resolve device and compute type for CPU/GPU"""
        if self.device_pref and self.device_pref != "auto":
            device = self.device_pref
            compute = self.compute_type if self.compute_type != "default" else ("float16" if device == "cuda" else "int8")
            return device, compute
        try:
            import torch
            if torch.cuda.is_available():
                device = "cuda"
                compute = self.compute_type if self.compute_type != "default" else "float16"
            else:
                device = "cpu"
                compute = self.compute_type if self.compute_type != "default" else "int8"
            return device, compute
        except ImportError:
            return "cpu", "int8"

    def _load_model(self):
        """Lazy load Whisper model"""
        if self.model is None:
            device, compute = self._get_device_and_compute()
            self.model = WhisperModel(self.model_size, device=device, compute_type=compute)
            logger.info(f"Loaded faster-whisper model {self.model_size} on {device}")

    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        sample_rate: int = 16000,
    ) -> AsyncIterator[str]:
        """Transcribe stream - buffers and transcribes (no true streaming in Whisper)"""
        self._load_model()
        audio_buffer = b""
        buffer_duration = 0

        async for chunk in audio_stream:
            audio_buffer += chunk
            buffer_duration += len(chunk) / (sample_rate * 2)

            if buffer_duration >= 2.0:
                text = await self._transcribe_audio(audio_buffer, language, sample_rate)
                if text:
                    yield text
                audio_buffer = b""
                buffer_duration = 0

        if audio_buffer:
            text = await self._transcribe_audio(audio_buffer, language, sample_rate)
            if text:
                yield text

    async def transcribe_file(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """Transcribe audio file - fully offline"""
        self._load_model()

        def _transcribe():
            segments, _ = self.model.transcribe(
                audio_file_path,
                language=language,
                beam_size=5,
                vad_filter=True,
            )
            return " ".join(s.text.strip() for s in segments).strip()

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _transcribe)

    async def _transcribe_audio(
        self, audio_data: bytes, language: Optional[str], sample_rate: int
    ) -> str:
        """Transcribe raw audio bytes via temp file"""
        import tempfile
        import wave
        import os

        fd, path = tempfile.mkstemp(suffix=".wav")
        try:
            with os.fdopen(fd, "wb") as f:
                with wave.open(f, "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(sample_rate)
                    wf.writeframes(audio_data)
            return await self.transcribe_file(path, language)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def get_wer(self) -> float:
        return self.wer
