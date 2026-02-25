"""
Google Calendar provider
"""
import logging
from typing import List, Dict, Any
from datetime import datetime
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from src.config import settings

logger = logging.getLogger(__name__)


class GoogleCalendar:
    """Google Calendar integration"""
    
    def __init__(self):
        self.credentials_path = (
            settings.google_credentials_path or
            settings.google_calendar_credentials_path
        )
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Calendar service"""
        creds_path = (
            settings.google_credentials_path or
            settings.google_calendar_credentials_path or
            self.credentials_path
        )
        if creds_path:
            creds = Credentials.from_authorized_user_file(creds_path)
            self.service = build('calendar', 'v3', credentials=creds)
    
    async def check_availability(self, start_time: datetime, end_time: datetime) -> bool:
        """Check if time slot is available"""
        try:
            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=start_time.isoformat() + 'Z',
                timeMax=end_time.isoformat() + 'Z',
                maxResults=1
            ).execute()
            
            events = events_result.get('items', [])
            return len(events) == 0
        except Exception as e:
            logger.error(f"Google Calendar availability check error: {e}")
            return False
    
    async def create_appointment(self, appointment_data: Dict[str, Any]) -> str:
        """Create appointment"""
        try:
            event = {
                'summary': appointment_data.get('title', 'Appointment'),
                'start': {
                    'dateTime': appointment_data['start_time'].isoformat(),
                    'timeZone': 'UTC',
                },
                'end': {
                    'dateTime': appointment_data['end_time'].isoformat(),
                    'timeZone': 'UTC',
                },
                'attendees': [
                    {'email': email} for email in appointment_data.get('attendees', [])
                ]
            }
            
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event
            ).execute()
            
            return created_event['id']
        except Exception as e:
            logger.error(f"Google Calendar appointment creation error: {e}")
            raise
    
    async def get_available_slots(self, date: datetime, duration_minutes: int = 30) -> List[Dict[str, Any]]:
        """Get available slots"""
        # Implementation to find available time slots
        return []
