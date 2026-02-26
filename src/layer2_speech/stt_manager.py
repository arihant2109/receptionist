"""
Speech-to-Text Manager
Handles real-time streaming STT with multiple provider support
"""
import logging
from typing import AsyncIterator, Optional
from enum import Enum

from src.config import settings

logger = logging.getLogger(__name__)


class STTProvider(str, Enum):
    """Supported STT providers"""
    FASTER_WHISPER = "faster_whisper"  # Offline, no API keys (default)
    DEEPGRAM = "deepgram"
    GROQ = "groq"


class STTManager:
    """Manages Speech-to-Text operations"""
    
    def __init__(self):
        self.provider_name = settings.stt_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the appropriate STT provider"""
        if self.provider_name == STTProvider.FASTER_WHISPER:
            from src.layer2_speech.providers.faster_whisper_stt import FasterWhisperSTT
            return FasterWhisperSTT(model_size=settings.stt_model)
        elif self.provider_name == STTProvider.DEEPGRAM:
            from src.layer2_speech.providers.deepgram_stt import DeepgramSTT
            return DeepgramSTT()
        elif self.provider_name == STTProvider.GROQ:
            from src.layer2_speech.providers.groq_stt import GroqSTT
            return GroqSTT()
        else:
            raise ValueError(
                f"Unsupported STT provider: {self.provider_name}. "
                "Use: faster_whisper (offline), deepgram, or groq"
            )
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        sample_rate: int = 16000
    ) -> AsyncIterator[str]:
        """
        Transcribe audio stream in real-time
        
        Args:
            audio_stream: Async iterator of audio chunks
            language: Language code (optional)
            sample_rate: Audio sample rate
        
        Yields:
            Transcribed text segments
        """
        async for text in self.provider.transcribe_stream(audio_stream, language, sample_rate):
            yield text
    
    async def transcribe_file(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """
        Transcribe audio file
        
        Args:
            audio_file_path: Path to audio file
            language: Language code (optional)
        
        Returns:
            Full transcription
        """
        return await self.provider.transcribe_file(audio_file_path, language)
    
    def get_word_error_rate(self) -> float:
        """Get current Word Error Rate (WER)"""
        return self.provider.get_wer()
