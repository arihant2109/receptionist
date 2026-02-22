"""
Local Conversation Loop
Main loop for microphone-based conversation
"""
import logging
import asyncio
import uuid
from typing import Optional

from src.local_conversation.microphone_input import MicrophoneInput
from src.local_conversation.audio_output import AudioOutput
from src.layer2_speech.stt_manager import STTManager
from src.layer2_speech.tts_manager import TTSManager
from src.layer3_conversation.conversation_manager import ConversationManager

logger = logging.getLogger(__name__)


class ConversationLoop:
    """Manages the local conversation loop"""
    
    def __init__(self):
        self.session_id = str(uuid.uuid4())
        self.stt_manager = STTManager()
        self.tts_manager = TTSManager()
        self.conversation_manager = ConversationManager()
        self.mic = MicrophoneInput()
        self.audio_output = AudioOutput()
        self.is_running = False
        self.silence_threshold = 1.0  # seconds of silence before processing
    
    async def start(self):
        """Start the conversation loop"""
        self.is_running = True
        logger.info(f"Starting conversation session: {self.session_id}")
        
        # Initialize audio
        self.mic.start_stream()
        self.audio_output.start_stream()
        
        # Greeting
        await self._speak("Hello! I'm your AI assistant. How can I help you today?")
        
        try:
            while self.is_running:
                # Capture user input
                user_text = await self._listen_and_transcribe()
                
                if not user_text or user_text.strip().lower() in ['quit', 'exit', 'goodbye', 'bye']:
                    await self._speak("Goodbye! Have a great day!")
                    break
                
                # Process through conversation engine
                response_data = await self.conversation_manager.process_user_input(
                    self.session_id,
                    user_text
                )
                
                # Speak response
                await self._speak(response_data["response"])
                
        except KeyboardInterrupt:
            logger.info("Conversation interrupted by user")
        except Exception as e:
            logger.error(f"Error in conversation loop: {e}")
        finally:
            await self.cleanup()
    
    async def _listen_and_transcribe(self) -> str:
        """Listen to microphone and transcribe"""
        logger.info("Listening... (speak now)")
        
        # Capture audio (record for a few seconds or until silence)
        audio_data = await self.mic.capture_audio(duration_seconds=5.0)
        
        if not audio_data:
            return ""
        
        # Save to temporary file for transcription
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_path = tmp_file.name
            self.mic.save_to_wav(audio_data, tmp_path)
        
        try:
            # Transcribe
            transcription = await self.stt_manager.transcribe_file(tmp_path)
            logger.info(f"User said: {transcription}")
            return transcription
        finally:
            # Cleanup temp file
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    
    async def _speak(self, text: str):
        """Synthesize and play speech"""
        logger.info(f"Assistant: {text}")
        
        try:
            # Use streaming TTS for better performance
            audio_chunks = []
            async for chunk in self.tts_manager.synthesize_stream(text):
                audio_chunks.append(chunk)
            
            # Combine chunks and play
            if audio_chunks:
                audio_data = b''.join(audio_chunks)
                await self.audio_output.play_audio(audio_data)
        except Exception as e:
            logger.error(f"Error in speech synthesis/playback: {e}")
            # Fallback to file-based approach
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
                tmp_path = tmp_file.name
            
            try:
                # Generate audio file
                await self.tts_manager.synthesize_file(text, tmp_path)
                
                # Read and play audio
                with open(tmp_path, 'rb') as f:
                    audio_data = f.read()
                    await self.audio_output.play_audio(audio_data)
            finally:
                # Cleanup temp file
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
    
    async def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up conversation session")
        self.is_running = False
        self.mic.stop()
        self.audio_output.stop()
        
        # End conversation
        await self.conversation_manager.end_conversation(self.session_id)
    
    def stop(self):
        """Stop the conversation loop"""
        self.is_running = False


async def run_local_conversation():
    """Main entry point for local conversation"""
    loop = ConversationLoop()
    await loop.start()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    asyncio.run(run_local_conversation())
