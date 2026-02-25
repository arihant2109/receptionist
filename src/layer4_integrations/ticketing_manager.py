"""
Ticketing Manager - Handles ticketing (Gmail for local use)
"""
import logging
from typing import Dict, Any, Optional

from src.config import settings
from src.layer4_integrations.providers.gmail_ticketing import GmailTicketing

logger = logging.getLogger(__name__)


class TicketingManager:
    """Manages ticketing - uses Gmail (tickets as emails) for local deployment"""
    
    def __init__(self):
        self.provider_name = settings.ticketing_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize ticketing provider - Gmail only for local use"""
        if self.provider_name == "gmail":
            return GmailTicketing()
        else:
            raise ValueError(
                f"Unsupported ticketing provider: {self.provider_name}. "
                "Use gmail for local deployment (Zendesk/Freshdesk disabled)."
            )
    
    async def create_ticket(
        self,
        ticket_data: Dict[str, Any]
    ) -> Optional[str]:
        """Create support ticket"""
        try:
            return await self.provider.create_ticket(ticket_data)
        except Exception as e:
            logger.error(f"Ticket creation failed: {e}")
            return None
    
    async def update_ticket(
        self,
        ticket_id: str,
        updates: Dict[str, Any]
    ) -> bool:
        """Update existing ticket"""
        try:
            return await self.provider.update_ticket(ticket_id, updates)
        except Exception as e:
            logger.error(f"Ticket update failed: {e}")
            return False
