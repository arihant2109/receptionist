"""
Gmail Ticketing provider - Uses Gmail for support tickets (runs locally)
Creates tickets as emails; updates as replies to the thread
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


class GmailTicketing:
    """Gmail-based ticketing - tickets are emails; updates are replies"""

    def __init__(self):
        self.service = None
        self.support_email = settings.gmail_support_email  # Where to send ticket emails

    def _ensure_service(self):
        """Lazily initialize Gmail service"""
        if self.service is None:
            self.service = _get_gmail_service()

    def _get_self_email(self) -> str:
        """Get authenticated user's email address"""
        profile = self.service.users().getProfile(userId="me").execute()
        return profile.get("emailAddress", "me")

    async def create_ticket(self, ticket_data: Dict[str, Any]) -> Optional[str]:
        """Create support ticket - send email (to self or support inbox)"""
        try:
            self._ensure_service()
            subject = ticket_data.get("subject", "Support Request")
            body = ticket_data.get("description", "")
            requester_email = ticket_data.get("email", "")
            requester_name = ticket_data.get("name", "Customer")
            priority = ticket_data.get("priority", "normal")

            full_body = (
                f"Support ticket from {requester_name} ({requester_email})\n"
                f"Priority: {priority}\n\n"
                f"---\n{body}"
            )
            msg = MIMEText(full_body)
            to_addr = self.support_email or self._get_self_email()
            msg["to"] = to_addr
            msg["from"] = self._get_self_email()
            msg["reply-to"] = requester_email if requester_email else to_addr
            msg["subject"] = f"[Ticket] {subject}"

            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            sent = self.service.users().messages().send(userId="me", body={"raw": raw}).execute()
            return sent.get("id")
        except Exception as e:
            logger.error(f"Gmail ticketing create error: {e}")
            return None

    async def update_ticket(self, ticket_id: str, updates: Dict[str, Any]) -> bool:
        """Update ticket - send reply in thread (ticket_id = message/thread ID)"""
        try:
            self._ensure_service()
            # Get original message for thread ID
            orig = self.service.users().messages().get(userId="me", id=ticket_id, format="metadata").execute()
            thread_id = orig.get("threadId")

            body = updates.get("comment", updates.get("body", str(updates)))
            msg = MIMEText(body)
            msg["to"] = self._get_self_email()
            msg["subject"] = f"Re: {updates.get('subject', 'Ticket Update')}"

            raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
            self.service.users().messages().send(
                userId="me", body={"raw": raw, "threadId": thread_id}
            ).execute()
            return True
        except Exception as e:
            logger.error(f"Gmail ticketing update error: {e}")
            return False
