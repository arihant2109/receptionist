"""
Conversation Manager - Orchestrates conversation flow
"""
import logging
from typing import Dict, Any, Optional
import redis
import json

from src.config import settings
from src.layer3_conversation.conversation_state import ConversationState, Intent
from src.layer3_conversation.llm_manager import LLMManager
from src.layer3_conversation.flows.booking_flow import BookingFlow
from src.layer3_conversation.flows.qualification_flow import QualificationFlow
from src.layer3_conversation.flows.general_flow import GeneralFlow

logger = logging.getLogger(__name__)


class ConversationManager:
    """Manages conversation flow and state"""
    
    def __init__(self):
        self.llm_manager = LLMManager()
        self.redis_client = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password,
            decode_responses=True
        )
        
        # Initialize flows
        self.flows = {
            Intent.BOOKING: BookingFlow(self.llm_manager),
            Intent.QUALIFICATION: QualificationFlow(self.llm_manager),
            Intent.STATUS_UPDATE: GeneralFlow(self.llm_manager),
            Intent.COMPLAINT: GeneralFlow(self.llm_manager),
            Intent.TRANSFER_REQUEST: GeneralFlow(self.llm_manager),
            Intent.UNKNOWN: GeneralFlow(self.llm_manager)
        }
    
    async def process_user_input(
        self,
        call_id: str,
        user_input: str
    ) -> Dict[str, Any]:
        """
        Process user input and generate response
        
        Args:
            call_id: Call identifier
            user_input: User's spoken/text input
        
        Returns:
            Response data including agent response and actions
        """
        # Load or create conversation state
        state = await self._get_or_create_state(call_id)
        
        # Classify intent
        intent = await self.llm_manager.classify_intent(user_input, state)
        
        if state.current_intent is None:
            state.current_intent = intent
        
        # Get appropriate flow
        flow = self.flows.get(intent, self.flows[Intent.UNKNOWN])
        
        # Process through flow
        response_data = await flow.process(state, user_input)
        
        # Update state
        state.add_turn(user_input, response_data["response"], intent)
        await self._save_state(call_id, state)
        
        return response_data
    
    async def _get_or_create_state(self, call_id: str) -> ConversationState:
        """Get conversation state from Redis or create new"""
        state_data = self.redis_client.get(f"conversation:{call_id}")
        
        if state_data:
            state_dict = json.loads(state_data)
            return ConversationState(**state_dict)
        else:
            return ConversationState(call_id=call_id)
    
    async def _save_state(self, call_id: str, state: ConversationState):
        """Save conversation state to Redis"""
        state_dict = state.model_dump()
        self.redis_client.setex(
            f"conversation:{call_id}",
            3600,  # 1 hour TTL
            json.dumps(state_dict, default=str)
        )
    
    async def get_state(self, call_id: str) -> Optional[ConversationState]:
        """Get conversation state"""
        return await self._get_or_create_state(call_id)
    
    async def end_conversation(self, call_id: str) -> Dict[str, Any]:
        """End conversation and return summary"""
        state = await self._get_or_create_state(call_id)
        
        # Mark as completed
        state.flow_position = "completed"
        
        # Generate summary
        summary = {
            "call_id": call_id,
            "duration": (state.last_activity - state.start_time).total_seconds(),
            "turn_count": state.turn_count,
            "intent": state.current_intent.value if state.current_intent else None,
            "slots": state.slots,
            "outcome": "completed"
        }
        
        # Save final state
        await self._save_state(call_id, state)
        
        return summary
