"""
Telephony Manager - Handles call routing and telephony provider abstraction
"""
import asyncio
import logging
from typing import Optional, Dict, Any
from enum import Enum

from src.config import settings
from src.layer1_telephony.providers.twilio_provider import TwilioProvider
from src.layer1_telephony.providers.vapi_provider import VapiProvider
from src.layer1_telephony.providers.retell_provider import RetellProvider

logger = logging.getLogger(__name__)


class TelephonyProvider(str, Enum):
    """Supported telephony providers"""
    TWILIO = "twilio"
    VAPI = "vapi"
    RETELL = "retell"
    #GUPSHUP="gupshup"
    #MSG91="msg91"
    


class TelephonyManager:
    """Manages telephony operations across different providers"""
    
    def __init__(self):
        self.provider_name = settings.telephony_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize the appropriate telephony provider"""
        if self.provider_name == TelephonyProvider.TWILIO:
            return TwilioProvider()
        elif self.provider_name == TelephonyProvider.VAPI:
            return VapiProvider()
        elif self.provider_name == TelephonyProvider.RETELL:
            return RetellProvider()
        else:
            raise ValueError(f"Unsupported telephony provider: {self.provider_name}")
    
    async def handle_incoming_call(self, call_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle an incoming call
        
        Args:
            call_data: Call metadata (caller ID, phone number, etc.)
        
        Returns:
            Response data for the telephony provider
        """
        logger.info(f"Incoming call from {call_data.get('from')}")
        
        # Route call to conversation engine
        response = await self.provider.create_call_response(call_data)
        
        return response
    
    async def handle_call_event(self, event_type: str, event_data: Dict[str, Any]):
        """
        Handle call events (ring, answer, hold, transfer, complete, error)
        
        Args:
            event_type: Type of event
            event_data: Event metadata
        """
        logger.info(f"Call event: {event_type} - {event_data.get('call_id')}")
        
        # Process event based on type
        if event_type == "answer":
            await self._on_call_answered(event_data)
        elif event_type == "complete":
            await self._on_call_completed(event_data)
        elif event_type == "error":
            await self._on_call_error(event_data)
    
    async def _on_call_answered(self, event_data: Dict[str, Any]):
        """Handle call answered event"""
        # Initialize conversation state
        # Start audio streaming
        pass
    
    async def _on_call_completed(self, event_data: Dict[str, Any]):
        """Handle call completed event"""
        # Save call logs
        # Trigger post-call actions
        pass
    
    async def _on_call_error(self, event_data: Dict[str, Any]):
        """Handle call error event"""
        # Log error
        # Trigger alerts if needed
        logger.error(f"Call error: {event_data}")
    
    async def transfer_call(self, call_id: str, target_number: str) -> bool:
        """
        Transfer call to human agent
        
        Args:
            call_id: Call identifier
            target_number: Phone number to transfer to
        
        Returns:
            Success status
        """
        return await self.provider.transfer_call(call_id, target_number)
    
    async def handle_dtmf(self, call_id: str, digits: str) -> Dict[str, Any]:
        """
        Handle DTMF (touch-tone) input
        
        Args:
            call_id: Call identifier
            digits: DTMF digits pressed
        
        Returns:
            Response data
        """
        logger.info(f"DTMF input for call {call_id}: {digits}")
        return await self.provider.handle_dtmf(call_id, digits)
