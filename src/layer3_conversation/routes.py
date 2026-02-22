"""
API routes for conversation layer
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

from src.layer3_conversation.conversation_manager import ConversationManager

router = APIRouter()
conversation_manager = ConversationManager()


class UserInput(BaseModel):
    """User input model"""
    call_id: str
    user_input: str


class ConversationResponse(BaseModel):
    """Conversation response model"""
    response: str
    action: str
    slots: Optional[dict] = None


@router.post("/process", response_model=ConversationResponse)
async def process_user_input(input_data: UserInput):
    """Process user input and generate response"""
    try:
        result = await conversation_manager.process_user_input(
            input_data.call_id,
            input_data.user_input
        )
        return ConversationResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/state/{call_id}")
async def get_conversation_state(call_id: str):
    """Get current conversation state"""
    try:
        state = await conversation_manager.get_state(call_id)
        if state:
            return state.model_dump()
        else:
            raise HTTPException(status_code=404, detail="Conversation not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/end/{call_id}")
async def end_conversation(call_id: str):
    """End conversation and get summary"""
    try:
        summary = await conversation_manager.end_conversation(call_id)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
