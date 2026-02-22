"""
Microphone Input Handler
Captures audio from microphone for local conversation
"""
import logging
import asyncio
import pyaudio
import wave
import io
from typing import AsyncIterator, Optional

logger = logging.getLogger(__name__)


class MicrophoneInput:
    """Handles microphone audio capture"""
    
    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_size: int = 1024,
        channels: int = 1,
        format: int = pyaudio.paInt16
    ):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.format = format
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_recording = False
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup"""
        self.stop()
        self.audio.terminate()
    
    def start_stream(self):
        """Start audio stream"""
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            self.is_recording = True
            logger.info("Microphone stream started")
        except Exception as e:
            logger.error(f"Failed to start microphone stream: {e}")
            raise
    
    def stop(self):
        """Stop audio stream"""
        if self.stream:
            self.is_recording = False
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
            logger.info("Microphone stream stopped")
    
    async def capture_audio(self, duration_seconds: Optional[float] = None) -> bytes:
        """
        Capture audio for specified duration or until silence
        
        Args:
            duration_seconds: Duration to record (None = until silence detected)
        
        Returns:
            Audio data as bytes
        """
        if not self.stream:
            self.start_stream()
        
        frames = []
        frames_to_capture = int(self.sample_rate / self.chunk_size * duration_seconds) if duration_seconds else None
        
        try:
            frame_count = 0
            while self.is_recording:
                if frames_to_capture and frame_count >= frames_to_capture:
                    break
                
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                frames.append(data)
                frame_count += 1
                
                # Small delay to prevent CPU spinning
                await asyncio.sleep(0.01)
            
            # Convert frames to bytes
            audio_data = b''.join(frames)
            return audio_data
        except Exception as e:
            logger.error(f"Error capturing audio: {e}")
            return b''
    
    async def capture_stream(self) -> AsyncIterator[bytes]:
        """
        Continuously capture audio chunks
        
        Yields:
            Audio chunks as bytes
        """
        if not self.stream:
            self.start_stream()
        
        try:
            while self.is_recording:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                yield data
                await asyncio.sleep(0.01)
        except Exception as e:
            logger.error(f"Error in audio stream: {e}")
    
    def save_to_wav(self, audio_data: bytes, filepath: str):
        """Save audio data to WAV file"""
        try:
            with wave.open(filepath, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(audio_data)
            logger.info(f"Audio saved to {filepath}")
        except Exception as e:
            logger.error(f"Error saving audio: {e}")
    
    @staticmethod
    def list_devices():
        """List available audio input devices"""
        audio = pyaudio.PyAudio()
        devices = []
        try:
            for i in range(audio.get_device_count()):
                info = audio.get_device_info_by_index(i)
                if info['maxInputChannels'] > 0:
                    devices.append({
                        'index': i,
                        'name': info['name'],
                        'channels': info['maxInputChannels'],
                        'sample_rate': int(info['defaultSampleRate'])
                    })
        finally:
            audio.terminate()
        return devices
