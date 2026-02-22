"""
Base conversation flow
"""
from abc import ABC, abstractmethod
from typing import Dict, Any

from src.layer3_conversation.conversation_state import ConversationState


class BaseFlow(ABC):
    """Base class for conversation flows"""
    
    def __init__(self, llm_manager):
        self.llm_manager = llm_manager
    
    @abstractmethod
    async def process(self, state: ConversationState, user_input: str) -> Dict[str, Any]:
        """
        Process user input through flow
        
        Args:
            state: Current conversation state
            user_input: User's input
        
        Returns:
            Response data with agent response and actions
        """
        pass
    
    def get_system_prompt(self) -> str:
        """Get system prompt for this flow"""
        return "You are a helpful AI receptionist. Be friendly, professional, and concise."
