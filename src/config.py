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
    
    # Speech Processing
    stt_provider: str = Field(default="groq", alias="STT_PROVIDER")
    deepgram_api_key: Optional[str] = Field(default=None, alias="DEEPGRAM_API_KEY")
    tts_provider: str = Field(default="elevenlabs", alias="TTS_PROVIDER")
    elevenlabs_api_key: Optional[str] = Field(default=None, alias="ELEVENLABS_API_KEY")
    
    # LLM
    llm_provider: str = Field(default="groq", alias="LLM_PROVIDER")
    groq_api_key: Optional[str] = Field(default=None, alias="GROQ_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    llm_model: str = Field(default="llama-3.3-70b-versatile", alias="LLM_MODEL")
    
    # CRM
    crm_provider: str = Field(default="hubspot", alias="CRM_PROVIDER")
    hubspot_api_key: Optional[str] = Field(default=None, alias="HUBSPOT_API_KEY")
    
    # Calendar
    calendar_provider: str = Field(default="google", alias="CALENDAR_PROVIDER")
    google_calendar_credentials_path: Optional[str] = Field(
        default=None, alias="GOOGLE_CALENDAR_CREDENTIALS_PATH"
    )
    
    # Ticketing
    ticketing_provider: str = Field(default="zendesk", alias="TICKETING_PROVIDER")
    zendesk_subdomain: Optional[str] = Field(default=None, alias="ZENDESK_SUBDOMAIN")
    zendesk_email: Optional[str] = Field(default=None, alias="ZENDESK_EMAIL")
    zendesk_api_token: Optional[str] = Field(default=None, alias="ZENDESK_API_TOKEN")
    
    # Storage
    aws_access_key_id: Optional[str] = Field(default=None, alias="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: Optional[str] = Field(default=None, alias="AWS_SECRET_ACCESS_KEY")
    aws_s3_bucket: Optional[str] = Field(default=None, alias="AWS_S3_BUCKET")
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    
    # Redis
    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_password: Optional[str] = Field(default=None, alias="REDIS_PASSWORD")
    
    # Database
    database_url: str = Field(
        default="postgresql://user:password@localhost:5432/voice_receptionist",
        alias="DATABASE_URL"
    )
    
    # Call Recording
    call_recording_enabled: bool = Field(default=True, alias="CALL_RECORDING_ENABLED")
    call_recording_retention_days: int = Field(default=90, alias="CALL_RECORDING_RETENTION_DAYS")
    
    class Config:
        # Look for .env file in multiple locations
        env_file = _find_env_file()
        case_sensitive = False


# Global settings instance
settings = Settings()
