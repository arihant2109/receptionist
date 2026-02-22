"""
Zendesk Ticketing provider
"""
import logging
from typing import Dict, Any, Optional
import httpx
from base64 import b64encode

from src.config import settings

logger = logging.getLogger(__name__)


class ZendeskTicketing:
    """Zendesk ticketing integration"""
    
    def __init__(self):
        self.subdomain = settings.zendesk_subdomain
        self.email = settings.zendesk_email
        self.api_token = settings.zendesk_api_token
        self.base_url = f"https://{self.subdomain}.zendesk.com/api/v2"
        
        if not all([self.subdomain, self.email, self.api_token]):
            raise ValueError("Zendesk credentials not configured")
    
    def _get_auth_header(self) -> str:
        """Get authentication header"""
        credentials = f"{self.email}/token:{self.api_token}"
        encoded = b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    async def create_ticket(self, ticket_data: Dict[str, Any]) -> Optional[str]:
        """Create support ticket"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.base_url}/tickets.json",
                    json={
                        "ticket": {
                            "subject": ticket_data.get("subject", "Support Request"),
                            "comment": {
                                "body": ticket_data.get("description", "")
                            },
                            "requester": {
                                "email": ticket_data.get("email"),
                                "name": ticket_data.get("name", "Customer")
                            },
                            "priority": ticket_data.get("priority", "normal")
                        }
                    },
                    headers={"Authorization": self._get_auth_header()}
                )
                
                if response.status_code == 201:
                    ticket = response.json()["ticket"]
                    return str(ticket["id"])
                else:
                    logger.error(f"Zendesk ticket creation failed: {response.text}")
                    return None
        except Exception as e:
            logger.error(f"Zendesk ticket creation error: {e}")
            return None
    
    async def update_ticket(self, ticket_id: str, updates: Dict[str, Any]) -> bool:
        """Update ticket"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"{self.base_url}/tickets/{ticket_id}.json",
                    json={"ticket": updates},
                    headers={"Authorization": self._get_auth_header()}
                )
                return response.status_code == 200
        except Exception as e:
            logger.error(f"Zendesk ticket update error: {e}")
            return False
