"""
Text-to-Speech Manager
Handles streaming TTS with multiple provider support
"""
import logging
from typing import AsyncIterator, Optional
from enum import Enum

from src.config import settings

logger = logging.getLogger(__name__)

# Lazy imports to avoid errors when providers aren't installed
try:
    from src.layer2_speech.providers.coqui_tts import CoquiTTS
    COQUI_AVAILABLE = True
except ImportError as e:
    COQUI_AVAILABLE = False
    logger.warning(f"Coqui TTS not available: {e}")

try:
    from src.layer2_speech.providers.elevenlabs_tts import ElevenLabsTTS
    ELEVENLABS_AVAILABLE = True
except ImportError as e:
    ELEVENLABS_AVAILABLE = False
    logger.warning(f"ElevenLabs TTS not available: {e}")

try:
    from src.layer2_speech.providers.azure_tts import AzureTTS
    AZURE_AVAILABLE = True
except ImportError as e:
    AZURE_AVAILABLE = False
    logger.warning(f"Azure TTS not available: {e}")

try:
    from src.layer2_speech.providers.cartesia_tts import CartesiaTTS
    CARTESIA_AVAILABLE = True
except ImportError as e:
    CARTESIA_AVAILABLE = False
    logger.warning(f"Cartesia TTS not available: {e}")


class TTSProvider(str, Enum):
    """Supported TTS providers"""
    COQUI = "coqui"  # Offline, no API keys (default)
    ELEVENLABS = "elevenlabs"
    AZURE = "azure"
    CARTESIA = "cartesia"


class TTSManager:
    """Manages Text-to-Speech operations"""
    
    def __init__(self):
        self.provider_name = settings.tts_provider.lower()
        self.provider = self._initialize_provider()
        self.barge_in_enabled = True
    
    def _initialize_provider(self):
        """Initialize the appropriate TTS provider"""
        if self.provider_name == TTSProvider.COQUI:
            if not COQUI_AVAILABLE:
                raise ImportError(
                    "Coqui TTS not available. Install with: pip install TTS"
                )
            return CoquiTTS(model_name=settings.tts_model)
        elif self.provider_name == TTSProvider.ELEVENLABS:
            if not ELEVENLABS_AVAILABLE:
                raise ImportError(
                    "ElevenLabs TTS not available. Install with: pip install elevenlabs"
                )
            return ElevenLabsTTS()
        elif self.provider_name == TTSProvider.AZURE:
            if not AZURE_AVAILABLE:
                raise ImportError(
                    "Azure TTS not available. Install with: pip install azure-cognitiveservices-speech"
                )
            return AzureTTS()
        elif self.provider_name == TTSProvider.CARTESIA:
            if not CARTESIA_AVAILABLE:
                raise ImportError("Cartesia TTS not available")
            return CartesiaTTS()
        else:
            raise ValueError(
                f"Unsupported TTS provider: {self.provider_name}. "
                "Use: coqui (offline), elevenlabs, azure, or cartesia"
            )
    
    async def synthesize_stream(
        self,
        text: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> AsyncIterator[bytes]:
        """
        Synthesize speech from text in streaming chunks
        
        Args:
            text: Text to synthesize (or SSML if ssml=True)
            voice_id: Voice identifier (optional)
            ssml: Whether input is SSML format
        
        Yields:
            Audio chunks as bytes
        """
        async for chunk in self.provider.synthesize_stream(text, voice_id, ssml):
            yield chunk
    
    async def synthesize_file(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> str:
        """
        Synthesize speech and save to file
        
        Args:
            text: Text to synthesize
            output_path: Output file path
            voice_id: Voice identifier (optional)
            ssml: Whether input is SSML format
        
        Returns:
            Path to generated audio file
        """
        return await self.provider.synthesize_file(text, output_path, voice_id, ssml)
    
    def cancel_synthesis(self):
        """Cancel ongoing synthesis (for barge-in)"""
        self.provider.cancel_synthesis()
    
    def enable_barge_in(self, enabled: bool = True):
        """Enable or disable barge-in detection"""
        self.barge_in_enabled = enabled
