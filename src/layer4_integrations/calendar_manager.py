"""
Calendar Manager - Handles calendar integrations
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from src.config import settings
from src.layer4_integrations.providers.google_calendar import GoogleCalendar
from src.layer4_integrations.providers.calendly_calendar import CalendlyCalendar

logger = logging.getLogger(__name__)


class CalendarManager:
    """Manages calendar operations"""
    
    def __init__(self):
        self.provider_name = settings.calendar_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize calendar provider"""
        if self.provider_name == "google":
            return GoogleCalendar()
        elif self.provider_name == "calendly":
            return CalendlyCalendar()
        else:
            raise ValueError(f"Unsupported calendar provider: {self.provider_name}")
    
    async def check_availability(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> bool:
        """Check if time slot is available"""
        try:
            return await self.provider.check_availability(start_time, end_time)
        except Exception as e:
            logger.error(f"Calendar availability check failed: {e}")
            return False
    
    async def create_appointment(
        self,
        appointment_data: Dict[str, Any]
    ) -> Optional[str]:
        """Create appointment/event"""
        try:
            return await self.provider.create_appointment(appointment_data)
        except Exception as e:
            logger.error(f"Calendar appointment creation failed: {e}")
            return None
    
    async def get_available_slots(
        self,
        date: datetime,
        duration_minutes: int = 30
    ) -> List[Dict[str, Any]]:
        """Get available time slots for a date"""
        try:
            return await self.provider.get_available_slots(date, duration_minutes)
        except Exception as e:
            logger.error(f"Calendar slot retrieval failed: {e}")
            return []
