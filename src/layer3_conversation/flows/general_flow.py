"""
General conversation flow for non-specific intents
"""
from typing import Dict, Any

from src.layer3_conversation.flows.base_flow import BaseFlow
from src.layer3_conversation.conversation_state import ConversationState
from src.layer3_conversation.llm_manager import LLMManager


class GeneralFlow(BaseFlow):
    """Handles general conversations"""
    
    def __init__(self, llm_manager: LLMManager):
        super().__init__(llm_manager)
    
    async def process(self, state: ConversationState, user_input: str) -> Dict[str, Any]:
        """Process general flow"""
        system_prompt = self.get_system_prompt() + """
Respond helpfully to the user's request. If you cannot help, offer to transfer them to a human agent."""
        
        response = await self.llm_manager.generate_response(user_input, state, system_prompt)
        
        return {
            "response": response,
            "action": "general_response"
        }
