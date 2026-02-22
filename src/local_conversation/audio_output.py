"""
Audio Output Handler
Plays audio responses through speakers
"""
import logging
import pyaudio
import io
import wave
import asyncio
from typing import AsyncIterator, Tuple
from pydub import AudioSegment

logger = logging.getLogger(__name__)


class AudioOutput:
    """Handles audio playback"""
    
    def __init__(
        self,
        sample_rate: int = 24000,  # Common TTS sample rate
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
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup"""
        self.stop()
        self.audio.terminate()
    
    def start_stream(self):
        """Start audio output stream"""
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                output=True,
                frames_per_buffer=self.chunk_size
            )
            logger.info("Audio output stream started")
        except Exception as e:
            logger.error(f"Failed to start audio output stream: {e}")
            raise
    
    def stop(self):
        """Stop audio stream"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
    
    async def play_audio(self, audio_data: bytes):
        """
        Play audio data
        
        Args:
            audio_data: Audio data as bytes (WAV, MP3, or raw PCM)
        """
        if not self.stream:
            self.start_stream()
        
        try:
            # Detect and convert audio format
            pcm_data, sample_rate = self._convert_to_pcm(audio_data)
            
            # Update sample rate if needed
            if sample_rate != self.sample_rate:
                self.sample_rate = sample_rate
                self.stop()
                self.start_stream()
            
            # Play audio in chunks
            chunk_size = self.chunk_size * 2  # 16-bit = 2 bytes per sample
            for i in range(0, len(pcm_data), chunk_size):
                chunk = pcm_data[i:i + chunk_size]
                if chunk:
                    self.stream.write(chunk)
                    await asyncio.sleep(0.01)
        except Exception as e:
            logger.error(f"Error playing audio: {e}")
    
    def _convert_to_pcm(self, audio_data: bytes) -> Tuple[bytes, int]:
        """
        Convert audio data to PCM format
        
        Returns:
            Tuple of (pcm_data, sample_rate)
        """
        try:
            # Try to detect format
            if audio_data.startswith(b'RIFF'):
                # WAV format
                return self._extract_pcm_from_wav(audio_data)
            elif audio_data.startswith(b'\xff\xfb') or audio_data.startswith(b'ID3'):
                # MP3 format
                audio_segment = AudioSegment.from_mp3(io.BytesIO(audio_data))
                # Convert to 16-bit PCM
                pcm_data = audio_segment.raw_data
                return pcm_data, audio_segment.frame_rate
            else:
                # Assume raw PCM
                return audio_data, self.sample_rate
        except Exception as e:
            logger.warning(f"Could not detect audio format, treating as raw PCM: {e}")
            return audio_data, self.sample_rate
    
    async def play_stream(self, audio_stream: AsyncIterator[bytes]):
        """
        Play audio from async stream
        
        Args:
            audio_stream: Async iterator of audio chunks
        """
        if not self.stream:
            self.start_stream()
        
        try:
            async for chunk in audio_stream:
                if chunk:
                    self.stream.write(chunk)
                    await asyncio.sleep(0.01)
        except Exception as e:
            logger.error(f"Error playing audio stream: {e}")
    
    def _extract_pcm_from_wav(self, wav_data: bytes) -> Tuple[bytes, int]:
        """Extract PCM data from WAV file"""
        try:
            wav_file = io.BytesIO(wav_data)
            with wave.open(wav_file, 'rb') as wf:
                sample_rate = wf.getframerate()
                pcm_data = wf.readframes(wf.getnframes())
                return pcm_data, sample_rate
        except Exception as e:
            logger.error(f"Error extracting PCM from WAV: {e}")
            return wav_data, self.sample_rate  # Return as-is if extraction fails
    
    @staticmethod
    def list_devices():
        """List available audio output devices"""
        audio = pyaudio.PyAudio()
        devices = []
        try:
            for i in range(audio.get_device_count()):
                info = audio.get_device_info_by_index(i)
                if info['maxOutputChannels'] > 0:
                    devices.append({
                        'index': i,
                        'name': info['name'],
                        'channels': info['maxOutputChannels'],
                        'sample_rate': int(info['defaultSampleRate'])
                    })
        finally:
            audio.terminate()
        return devices
