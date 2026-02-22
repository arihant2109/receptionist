"""
Booking conversation flow
"""
from typing import Dict, Any

from src.layer3_conversation.flows.base_flow import BaseFlow
from src.layer3_conversation.conversation_state import ConversationState
from src.layer3_conversation.llm_manager import LLMManager


class BookingFlow(BaseFlow):
    """Handles appointment booking conversations"""
    
    REQUIRED_SLOTS = ["name", "phone", "email", "appointment_type", "preferred_time"]
    
    def __init__(self, llm_manager: LLMManager):
        super().__init__(llm_manager)
    
    async def process(self, state: ConversationState, user_input: str) -> Dict[str, Any]:
        """Process booking flow"""
        # Extract slots
        extracted_slots = await self.llm_manager.extract_slots(
            user_input,
            state,
            self.REQUIRED_SLOTS
        )
        
        # Update state slots
        for slot_name, value in extracted_slots.items():
            if value:
                state.update_slot(slot_name, value)
        
        # Check if all slots filled
        if state.all_slots_filled(self.REQUIRED_SLOTS):
            state.flow_position = "confirming"
            response = await self._generate_confirmation(state)
            return {
                "response": response,
                "action": "confirm_booking",
                "slots": state.slots
            }
        else:
            # Generate response asking for missing information
            missing_slots = [s for s in self.REQUIRED_SLOTS if not state.get_slot(s)]
            response = await self._generate_collection_prompt(state, missing_slots)
            return {
                "response": response,
                "action": "collect_info",
                "missing_slots": missing_slots
            }
    
    async def _generate_collection_prompt(self, state: ConversationState, missing_slots: list) -> str:
        """Generate prompt to collect missing information"""
        system_prompt = self.get_system_prompt() + """
You are helping a customer book an appointment. Collect the following information naturally:
- Name
- Phone number
- Email address
- Type of appointment
- Preferred date and time

Ask for one piece of information at a time in a conversational way."""
        
        prompt = f"Ask the user for their {missing_slots[0]}. Be friendly and conversational."
        return await self.llm_manager.generate_response(prompt, state, system_prompt)
    
    async def _generate_confirmation(self, state: ConversationState) -> str:
        """Generate booking confirmation"""
        system_prompt = self.get_system_prompt() + """
Confirm the appointment details with the customer in a friendly, professional manner.
Include: name, appointment type, and preferred time."""
        
        prompt = f"Confirm the booking with these details: {state.slots}"
        return await self.llm_manager.generate_response(prompt, state, system_prompt)
