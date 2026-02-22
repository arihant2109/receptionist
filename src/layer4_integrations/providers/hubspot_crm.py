"""
HubSpot CRM provider
"""
import logging
from typing import Dict, Any, Optional
from hubspot import HubSpot

from src.config import settings

logger = logging.getLogger(__name__)


class HubSpotCRM:
    """HubSpot CRM integration"""
    
    def __init__(self):
        self.api_key = settings.hubspot_api_key
        if not self.api_key:
            raise ValueError("HubSpot API key not configured")
        
        self.client = HubSpot(access_token=self.api_key)
    
    async def lookup_contact(self, phone: str, email: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Lookup contact by phone or email"""
        try:
            if email:
                contacts = self.client.crm.contacts.basic_api.get_page(
                    properties=["phone", "email", "firstname", "lastname"],
                    filter_groups=[{
                        "filters": [{
                            "propertyName": "email",
                            "operator": "EQ",
                            "value": email
                        }]
                    }]
                )
            else:
                contacts = self.client.crm.contacts.basic_api.get_page(
                    properties=["phone", "email", "firstname", "lastname"],
                    filter_groups=[{
                        "filters": [{
                            "propertyName": "phone",
                            "operator": "EQ",
                            "value": phone
                        }]
                    }]
                )
            
            if contacts.results:
                return contacts.results[0].to_dict()
            return None
        except Exception as e:
            logger.error(f"HubSpot lookup error: {e}")
            return None
    
    async def create_contact(self, contact_data: Dict[str, Any]) -> Optional[str]:
        """Create new contact"""
        try:
            properties = {
                "email": contact_data.get("email"),
                "phone": contact_data.get("phone"),
                "firstname": contact_data.get("name", "").split()[0] if contact_data.get("name") else "",
                "lastname": " ".join(contact_data.get("name", "").split()[1:]) if contact_data.get("name") else ""
            }
            
            contact = self.client.crm.contacts.basic_api.create(
                properties=properties
            )
            
            return contact.id
        except Exception as e:
            logger.error(f"HubSpot contact creation error: {e}")
            return None
    
    async def update_contact(self, contact_id: str, updates: Dict[str, Any]) -> bool:
        """Update contact"""
        try:
            self.client.crm.contacts.basic_api.update(
                contact_id=contact_id,
                properties=updates
            )
            return True
        except Exception as e:
            logger.error(f"HubSpot contact update error: {e}")
            return False
    
    async def log_call_activity(self, contact_id: str, call_data: Dict[str, Any]) -> bool:
        """Log call activity"""
        try:
            # Create call activity note
            note = self.client.crm.notes.basic_api.create(
                properties={
                    "hs_note_body": f"Call: {call_data.get('duration')}s - {call_data.get('outcome')}",
                    "hs_timestamp": call_data.get("timestamp")
                },
                associations=[{
                    "to": {"id": contact_id},
                    "type": "contact_to_note"
                }]
            )
            return True
        except Exception as e:
            logger.error(f"HubSpot activity logging error: {e}")
            return False
