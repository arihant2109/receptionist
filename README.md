# AI Voice Receptionist System

Production-grade AI Voice Receptionist system with local microphone-enabled conversation. The system manages qualification workflows, appointment booking, CRM updates, and provides natural voice interactions.

## Architecture Overview

The system consists of four tightly integrated layers:

1. **Layer 2 - Speech Processing Pipeline**: Converts bidirectional audio to text and back with minimal latency
2. **Layer 3 - Conversation Engine**: Manages dialogue state, intent classification, slot filling, and response generation
3. **Layer 4 - Integration & Automation Layer**: Connects to CRM, calendar, ticketing, and booking systems
4. **Layer 5 - Monitoring, Logging & Improvement**: Provides observability, alerting, and quality monitoring

**Local Conversation System**: Microphone-enabled interface for real-time voice conversations on your local machine.

## Objectives

- Deploy AI voice agents that answer 100% of inbound calls without human intervention for routine interactions
- Achieve first-call resolution rates above 80% for standard flows
- Maintain call failure rate below 2% in production
- Integrate seamlessly with existing CRM, calendar, and ticketing infrastructure
- Provide full call logging, outcome tracking, and quality monitoring dashboards

## Technology Stack

- **Audio I/O**: PyAudio for microphone input and speaker output
- **STT**: Faster-Whisper (default, offline), Groq, Deepgram
- **TTS**: Coqui TTS (default, offline), ElevenLabs, Azure, Cartesia
- **LLM**: Groq (default, e.g. Llama 3.3 70B), Claude 3.5 Sonnet, or OpenAI GPT-4o
- **Integrations**: Gmail (CRM + ticketing), Google Calendar (appointments) - runs locally, no AWS/Zendesk/Salesforce/HubSpot
- **Monitoring**: Grafana or Datadog

## Project Structure

```
.
├── src/
│   ├── local_conversation/    # Local microphone-based conversation
│   ├── layer2_speech/         # Speech Processing Pipeline
│   ├── layer3_conversation/   # Conversation Engine
│   ├── layer4_integrations/   # Integration & Automation
│   └── layer5_monitoring/     # Monitoring & Logging
├── config/                     # Configuration files
├── tests/                      # Test suites
├── docs/                       # Documentation
└── scripts/                   # Deployment and utility scripts
```

## Getting Started

### Local Conversation Mode (Recommended)

1. Install dependencies: `pip install -r requirements.txt`
   - **Note**: On Windows, you may need to install PyAudio separately: `pip install pipwin && pipwin install pyaudio`
   - On Linux: `sudo apt-get install portaudio19-dev python3-pyaudio`
   - On macOS: `brew install portaudio && pip install pyaudio`

2. Configure environment variables (see `.env.example`):
   - **Offline mode (default)**: STT=Faster-Whisper, TTS=Coqui — no API keys needed
   - **LLM**: Set `GROQ_API_KEY` for Groq (or use another LLM provider)
   - **Gmail/Calendar**: Run `python scripts/generate_google_token.py` once, then set `GOOGLE_CREDENTIALS_PATH=token.json`

3. Run local conversation:
   ```bash
   python run_local.py
   ```
   Or:
   ```bash
   python -m src.local_conversation.cli
   ```

The system will:
- Capture audio from your microphone
- Transcribe using Faster-Whisper (offline) or Groq/Deepgram
- Process through conversation engine
- Generate responses using Groq LLM
- Speak responses using Coqui TTS (offline) or ElevenLabs/Azure

**Say "quit", "exit", or "goodbye" to end the conversation.**

### API Mode (Optional)

Run the FastAPI server: `python src/main.py`

## Development Phases

- **Week 1**: Discovery & Requirements
- **Week 2**: Architecture & Environment Setup
- **Week 3+**: Implementation of all layers
