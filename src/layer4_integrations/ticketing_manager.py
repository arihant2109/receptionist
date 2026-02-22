"""
Ticketing Manager - Handles ticketing system integrations
"""
import logging
from typing import Dict, Any, Optional

from src.config import settings
from src.layer4_integrations.providers.zendesk_ticketing import ZendeskTicketing
from src.layer4_integrations.providers.freshdesk_ticketing import FreshdeskTicketing

logger = logging.getLogger(__name__)


class TicketingManager:
    """Manages ticketing operations"""
    
    def __init__(self):
        self.provider_name = settings.ticketing_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize ticketing provider"""
        if self.provider_name == "zendesk":
            return ZendeskTicketing()
        elif self.provider_name == "freshdesk":
            return FreshdeskTicketing()
        else:
            raise ValueError(f"Unsupported ticketing provider: {self.provider_name}")
    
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
