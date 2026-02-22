"""
Azure Neural TTS provider implementation
"""
import logging
from typing import AsyncIterator, Optional

logger = logging.getLogger(__name__)

# Lazy import - only import when Azure TTS is actually used
_speechsdk = None


def _get_speechsdk():
    """Lazy import Azure Speech SDK"""
    global _speechsdk
    if _speechsdk is None:
        try:
            import azure.cognitiveservices.speech as speechsdk
            _speechsdk = speechsdk
        except ImportError:
            raise ImportError(
                "Azure Cognitive Services Speech SDK not installed. "
                "Install with: pip install azure-cognitiveservices-speech"
            )
    return _speechsdk


class AzureTTS:
    """Azure Neural TTS implementation"""
    
    def __init__(self):
        # Lazy import check
        _get_speechsdk()
        
        # Configure from settings
        self.speech_key = None
        self.speech_region = None
        self.cancel_flag = False
    
    async def synthesize_stream(
        self,
        text: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> AsyncIterator[bytes]:
        """Synthesize speech in streaming chunks"""
        speechsdk = _get_speechsdk()
        
        # Azure TTS implementation
        speech_config = speechsdk.SpeechConfig(
            subscription=self.speech_key,
            region=self.speech_region
        )
        
        synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config)
        
        if ssml:
            result = synthesizer.speak_ssml_async(text).get()
        else:
            result = synthesizer.speak_text_async(text).get()
        
        if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
            yield result.audio_data
    
    async def synthesize_file(
        self,
        text: str,
        output_path: str,
        voice_id: Optional[str] = None,
        ssml: bool = False
    ) -> str:
        """Synthesize speech and save to file"""
        audio_data = b""
        async for chunk in self.synthesize_stream(text, voice_id, ssml):
            audio_data += chunk
        
        with open(output_path, "wb") as f:
            f.write(audio_data)
        
        return output_path
    
    def cancel_synthesis(self):
        """Cancel ongoing synthesis"""
        self.cancel_flag = True
