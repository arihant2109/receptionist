"""
CRM Manager - Handles CRM integrations
"""
import logging
from typing import Dict, Any, Optional
import httpx

from src.config import settings
from src.layer4_integrations.providers.hubspot_crm import HubSpotCRM
from src.layer4_integrations.providers.salesforce_crm import SalesforceCRM

logger = logging.getLogger(__name__)


class CRMManager:
    """Manages CRM operations"""
    
    def __init__(self):
        self.provider_name = settings.crm_provider.lower()
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize CRM provider"""
        if self.provider_name == "hubspot":
            return HubSpotCRM()
        elif self.provider_name == "salesforce":
            return SalesforceCRM()
        else:
            raise ValueError(f"Unsupported CRM provider: {self.provider_name}")
    
    async def lookup_contact(self, phone: str, email: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Lookup contact in CRM"""
        try:
            return await self.provider.lookup_contact(phone, email)
        except Exception as e:
            logger.error(f"CRM lookup failed: {e}")
            return None
    
    async def create_contact(self, contact_data: Dict[str, Any]) -> Optional[str]:
        """Create new contact in CRM"""
        try:
            return await self.provider.create_contact(contact_data)
        except Exception as e:
            logger.error(f"CRM contact creation failed: {e}")
            return None
    
    async def update_contact(self, contact_id: str, updates: Dict[str, Any]) -> bool:
        """Update existing contact"""
        try:
            return await self.provider.update_contact(contact_id, updates)
        except Exception as e:
            logger.error(f"CRM contact update failed: {e}")
            return False
    
    async def log_call_activity(
        self,
        contact_id: str,
        call_data: Dict[str, Any]
    ) -> bool:
        """Log call activity to CRM"""
        try:
            return await self.provider.log_call_activity(contact_id, call_data)
        except Exception as e:
            logger.error(f"CRM activity logging failed: {e}")
            return False
