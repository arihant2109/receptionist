"""
LLM Manager - Handles LLM interactions for conversation
"""
import logging
from typing import List, Dict, Any, Optional
from anthropic import Anthropic
from groq import Groq

from src.config import settings
from src.layer3_conversation.conversation_state import ConversationState, Intent

logger = logging.getLogger(__name__)


class LLMManager:
    """Manages LLM interactions for conversation engine"""
    
    def __init__(self):
        self.provider = settings.llm_provider.lower()
        self.model = settings.llm_model
        
        if self.provider == "groq":
            self.client = Groq(api_key=settings.groq_api_key)
        elif self.provider == "anthropic":
            self.client = Anthropic(api_key=settings.anthropic_api_key)
        elif self.provider == "openai":
            from openai import OpenAI
            self.client = OpenAI(api_key=settings.openai_api_key)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}. Use: groq, anthropic, openai")
    
    async def classify_intent(self, user_input: str, context: ConversationState) -> Intent:
        """
        Classify user intent from input
        
        Args:
            user_input: User's spoken/text input
            context: Current conversation state
        
        Returns:
            Classified intent
        """
        prompt = f"""Analyze the following user input and classify the intent.

User input: "{user_input}"
Context: {context.to_llm_context()}

Intent categories:
- booking: User wants to schedule an appointment
- qualification: User needs to be qualified for a service
- status_update: User wants to check or update status
- complaint: User has a complaint or issue
- transfer_request: User wants to speak to a human
- unknown: Cannot determine intent

Respond with ONLY the intent name (e.g., "booking")."""
        
        response = self._call_llm(prompt)
        
        # Parse response
        intent_str = response.strip().lower()
        try:
            return Intent(intent_str)
        except ValueError:
            return Intent.UNKNOWN
    
    async def extract_slots(
        self,
        user_input: str,
        context: ConversationState,
        required_slots: List[str]
    ) -> Dict[str, Any]:
        """
        Extract slot values from user input
        
        Args:
            user_input: User's input
            context: Current conversation state
            required_slots: List of slots to extract
        
        Returns:
            Dictionary of extracted slots
        """
        prompt = f"""Extract the following information from the user's input.

User input: "{user_input}"
Context: {context.to_llm_context()}
Required slots: {', '.join(required_slots)}

Extract values for: {', '.join(required_slots)}
Return as JSON format: {{"slot_name": "value" or null}}

If a value is not mentioned, use null."""
        
        response = self._call_llm(prompt)
        
        # Parse JSON response
        import json
        try:
            slots = json.loads(response)
            return {k: v for k, v in slots.items() if k in required_slots}
        except json.JSONDecodeError:
            logger.warning(f"Failed to parse slot extraction: {response}")
            return {}
    
    async def generate_response(
        self,
        user_input: str,
        context: ConversationState,
        system_prompt: str
    ) -> str:
        """
        Generate agent response
        
        Args:
            user_input: User's input
            context: Current conversation state
            system_prompt: System prompt for the conversation
        
        Returns:
            Agent response text
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Context: {context.to_llm_context()}\n\nUser: {user_input}\n\nAgent:"}
        ]
        
        # Add recent conversation history
        for turn in context.conversation_history[-3:]:
            messages.append({"role": "user", "content": turn["user_input"]})
            messages.append({"role": "assistant", "content": turn["agent_response"]})
        
        response = self._call_llm_chat(messages)
        return response
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM with a simple prompt"""
        if self.provider == "anthropic":
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            return message.content[0].text
        else:  # Groq or OpenAI (same chat completions API)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1024
            )
            return response.choices[0].message.content
    
    def _call_llm_chat(self, messages: List[Dict[str, str]]) -> str:
        """Call LLM with chat messages"""
        if self.provider == "anthropic":
            # Convert messages format
            anthropic_messages = []
            for msg in messages:
                if msg["role"] == "system":
                    continue  # Anthropic uses system parameter
                anthropic_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system_msg,
                messages=anthropic_messages
            )
            return message.content[0].text
        else:  # Groq or OpenAI (same chat completions API)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=1024
            )
            return response.choices[0].message.content
