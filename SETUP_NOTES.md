# Setup Notes

## Installing Dependencies

### 1. Python Packages
```bash
pip install -r requirements.txt
```

### 2. PyAudio Installation (Windows)
PyAudio requires special handling on Windows:
```bash
# Option 1: Use pipwin
pip install pipwin
pipwin install pyaudio

# Option 2: Download wheel file
# Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Download appropriate wheel for your Python version
pip install PyAudio-0.2.14-cp310-cp310-win_amd64.whl
```

### 3. FFmpeg Installation (Required for MP3 audio support)

**Windows:**
1. Download FFmpeg from: https://ffmpeg.org/download.html
2. Extract and add to PATH, or use chocolatey:
   ```bash
   choco install ffmpeg
   ```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### 4. Redis (Optional, for conversation state)
If you want persistent conversation state:
```bash
# Windows (using WSL or Docker)
# Linux/macOS
sudo apt-get install redis-server
# or
brew install redis
```

## Troubleshooting

### ElevenLabs Import Error
If you get `ModuleNotFoundError: No module named 'elevenlabs.client'`:
```bash
pip install --upgrade elevenlabs
```

### FFmpeg Warning
If you see: `Couldn't find ffmpeg or avconv`:
- Install FFmpeg (see above)
- The system will still work but may have limited audio format support
- WAV files will work without FFmpeg

### PyAudio Installation Issues
- Make sure you have the correct Python version
- On Windows, use pipwin or download pre-built wheels
- On Linux, install portaudio: `sudo apt-get install portaudio19-dev`
