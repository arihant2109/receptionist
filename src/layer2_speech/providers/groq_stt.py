"""
Groq STT provider implementation using Groq's Whisper API
"""
import logging
from typing import AsyncIterator, Optional
import io
import asyncio
import httpx

from src.config import settings

logger = logging.getLogger(__name__)


class GroqSTT:
    """Groq Speech-to-Text implementation using Whisper models"""
    
    def __init__(self):
        self.api_key = settings.groq_api_key
        if not self.api_key:
            raise ValueError("Groq API key not configured")
        
        self.base_url = "https://api.groq.com/openai/v1"
        self.model = "whisper-large-v3-turbo"  # or "whisper-large-v3" for higher accuracy
        self.wer = 0.0
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        sample_rate: int = 16000
    ) -> AsyncIterator[str]:
        """
        Transcribe audio stream using Groq Whisper API
        Note: Groq API doesn't support true streaming, so we buffer chunks
        """
        audio_buffer = b""
        buffer_duration = 0
        
        async for chunk in audio_stream:
            audio_buffer += chunk
            buffer_duration += len(chunk) / (sample_rate * 2)  # Approximate duration in seconds
            
            # Process when buffer reaches threshold (e.g., 2 seconds)
            if buffer_duration >= 2.0:
                text = await self._transcribe_chunk(audio_buffer, language)
                if text:
                    yield text
                audio_buffer = b""
                buffer_duration = 0
        
        # Process remaining buffer
        if audio_buffer:
            text = await self._transcribe_chunk(audio_buffer, language)
            if text:
                yield text
    
    async def _transcribe_chunk(self, audio_data: bytes, language: Optional[str] = None) -> str:
        """Transcribe a chunk of audio using Groq API"""
        try:
            # Create a file-like object from bytes
            audio_file = io.BytesIO(audio_data)
            audio_file.name = "audio.wav"
            
            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self._call_groq_api,
                audio_file,
                language
            )
            
            return result
        except Exception as e:
            logger.error(f"Groq STT transcription error: {e}")
            return ""
    
    def _call_groq_api(self, audio_file: io.BytesIO, language: Optional[str] = None) -> str:
        """Call Groq API synchronously using HTTP"""
        try:
            # Reset file pointer to beginning
            audio_file.seek(0)
            
            # Prepare multipart form data
            files = {
                "file": ("audio.wav", audio_file, "audio/wav")
            }
            data = {
                "model": self.model,
                "response_format": "text"
            }
            if language:
                data["language"] = language
            
            # Make HTTP request to Groq API
            with httpx.Client(timeout=30.0) as client:
                response = client.post(
                    f"{self.base_url}/audio/transcriptions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}"
                    },
                    files=files,
                    data=data
                )
                response.raise_for_status()
                return response.text.strip()
        except Exception as e:
            logger.error(f"Groq API call error: {e}")
            raise
    
    async def transcribe_file(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """Transcribe audio file using Groq API"""
        try:
            with open(audio_file_path, "rb") as audio_file:
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None,
                    self._transcribe_file_sync,
                    audio_file_path,
                    language
                )
                return result
        except Exception as e:
            logger.error(f"Groq file transcription error: {e}")
            return ""
    
    def _transcribe_file_sync(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """Transcribe file synchronously using HTTP"""
        try:
            import os
            
            file_name = os.path.basename(audio_file_path)
            file_ext = os.path.splitext(file_name)[1].lower()
            content_type_map = {
                ".wav": "audio/wav",
                ".mp3": "audio/mpeg",
                ".mp4": "audio/mp4",
                ".m4a": "audio/m4a",
                ".ogg": "audio/ogg",
                ".flac": "audio/flac",
                ".webm": "audio/webm"
            }
            content_type = content_type_map.get(file_ext, "audio/wav")
            
            with open(audio_file_path, "rb") as audio_file:
                files = {
                    "file": (file_name, audio_file, content_type)
                }
                data = {
                    "model": self.model,
                    "response_format": "text"
                }
                if language:
                    data["language"] = language
                
                # Make HTTP request to Groq API
                with httpx.Client(timeout=30.0) as client:
                    response = client.post(
                        f"{self.base_url}/audio/transcriptions",
                        headers={
                            "Authorization": f"Bearer {self.api_key}"
                        },
                        files=files,
                        data=data
                    )
                    response.raise_for_status()
                    return response.text.strip()
        except Exception as e:
            logger.error(f"Groq file transcription sync error: {e}")
            raise
    
    def get_wer(self) -> float:
        """Get Word Error Rate"""
        return self.wer
