"""
ElevenLabs TTS provider implementation
"""
import logging
from typing import AsyncIterator, Optional

from src.config import settings

logger = logging.getLogger(__name__)

# Try to import ElevenLabs - handle both old and new API versions
try:
    from elevenlabs.client import ElevenLabs
    ELEVENLABS_AVAILABLE = True
    ELEVENLABS_NEW_API = True
except ImportError:
    try:
        from elevenlabs import generate, set_api_key
        ELEVENLABS_AVAILABLE = True
        ELEVENLABS_NEW_API = False
    except ImportError:
        ELEVENLABS_AVAILABLE = False
        ELEVENLABS_NEW_API = False


class ElevenLabsTTS:
    """ElevenLabs Text-to-Speech implementation"""
    
    def __init__(self):
        if not ELEVENLABS_AVAILABLE:
            raise ImportError(
                "ElevenLabs package not installed. Install with: pip install elevenlabs"
            )
        
        self.api_key = settings.elevenlabs_api_key
        if not self.api_key:
            raise ValueError("ElevenLabs API key not configured")
        
        if ELEVENLABS_NEW_API:
            self.client = ElevenLabs(api_key=self.api_key)
        else:
            set_api_key(self.api_key)
            self.client = None
        
        self.cancel_flag = False
    
    async def synthesize_stream(
        self,
        text: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> AsyncIterator[bytes]:
        """Synthesize speech in streaming chunks"""
        try:
            voice = voice_id or "21m00Tcm4TlvDq8ikWAM"  # Default voice
            
            if ELEVENLABS_NEW_API:
                # New API (v2.x+)
                audio_generator = self.client.text_to_speech.convert_stream(
                    text=text,
                    voice_id=voice,
                    model_id="eleven_multilingual_v1",
                    output_format="mp3_44100_128"
                )
                
                for chunk in audio_generator:
                    if self.cancel_flag:
                        break
                    yield chunk
            else:
                # Old API (v0.x)
                from elevenlabs import generate
                audio_stream = generate(
                    text=text,
                    voice=voice,
                    model="eleven_monolingual_v1",
                    stream=True
                )
                
                for chunk in audio_stream:
                    if self.cancel_flag:
                        break
                    yield chunk
            
            self.cancel_flag = False
            
        except Exception as e:
            logger.error(f"ElevenLabs synthesis error: {e}")
            raise
    
    async def synthesize_file(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> str:
        """Synthesize speech and save to file"""
        try:
            voice = voice_id or "21m00Tcm4TlvDq8ikWAM"
            
            if ELEVENLABS_NEW_API:
                # New API (v2.x+)
                audio = self.client.text_to_speech.convert(
                    text=text,
                    voice_id=voice,
                    model_id="eleven_monolingual_v1",
                    output_format="mp3_44100_128"
                )
                
                with open(output_path, "wb") as f:
                    for chunk in audio:
                        f.write(chunk)
            else:
                # Old API (v0.x)
                from elevenlabs import generate
                audio = generate(
                    text=text,
                    voice=voice,
                    model="eleven_monolingual_v1"
                )
                
                with open(output_path, "wb") as f:
                    for chunk in audio:
                        f.write(chunk)
            
            return output_path
        except Exception as e:
            logger.error(f"ElevenLabs file synthesis error: {e}")
            raise
    
    def cancel_synthesis(self):
        """Cancel ongoing synthesis"""
        self.cancel_flag = True
