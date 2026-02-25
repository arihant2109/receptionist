"""
Gmail CRM provider - Uses Gmail for contacts and activity logging (runs locally)
"""
import logging
import base64
from email.mime.text import MIMEText
from typing import Dict, Any, Optional

from src.config import settings

logger = logging.getLogger(__name__)


def _get_gmail_service():
    """Get Gmail API service using same OAuth credentials as Google Calendar"""
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds_path = settings.google_credentials_path or settings.google_calendar_credentials_path
    if not creds_path:
        raise ValueError("Google credentials not configured (set GOOGLE_CREDENTIALS_PATH or GOOGLE_CALENDAR_CREDENTIALS_PATH)")

    creds = Credentials.from_authorized_user_file(creds_path)
    return build("gmail", "v1", credentials=creds)


class GmailCRM:
    """Gmail-based CRM - uses email threads and contacts for contact management"""

    def __init__(self):
        self.service = None

    def _ensure_service(self):
        """Lazily initialize Gmail service"""
        if self.service is None:
            self.service = _get_gmail_service()

    async def lookup_contact(self, phone: str, email: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Lookup contact by searching Gmail for prior correspondence"""
        try:
            self._ensure_service()
            query_parts = []
            if email:
                query_parts.append(f"from:{email} OR to:{email}")
            if phone:
                # Search for phone in email body (e.g. in prior communications)
                query_parts.append(phone)

            query = " OR ".join(query_parts) if query_parts else None
            if not query:
                return None

            results = (
                self.service.users()
                .messages()
                .list(userId="me", q=query, maxResults=1)
                .execute()
            )
            messages = results.get("messages", [])
            if not messages:
                return None

            msg = (
                self.service.users()
                .messages()
                .get(userId="me", id=messages[0]["id"], format="metadata")
                .execute()
            )
            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
            from_addr = headers.get("from", "")
            # Parse name/email from "Name <email@domain.com>" format
            contact = {"email": email or "", "phone": phone, "name": from_addr}
            if "<" in from_addr and ">" in from_addr:
                contact["email"] = from_addr.split("<")[1].split(">")[0].strip()
                contact["name"] = from_addr.split("<")[0].strip() or "Contact"
            return contact
        except Exception as e:
            logger.error(f"Gmail CRM lookup error: {e}")
            return None

    async def create_contact(self, contact_data: Dict[str, Any]) -> Optional[str]:
        """Create contact - stores as sent email for traceability; returns email as ID"""
        try:
            email = contact_data.get("email")
            if not email:
                return None
            # Send a brief follow-up/note email to log the contact (optional, or skip for local)
            # For local-only: we return the email as the contact ID for reference
            return email
        except Exception as e:
            logger.error(f"Gmail CRM create contact error: {e}")
            return None

    async def update_contact(self, contact_id: str, updates: Dict[str, Any]) -> bool:
        """Update contact - send follow-up email with updates (optional for local)"""
        try:
            # For local: no-op or send optional update email
            logger.info(f"Gmail CRM: contact {contact_id} updated locally: {updates}")
            return True
        except Exception as e:
            logger.error(f"Gmail CRM update contact error: {e}")
            return False

    def _get_self_email(self) -> str:
        """Get authenticated user's email address"""
        profile = self.service.users().getProfile(userId="me").execute()
        return profile.get("emailAddress", "me")

    async def log_call_activity(self, contact_id: str, call_data: Dict[str, Any]) -> bool:
        """Log call activity - send email to self with call summary (stored in Gmail)"""
        try:
            self._ensure_service()
            subject = f"[Call Log] {call_data.get('outcome', 'unknown')} - {contact_id}"
            body = (
                f"Call summary\n"
                f"Contact: {contact_id}\n"
                f"Duration: {call_data.get('duration', 'N/A')}s\n"
                f"Outcome: {call_data.get('outcome', 'N/A')}\n"
                f"Timestamp: {call_data.get('timestamp', 'N/A')}\n"
            )
            msg = MIMEText(body)
            msg["to"] = self._get_self_email()
            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            self.service.users().messages().send(userId="me", body={"raw": raw}).execute()
            return True
        except Exception as e:
            logger.error(f"Gmail CRM log activity error: {e}")
            return False
