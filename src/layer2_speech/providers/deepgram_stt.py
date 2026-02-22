"""
Deepgram STT provider implementation
"""
import logging
from typing import AsyncIterator, Optional
from deepgram import DeepgramClient, PrerecordedOptions, LiveOptions

from src.config import settings

logger = logging.getLogger(__name__)


class DeepgramSTT:
    """Deepgram Speech-to-Text implementation"""
    
    def __init__(self):
        self.api_key = settings.deepgram_api_key
        if not self.api_key:
            raise ValueError("Deepgram API key not configured")
        
        self.client = DeepgramClient(self.api_key)
        self.wer = 0.0  # Track Word Error Rate
    
    async def transcribe_stream(
        self,
        audio_stream: AsyncIterator[bytes],
        language: Optional[str] = None,
        sample_rate: int = 16000
    ) -> AsyncIterator[str]:
        """Transcribe audio stream using Deepgram"""
        try:
            options = LiveOptions(
                model="nova-2",
                language=language or "en-US",
                sample_rate=sample_rate,
                encoding="linear16",
                interim_results=True,
                punctuate=True,
                endpointing=300
            )
            
            connection = self.client.listen.websocket.v("1")
            
            if not connection.start(options):
                raise Exception("Failed to start Deepgram connection")
            
            async for audio_chunk in audio_stream:
                connection.send(audio_chunk)
            
            async for event in connection:
                if event.channel.alternatives:
                    transcript = event.channel.alternatives[0].transcript
                    if transcript:
                        yield transcript
            
            connection.finish()
            
        except Exception as e:
            logger.error(f"Deepgram transcription error: {e}")
            raise
    
    async def transcribe_file(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """Transcribe audio file using Deepgram"""
        try:
            with open(audio_file_path, "rb") as audio_file:
                payload = {"buffer": audio_file}
            
            options = PrerecordedOptions(
                model="nova-2",
                language=language or "en-US",
                punctuate=True
            )
            
            response = self.client.listen.rest.v("1").transcribe_file(payload, options)
            
            if response.results and response.results.channels:
                transcript = response.results.channels[0].alternatives[0].transcript
                return transcript
            
            return ""
        except Exception as e:
            logger.error(f"Deepgram file transcription error: {e}")
            raise
    
    def get_wer(self) -> float:
        """Get Word Error Rate"""
        return self.wer
