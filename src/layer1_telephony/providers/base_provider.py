"""
Base class for telephony providers
"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseTelephonyProvider(ABC):
    """Abstract base class for telephony providers"""
    
    @abstractmethod
    async def create_call_response(self, call_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create response for incoming call"""
        pass
    
    @abstractmethod
    async def transfer_call(self, call_id: str, target_number: str) -> bool:
        """Transfer call to another number"""
        pass
    
    @abstractmethod
    async def handle_dtmf(self, call_id: str, digits: str) -> Dict[str, Any]:
        """Handle DTMF input"""
        pass
    
    @abstractmethod
    async def start_recording(self, call_id: str) -> bool:
        """Start call recording"""
        pass
    
    @abstractmethod
    async def stop_recording(self, call_id: str) -> bool:
        """Stop call recording"""
        pass
