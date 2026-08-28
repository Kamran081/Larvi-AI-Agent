import base64
from email.mime.text import MIMEText
from email.utils import parsedate_to_datetime
from typing import List, Dict, Any, Optional
from app.services.google_auth import google_auth_service
from app.services.sandbox_store import sandbox_store
from app.config import settings

class GmailService:
    """
    Adapter for Google Gmail API.
    Interacts with the official Gmail API when live Google credentials are authenticated,
    or falls back cleanly to SandboxStore strictly when in Sandbox/Mock mode.
    """

    def __init__(self):
        self.auth = google_auth_service

    def _get_api_client(self):
        """Builds and returns Google Gmail API v1 client from authenticated credentials."""
        creds = self.auth.get_credentials()
        if creds and creds.valid:
            try:
                from googleapiclient.discovery import build
                return build("gmail", "v1", credentials=creds, cache_discovery=False)
            except Exception as e:
                print(f"[GmailService] Failed to build Gmail API client: {e}")
        return None

    def get_mailbox_emails(self, max_results: int = 20, unread_only: bool = False) -> Dict[str, Any]:
        """
        Retrieves recent emails for the Mailbox dashboard.
        - If Live Google account is connected: Calls Gmail API for real emails.
        - If Sandbox mode: Returns mock demo emails.
        - If Live account fails: Returns explicit error, never silent fallback to demo data.
        """
        if self.auth.is_live_authenticated():
            service = self._get_api_client()
            if not service:
                return {
                    "success": False,
                    "mode": "live",
                    "error": "Unable to access your Gmail account. Please reconnect your Google account.",
                    "emails": []
                }

            try:
                q = "is:unread" if unread_only else ""
                results = service.users().messages().list(userId="me", q=q, maxResults=max_results).execute()
                messages = results.get("messages", [])
                email_list = []

                for msg_meta in messages:
                    try:
                        msg = service.users().messages().get(userId="me", id=msg_meta["id"], format="full").execute()
                        parsed = self._parse_gmail_message(msg)
                        if parsed:
                            email_list.append(parsed)
                    except Exception as e:
                        print(f"[GmailService] Error fetching message {msg_meta.get('id')}: {e}")

                auth_status = self.auth.get_auth_status()
                return {
                    "success": True,
                    "mode": "live",
                    "emails": email_list,
                    "count": len(email_list),
                    "user_email": auth_status.get("user_email")
                }
            except Exception as e:
                print(f"[GmailService] Gmail API list error: {e}")
                return {
                    "success": False,
                    "mode": "live",
                    "error": f"Unable to access your Gmail account ({str(e)}). Please reconnect your Google account.",
                    "emails": []
                }
        elif self.auth.is_authenticated():
            # User provided a custom email address, but live Google OAuth tokens are not yet authorized
            auth_status = self.auth.get_auth_status()
            user_email = auth_status.get("user_email")
            return {
                "success": True,
                "mode": "needs_oauth",
                "emails": [],
                "count": 0,
                "user_email": user_email,
                "error": f"To display live inbox messages for {user_email}, please complete Google OAuth authorization."
            }
        else:
            # Sandbox Mode (Mock Data)
            emails = sandbox_store.emails
            if unread_only:
                emails = [e for e in emails if e.get("is_unread")]
            return {
                "success": True,
                "mode": "sandbox",
                "emails": emails[:max_results],
                "count": len(emails[:max_results]),
                "user_email": "Sandbox Mode (Mock Data)"
            }

    def search_emails(self, query: str = "", sender: str = "", subject: str = "", unread_only: bool = False, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Searches emails using query string, sender, subject, or unread flag.
        """
        if self.auth.is_live_authenticated():
            service = self._get_api_client()
            if not service:
                return []

            try:
                q_parts = []
                if query:
                    q_parts.append(query)
                if sender:
                    q_parts.append(f"from:{sender}")
                if subject:
                    q_parts.append(f"subject:{subject}")
                if unread_only:
                    q_parts.append("is:unread")

                full_query = " ".join(q_parts)
                results = service.users().messages().list(userId="me", q=full_query, maxResults=max_results).execute()
                messages = results.get("messages", [])
                email_list = []

                for msg_meta in messages:
                    msg = service.users().messages().get(userId="me", id=msg_meta["id"], format="full").execute()
                    email_list.append(self._parse_gmail_message(msg))
                return email_list
            except Exception as e:
                print(f"[GmailService] Live API search failed: {e}")
                return []
        else:
            return sandbox_store.search_emails(query=query, sender=sender, subject=subject, unread_only=unread_only)[:max_results]

    def get_email_by_id(self, email_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieves full email details for a given message ID.
        """
        if self.auth.is_live_authenticated():
            service = self._get_api_client()
            if not service:
                return None

            try:
                msg = service.users().messages().get(userId="me", id=email_id, format="full").execute()
                return self._parse_gmail_message(msg)
            except Exception as e:
                print(f"[GmailService] Error fetching email {email_id}: {e}")
                return None
        else:
            return sandbox_store.get_email_by_id(email_id)

    def create_draft(self, to: str, subject: str, body: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Creates an email draft using Gmail API or Sandbox.
        """
        if self.auth.is_live_authenticated():
            service = self._get_api_client()
            if not service:
                return {"success": False, "error": "Gmail API client unavailable"}

            try:
                message = MIMEText(body)
                message["to"] = to
                message["subject"] = subject
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
                body_dict = {"message": {"raw": raw}}
                if thread_id:
                    body_dict["message"]["threadId"] = thread_id

                draft = service.users().drafts().create(userId="me", body=body_dict).execute()
                return {
                    "id": draft["id"],
                    "to": to,
                    "subject": subject,
                    "body": body,
                    "thread_id": draft.get("message", {}).get("threadId"),
                    "status": "draft_created"
                }
            except Exception as e:
                print(f"[GmailService] Live API draft creation failed: {e}")
                return {"success": False, "error": str(e)}
        else:
            return sandbox_store.create_draft(to=to, subject=subject, body=body, thread_id=thread_id)

    def send_email(self, to: str, subject: str, body: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Sends an email using Gmail API or Sandbox.
        """
        if self.auth.is_live_authenticated():
            service = self._get_api_client()
            if not service:
                return {"success": False, "error": "Gmail API client unavailable"}

            try:
                message = MIMEText(body)
                message["to"] = to
                message["subject"] = subject
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
                body_dict = {"raw": raw}
                if thread_id:
                    body_dict["threadId"] = thread_id

                sent = service.users().messages().send(userId="me", body=body_dict).execute()
                return {
                    "id": sent["id"],
                    "thread_id": sent.get("threadId"),
                    "to": to,
                    "subject": subject,
                    "body": body,
                    "status": "sent"
                }
            except Exception as e:
                print(f"[GmailService] Live API send failed: {e}")
                return {"success": False, "error": str(e)}
        else:
            return sandbox_store.send_email(to=to, subject=subject, body=body, thread_id=thread_id)

    def _extract_body_text(self, payload: Dict[str, Any]) -> str:
        """Recursively extracts plain text or HTML body from email payload."""
        if not payload:
            return ""

        body_data = payload.get("body", {}).get("data")
        if body_data:
            try:
                return base64.urlsafe_b64decode(body_data).decode("utf-8", errors="ignore")
            except Exception:
                pass

        parts = payload.get("parts", [])
        # First check for text/plain
        for part in parts:
            if part.get("mimeType") == "text/plain":
                data = part.get("body", {}).get("data")
                if data:
                    try:
                        return base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                    except Exception:
                        pass

        # If no plain text, check for nested parts or text/html
        for part in parts:
            if "parts" in part:
                nested = self._extract_body_text(part)
                if nested:
                    return nested
            elif part.get("mimeType") == "text/html":
                data = part.get("body", {}).get("data")
                if data:
                    try:
                        raw_html = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
                        # Basic html-to-text strip for display
                        import re
                        clean = re.sub(r'<style.*?</style>', '', raw_html, flags=re.DOTALL)
                        clean = re.sub(r'<script.*?</script>', '', clean, flags=re.DOTALL)
                        clean = re.sub(r'<[^>]+>', ' ', clean)
                        clean = re.sub(r'\s+', ' ', clean).strip()
                        return clean
                    except Exception:
                        pass

        return ""

    def _parse_gmail_message(self, msg: Dict[str, Any]) -> Dict[str, Any]:
        """Parses raw Gmail API message dictionary into clean application format."""
        headers = msg.get("payload", {}).get("headers", [])
        header_map = {h["name"].lower(): h["value"] for h in headers}

        body = self._extract_body_text(msg.get("payload", {}))
        snippet = msg.get("snippet", "")
        raw_date = header_map.get("date", "")

        # Format date cleanly
        formatted_date = raw_date
        try:
            if raw_date:
                dt = parsedate_to_datetime(raw_date)
                formatted_date = dt.strftime("%b %d, %Y %I:%M %p")
        except Exception:
            formatted_date = raw_date

        from_header = header_map.get("from", "Unknown")
        from_name = from_header.split("<")[0].replace('"', '').strip() if "<" in from_header else from_header

        labels = msg.get("labelIds", [])
        is_unread = "UNREAD" in labels

        return {
            "id": msg.get("id"),
            "thread_id": msg.get("threadId"),
            "from": from_header,
            "from_name": from_name or from_header,
            "to": header_map.get("to", ""),
            "subject": header_map.get("subject", "(No Subject)"),
            "date": formatted_date,
            "raw_date": raw_date,
            "body": body or snippet or "(No content)",
            "snippet": snippet or (body[:120] if body else "(No preview)"),
            "is_unread": is_unread,
            "labels": labels
        }

# Global singleton
gmail_service = GmailService()
