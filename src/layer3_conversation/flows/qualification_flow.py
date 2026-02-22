"""
Qualification conversation flow
"""
from typing import Dict, Any

from src.layer3_conversation.flows.base_flow import BaseFlow
from src.layer3_conversation.conversation_state import ConversationState
from src.layer3_conversation.llm_manager import LLMManager


class QualificationFlow(BaseFlow):
    """Handles customer qualification conversations"""
    
    REQUIRED_SLOTS = ["name", "phone", "service_needed", "urgency"]
    
    def __init__(self, llm_manager: LLMManager):
        super().__init__(llm_manager)
    
    async def process(self, state: ConversationState, user_input: str) -> Dict[str, Any]:
        """Process qualification flow"""
        extracted_slots = await self.llm_manager.extract_slots(
            user_input,
            state,
            self.REQUIRED_SLOTS
        )
        
        for slot_name, value in extracted_slots.items():
            if value:
                state.update_slot(slot_name, value)
        
        if state.all_slots_filled(self.REQUIRED_SLOTS):
            state.flow_position = "completed"
            response = await self._generate_qualification_result(state)
            return {
                "response": response,
                "action": "qualification_complete",
                "slots": state.slots
            }
        else:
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
You are qualifying a customer for a service. Ask about:
- Their name and contact information
- What service they need
- How urgent their need is"""
        
        prompt = f"Ask the user about their {missing_slots[0]}."
        return await self.llm_manager.generate_response(prompt, state, system_prompt)
    
    async def _generate_qualification_result(self, state: ConversationState) -> str:
        """Generate qualification result"""
        system_prompt = self.get_system_prompt() + """
Thank the customer for providing information and let them know next steps."""
        
        prompt = "Thank the customer and explain next steps based on their qualification."
        return await self.llm_manager.generate_response(prompt, state, system_prompt)
