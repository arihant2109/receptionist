"""
Conversation State Management
Tracks dialogue state, slots, and context
"""
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field


class Intent(str, Enum):
    """Supported conversation intents"""
    BOOKING = "booking"
    QUALIFICATION = "qualification"
    STATUS_UPDATE = "status_update"
    COMPLAINT = "complaint"
    TRANSFER_REQUEST = "transfer_request"
    UNKNOWN = "unknown"


class ConversationState(BaseModel):
    """Represents the state of a conversation"""
    
    call_id: str
    caller_phone: Optional[str] = None
    caller_name: Optional[str] = None
    caller_email: Optional[str] = None
    
    # Intent and flow tracking
    current_intent: Optional[Intent] = None
    flow_position: str = "greeting"  # greeting, collecting_info, confirming, completed
    turn_count: int = 0
    
    # Slot filling
    slots: Dict[str, Any] = Field(default_factory=dict)
    # Common slots: name, phone, email, appointment_type, preferred_time, urgency, service_needed
    
    # Context management
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
    context_summary: str = ""  # Rolling summary for token management
    
    # Fallback tracking
    fallback_count: int = 0
    last_fallback_reason: Optional[str] = None
    
    # Metadata
    start_time: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    language: str = "en-US"
    
    # Integration flags
    crm_updated: bool = False
    calendar_checked: bool = False
    ticket_created: bool = False
    
    def add_turn(self, user_input: str, agent_response: str, intent: Optional[Intent] = None):
        """Add a conversation turn to history"""
        self.turn_count += 1
        self.last_activity = datetime.now()
        
        turn = {
            "turn": self.turn_count,
            "user_input": user_input,
            "agent_response": agent_response,
            "timestamp": datetime.now().isoformat(),
            "intent": intent.value if intent else None
        }
        
        self.conversation_history.append(turn)
        
        # Update context summary (keep last 5 turns + summary)
        if len(self.conversation_history) > 5:
            # Summarize older turns
            self._update_summary()
    
    def update_slot(self, slot_name: str, value: Any):
        """Update a slot value"""
        self.slots[slot_name] = value
    
    def get_slot(self, slot_name: str, default: Any = None) -> Any:
        """Get a slot value"""
        return self.slots.get(slot_name, default)
    
    def all_slots_filled(self, required_slots: List[str]) -> bool:
        """Check if all required slots are filled"""
        return all(slot in self.slots and self.slots[slot] for slot in required_slots)
    
    def increment_fallback(self, reason: str):
        """Increment fallback counter"""
        self.fallback_count += 1
        self.last_fallback_reason = reason
    
    def _update_summary(self):
        """Update context summary for token management"""
        # Simple summarization - in production, use LLM for better summarization
        recent_turns = self.conversation_history[-5:]
        summary_parts = []
        
        for turn in recent_turns:
            summary_parts.append(
                f"User: {turn['user_input'][:50]}... "
                f"Agent: {turn['agent_response'][:50]}..."
            )
        
        self.context_summary = " | ".join(summary_parts)
    
    def to_llm_context(self) -> str:
        """Convert state to LLM context string"""
        context_parts = []
        
        if self.context_summary:
            context_parts.append(f"Previous conversation summary: {self.context_summary}")
        
        if self.slots:
            context_parts.append(f"Collected information: {self.slots}")
        
        if self.current_intent:
            context_parts.append(f"Current intent: {self.current_intent.value}")
        
        context_parts.append(f"Flow position: {self.flow_position}")
        context_parts.append(f"Turn count: {self.turn_count}")
        
        return "\n".join(context_parts)
