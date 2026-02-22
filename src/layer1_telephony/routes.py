"""
API routes for telephony layer
"""
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

from src.layer1_telephony.telephony_manager import TelephonyManager

router = APIRouter()
telephony_manager = TelephonyManager()


class CallEvent(BaseModel):
    """Call event data model"""
    event_type: str
    call_id: str
    data: Dict[str, Any]


class DTMFInput(BaseModel):
    """DTMF input model"""
    call_id: str
    digits: str


@router.post("/webhook/incoming")
async def handle_incoming_call(request: Request):
    """Webhook endpoint for incoming calls"""
    try:
        call_data = await request.json()
        response = await telephony_manager.handle_incoming_call(call_data)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/webhook/events")
async def handle_call_events(event: CallEvent):
    """Webhook endpoint for call events"""
    try:
        await telephony_manager.handle_call_event(
            event.event_type,
            {"call_id": event.call_id, **event.data}
        )
        return {"status": "processed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/handle-input")
async def handle_user_input(request: Request):
    """Handle user speech or DTMF input"""
    try:
        form_data = await request.form()
        call_id = form_data.get("CallSid")
        speech_result = form_data.get("SpeechResult")
        digits = form_data.get("Digits")
        
        if digits:
            response = await telephony_manager.handle_dtmf(call_id, digits)
        else:
            # Process speech input through conversation engine
            response = {"status": "processing_speech", "text": speech_result}
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/transfer")
async def transfer_call(call_id: str, target_number: str):
    """Transfer call to human agent"""
    try:
        success = await telephony_manager.transfer_call(call_id, target_number)
        if success:
            return {"status": "transferred", "call_id": call_id}
        else:
            raise HTTPException(status_code=500, detail="Transfer failed")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
