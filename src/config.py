"""
Configuration management for the AI Voice Receptionist system
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


def _find_env_file():
    """Find .env file in project root or src directory"""
    # Get the project root (where this file is located)
    current_file = Path(__file__)
    project_root = current_file.parent.parent  # Go up from src/config.py to project root
    src_dir = current_file.parent  # src directory
    
    # Check multiple locations
    env_locations = [
        project_root / ".env",  # Project root
        src_dir / ".env",       # src directory
        Path(".env"),           # Current working directory
    ]
    
    for env_path in env_locations:
        if env_path.exists():
            return str(env_path)
    
    # Return default if not found (will use environment variables)
    return ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Environment
    environment: str = Field(default="development", alias="ENVIRONMENT")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_port: int = Field(default=8000, alias="API_PORT")
    
    # Telephony
    telephony_provider: str = Field(default="twilio", alias="TELEPHONY_PROVIDER")
    twilio_account_sid: Optional[str] = Field(default=None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: Optional[str] = Field(default=None, alias="TWILIO_AUTH_TOKEN")
    twilio_phone_number: Optional[str] = Field(default=None, alias="TWILIO_PHONE_NUMBER")
    
    # Speech Processing (faster_whisper + coqui = offline, no API keys)
    stt_provider: str = Field(default="faster_whisper", alias="STT_PROVIDER")
    stt_model: str = Field(default="base", alias="STT_MODEL")  # base, small, medium, large-v3
    deepgram_api_key: Optional[str] = Field(default=None, alias="DEEPGRAM_API_KEY")
    tts_provider: str = Field(default="coqui", alias="TTS_PROVIDER")
    tts_model: str = Field(
        default="tts_models/en/ljspeech/tacotron2-DDC",
        alias="TTS_MODEL",
    )
    elevenlabs_api_key: Optional[str] = Field(default=None, alias="ELEVENLABS_API_KEY")
    
    # LLM
    llm_provider: str = Field(default="groq", alias="LLM_PROVIDER")
    groq_api_key: Optional[str] = Field(default=None, alias="GROQ_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    llm_model: str = Field(default="llama-3.3-70b-versatile", alias="LLM_MODEL")
    
    # CRM (gmail = local, uses Gmail for contacts/activity)
    crm_provider: str = Field(default="gmail", alias="CRM_PROVIDER")
    
    # Calendar (google = local, uses Google Calendar for appointments)
    calendar_provider: str = Field(default="google", alias="CALENDAR_PROVIDER")
    google_credentials_path: Optional[str] = Field(
        default=None, alias="GOOGLE_CREDENTIALS_PATH"
    )
    google_calendar_credentials_path: Optional[str] = Field(
        default=None, alias="GOOGLE_CALENDAR_CREDENTIALS_PATH"
    )
    
    # Ticketing (gmail = local, tickets as emails)
    ticketing_provider: str = Field(default="gmail", alias="TICKETING_PROVIDER")
    gmail_support_email: Optional[str] = Field(
        default=None, alias="GMAIL_SUPPORT_EMAIL"
    )
    
    # Local storage (no AWS - logs saved to local directory)
    local_logs_dir: str = Field(default="logs", alias="LOCAL_LOGS_DIR")
    
    # Redis
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_password: Optional[str] = Field(default=None, alias="REDIS_PASSWORD")
    
    # Database
    database_url: str = Field(
        default="postgresql://user:password@localhost:5432/voice_receptionist",
        alias="DATABASE_URL"
    )
    
    # Monitoring
    prometheus_port: int = Field(default=9090, alias="PROMETHEUS_PORT")
    grafana_url: Optional[str] = Field(default=None, alias="GRAFANA_URL")
    
    # Call Recording
    call_recording_enabled: bool = Field(default=True, alias="CALL_RECORDING_ENABLED")
    call_recording_retention_days: int = Field(default=90, alias="CALL_RECORDING_RETENTION_DAYS")
    
    class Config:
        # Look for .env file in multiple locations
        env_file = _find_env_file()
        case_sensitive = False


# Global settings instance
settings = Settings()
