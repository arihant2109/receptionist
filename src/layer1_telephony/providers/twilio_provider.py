"""
Twilio telephony provider implementation
"""
import logging
from typing import Dict, Any
from twilio.twiml.voice_response import VoiceResponse, Gather, Say, Dial

from src.config import settings
from src.layer1_telephony.providers.base_provider import BaseTelephonyProvider

logger = logging.getLogger(__name__)


class TwilioProvider(BaseTelephonyProvider):
    """Twilio implementation of telephony provider"""
    
    def __init__(self):
        self.account_sid = settings.twilio_account_sid
        self.auth_token = settings.twilio_auth_token
        self.phone_number = settings.twilio_phone_number
        
        if not all([self.account_sid, self.auth_token, self.phone_number]):
            raise ValueError("Twilio credentials not configured")
    
    async def create_call_response(self, call_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create TwiML response for incoming call"""
        response = VoiceResponse()
        
        # Greeting
        say = Say(
            voice='alice',
            language='en-US',
            text="Hello! Thank you for calling. I'm your AI receptionist. How can I help you today?"
        )
        response.append(say)
        
        # Gather user input (speech or DTMF)
        gather = Gather(
            input='speech dtmf',
            timeout=5,
            speech_timeout='auto',
            action='/api/v1/telephony/handle-input',
            method='POST'
        )
        response.append(gather)
        
        # Fallback if no input
        response.say("I didn't catch that. Please try again.")
        
        return {"twiml": str(response)}
    
    async def transfer_call(self, call_id: str, target_number: str) -> bool:
        """Transfer call using Twilio"""
        try:
            from twilio.rest import Client
            
            client = Client(self.account_sid, self.auth_token)
            
            # Update call to transfer
            call = client.calls(call_id).update(
                twiml=f'<Response><Dial>{target_number}</Dial></Response>'
            )
            
            logger.info(f"Call {call_id} transferred to {target_number}")
            return True
        except Exception as e:
            logger.error(f"Failed to transfer call {call_id}: {e}")
            return False
    
    async def handle_dtmf(self, call_id: str, digits: str) -> Dict[str, Any]:
        """Handle DTMF input"""
        response = VoiceResponse()
        
        # Map DTMF to actions
        if digits == "0":
            # Transfer to human
            response.say("Transferring you to a human agent.")
            dial = Dial()
            dial.number("+1234567890")  # Configure agent number
            response.append(dial)
        elif digits == "1":
            response.say("You selected option 1.")
        elif digits == "2":
            response.say("You selected option 2.")
        else:
            response.say("I didn't recognize that option.")
        
        return {"twiml": str(response)}
    
    async def start_recording(self, call_id: str) -> bool:
        """Start recording call"""
        try:
            from twilio.rest import Client
            
            client = Client(self.account_sid, self.auth_token)
            recording = client.calls(call_id).recordings.create()
            
            logger.info(f"Started recording for call {call_id}: {recording.sid}")
            return True
        except Exception as e:
            logger.error(f"Failed to start recording for call {call_id}: {e}")
            return False
    
    async def stop_recording(self, call_id: str) -> bool:
        """Stop recording call"""
        # Twilio handles recording automatically
        return True
