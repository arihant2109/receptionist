"""
Whisper STT provider implementation
"""
import logging
from typing import AsyncIterator, Optional
import whisper
import asyncio

logger = logging.getLogger(__name__)


class WhisperSTT:
    """OpenAI Whisper Speech-to-Text implementation"""
    
    def __init__(self):
        self.model = None
        self.wer = 0.0
    
    def _load_model(self):
        """Lazy load Whisper model"""
        if self.model is None:
            self.model = whisper.load_model("base")
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        sample_rate: int = 16000
    ) -> AsyncIterator[str]:
        """Transcribe audio stream using Whisper"""
        # Note: Whisper doesn't support true streaming, so we buffer chunks
        self._load_model()
        
        audio_buffer = b""
        async for chunk in audio_stream:
            audio_buffer += chunk
            
            # Process when buffer reaches threshold
            if len(audio_buffer) >= sample_rate * 2:  # 2 seconds
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None,
                    self.model.transcribe,
                    audio_buffer,
                    {"language": language}
                )
                
                if result.get("text"):
                    yield result["text"]
                
                audio_buffer = b""
        
        # Process remaining buffer
        if audio_buffer:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.model.transcribe,
                audio_buffer,
                {"language": language}
            )
            
            if result.get("text"):
                yield result["text"]
    
    async def transcribe_file(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """Transcribe audio file using Whisper"""
        self._load_model()
        
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            self.model.transcribe,
            audio_file_path,
            {"language": language}
        )
        
        return result.get("text", "")
    
    def get_wer(self) -> float:
        """Get Word Error Rate"""
        return self.wer
