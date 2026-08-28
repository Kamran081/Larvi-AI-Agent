import json
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from app.config import settings

class SandboxStore:
    """
    In-memory and JSON-backed sandbox database for realistic Gmail and Google Calendar simulation.
    Allows instant testing of all agent operations without requiring live Google Cloud API tokens.
    """

    def __init__(self, storage_path: Optional[Path] = None):
        self.storage_path = storage_path or (settings.STORAGE_DIR / "sandbox_data.json")
        self.emails: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []
        self.drafts: List[Dict[str, Any]] = []
        self.load_or_reset()

    def reset(self):
        """Reset sandbox data to realistic default seed state."""
        now = datetime.now()
        tomorrow = now + timedelta(days=1)
        day_after = now + timedelta(days=2)

        # Seed Emails
        self.emails = [
            {
                "id": "email_msg_001",
                "thread_id": "thread_001",
                "from": "ahmed.khan@company.org",
                "from_name": "Ahmed Khan",
                "to": "user@company.org",
                "subject": "Project Sprint Planning Meeting",
                "date": (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
                "body": (
                    f"Hi,\n\nCan we have our Project Sprint Planning meeting tomorrow ({tomorrow.strftime('%Y-%m-%d')}) "
                    f"at 3:00 PM? We need to finalize the sprint goals, review backlog items, and assign tasks.\n\n"
                    f"Location: Google Meet / Conference Room B\nDuration: 1 hour.\n\nBest,\nAhmed"
                ),
                "snippet": "Can we have our Project Sprint Planning meeting tomorrow at 3:00 PM?",
                "is_unread": True,
                "labels": ["INBOX", "UNREAD", "IMPORTANT"]
            },
            {
                "id": "email_msg_002",
                "thread_id": "thread_002",
                "from": "ali.raza@partner.io",
                "from_name": "Ali Raza",
                "to": "user@company.org",
                "subject": "Project Update: Q3 Deliverables",
                "date": (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S"),
                "body": (
                    "Hello,\n\nHere is the latest progress update on the API integration modules. "
                    "All microservices are now passing integration tests. Let's sync sometime tomorrow afternoon if you are free.\n\n"
                    "Regards,\nAli"
                ),
                "snippet": "Here is the latest progress update on the API integration modules...",
                "is_unread": True,
                "labels": ["INBOX", "UNREAD"]
            },
            {
                "id": "email_msg_003",
                "thread_id": "thread_003",
                "from": "sarah.connor@agency.com",
                "from_name": "Sarah Connor",
                "to": "user@company.org",
                "subject": "Weekly Marketing & Design Review",
                "date": (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
                "body": (
                    "Hi Team,\n\nPlease review the attached slide deck for the upcoming product launch before our sync.\n\n"
                    "Thanks,\nSarah"
                ),
                "snippet": "Please review the attached slide deck for the upcoming product launch...",
                "is_unread": False,
                "labels": ["INBOX"]
            },
            {
                "id": "email_msg_004",
                "thread_id": "thread_004",
                "from": "hr@company.org",
                "from_name": "HR Department",
                "to": "user@company.org",
                "subject": "Company All-Hands Meeting Announcement",
                "date": (now - timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S"),
                "body": "Reminder: The monthly All-Hands meeting will be held on Friday at 4:00 PM.",
                "snippet": "Reminder: The monthly All-Hands meeting will be held on Friday...",
                "is_unread": False,
                "labels": ["INBOX"]
            }
        ]

        # Seed Calendar Events
        self.events = [
            {
                "id": "cal_evt_001",
                "summary": "Team Daily Standup",
                "description": "Daily sync on engineering blockers and tasks.",
                "start": f"{tomorrow.strftime('%Y-%m-%d')}T10:00:00",
                "end": f"{tomorrow.strftime('%Y-%m-%d')}T10:30:00",
                "location": "Virtual Meet",
                "attendees": ["team@company.org", "user@company.org"],
                "status": "confirmed"
            },
            {
                "id": "cal_evt_002",
                "summary": "Lunch with Design Team",
                "description": "Casual lunch sync.",
                "start": f"{tomorrow.strftime('%Y-%m-%d')}T12:30:00",
                "end": f"{tomorrow.strftime('%Y-%m-%d')}T13:30:00",
                "location": "Cafeteria",
                "attendees": ["design@company.org", "user@company.org"],
                "status": "confirmed"
            },
            {
                "id": "cal_evt_003",
                "summary": "Client Architecture Review",
                "description": "Deep dive into cloud migration with client stakeholders.",
                "start": f"{tomorrow.strftime('%Y-%m-%d')}T16:00:00",
                "end": f"{tomorrow.strftime('%Y-%m-%d')}T17:00:00",
                "location": "Boardroom A",
                "attendees": ["client@partner.com", "user@company.org"],
                "status": "confirmed"
            },
            {
                "id": "cal_evt_004",
                "summary": "Weekly 1-on-1 with Lead",
                "description": "Performance and mentorship check-in.",
                "start": f"{now.strftime('%Y-%m-%d')}T15:00:00",
                "end": f"{now.strftime('%Y-%m-%d')}T15:45:00",
                "location": "Office 402",
                "attendees": ["lead@company.org", "user@company.org"],
                "status": "confirmed"
            }
        ]

        self.drafts = []
        self.save()

    def save(self):
        """Persist current state to JSON file."""
        data = {
            "emails": self.emails,
            "events": self.events,
            "drafts": self.drafts,
            "updated_at": datetime.now().isoformat()
        }
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_or_reset(self):
        """Load state from storage path or initialize with defaults."""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.emails = data.get("emails", [])
                    self.events = data.get("events", [])
                    self.drafts = data.get("drafts", [])
                    return
            except Exception:
                pass
        self.reset()

    # --- Email Operations ---
    def search_emails(self, query: str = "", sender: str = "", subject: str = "", unread_only: bool = False) -> List[Dict[str, Any]]:
        results = []
        q_lower = query.lower() if query else ""
        s_lower = sender.lower() if sender else ""
        sub_lower = subject.lower() if subject else ""

        for email in self.emails:
            if unread_only and not email.get("is_unread", False):
                continue
            if s_lower and (s_lower not in email.get("from", "").lower() and s_lower not in email.get("from_name", "").lower()):
                continue
            if sub_lower and sub_lower not in email.get("subject", "").lower():
                continue
            if q_lower:
                in_body = q_lower in email.get("body", "").lower()
                in_sub = q_lower in email.get("subject", "").lower()
                in_from = q_lower in email.get("from", "").lower() or q_lower in email.get("from_name", "").lower()
                if not (in_body or in_sub or in_from):
                    continue
            results.append(email)
        return results

    def get_email_by_id(self, email_id: str) -> Optional[Dict[str, Any]]:
        for email in self.emails:
            if email["id"] == email_id:
                return email
        return None

    def create_draft(self, to: str, subject: str, body: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        draft = {
            "id": f"draft_{uuid.uuid4().hex[:8]}",
            "to": to,
            "subject": subject,
            "body": body,
            "thread_id": thread_id,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.drafts.append(draft)
        self.save()
        return draft

    def send_email(self, to: str, subject: str, body: str, thread_id: Optional[str] = None) -> Dict[str, Any]:
        sent_email = {
            "id": f"email_sent_{uuid.uuid4().hex[:8]}",
            "thread_id": thread_id or f"thread_{uuid.uuid4().hex[:6]}",
            "from": "user@company.org",
            "from_name": "You",
            "to": to,
            "subject": subject,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "body": body,
            "snippet": body[:80] + ("..." if len(body) > 80 else ""),
            "is_unread": False,
            "labels": ["SENT"]
        }
        self.emails.insert(0, sent_email)
        self.save()
        return sent_email

    def delete_email(self, email_id: str) -> bool:
        initial_count = len(self.emails)
        self.emails = [e for e in self.emails if e["id"] != email_id]
        if len(self.emails) < initial_count:
            self.save()
            return True
        return False

    # --- Calendar Operations ---
    def get_events(self, date_str: Optional[str] = None) -> List[Dict[str, Any]]:
        if not date_str:
            return sorted(self.events, key=lambda x: x["start"])
        # match by date prefix YYYY-MM-DD
        return sorted([e for e in self.events if e["start"].startswith(date_str)], key=lambda x: x["start"])

    def get_event_by_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        for evt in self.events:
            if evt["id"] == event_id:
                return evt
        return None

    def search_events(self, query: str) -> List[Dict[str, Any]]:
        q = query.lower()
        results = []
        for evt in self.events:
            if (q in evt.get("summary", "").lower() or 
                q in evt.get("description", "").lower() or 
                q in evt.get("location", "").lower()):
                results.append(evt)
        return results

    def check_availability(self, start_time: str, end_time: str) -> Dict[str, Any]:
        """
        start_time and end_time in ISO format: 'YYYY-MM-DDTHH:MM:SS'
        """
        try:
            req_start = datetime.fromisoformat(start_time)
            req_end = datetime.fromisoformat(end_time)
        except Exception as e:
            return {"is_free": False, "error": f"Invalid datetime format: {e}", "conflicts": []}

        conflicts = []
        for evt in self.events:
            if evt.get("status") == "cancelled":
                continue
            try:
                evt_start = datetime.fromisoformat(evt["start"])
                evt_end = datetime.fromisoformat(evt["end"])
                # Overlap check: start < evt_end and end > evt_start
                if req_start < evt_end and req_end > evt_start:
                    conflicts.append(evt)
            except Exception:
                continue

        return {
            "is_free": len(conflicts) == 0,
            "conflicts": conflicts,
            "requested_start": start_time,
            "requested_end": end_time
        }

    def create_event(self, summary: str, start_time: str, end_time: str, description: str = "", location: str = "", attendees: Optional[List[str]] = None) -> Dict[str, Any]:
        event = {
            "id": f"cal_evt_{uuid.uuid4().hex[:8]}",
            "summary": summary,
            "description": description,
            "start": start_time,
            "end": end_time,
            "location": location,
            "attendees": attendees or ["user@company.org"],
            "status": "confirmed",
            "created_at": datetime.now().isoformat()
        }
        self.events.append(event)
        self.save()
        return event

    def update_event(self, event_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for evt in self.events:
            if evt["id"] == event_id:
                if "start_time" in updates:
                    evt["start"] = updates["start_time"]
                if "end_time" in updates:
                    evt["end"] = updates["end_time"]
                if "start" in updates:
                    evt["start"] = updates["start"]
                if "end" in updates:
                    evt["end"] = updates["end"]
                if "summary" in updates and updates["summary"] is not None:
                    evt["summary"] = updates["summary"]
                if "location" in updates and updates["location"] is not None:
                    evt["location"] = updates["location"]
                if "description" in updates and updates["description"] is not None:
                    evt["description"] = updates["description"]
                evt["updated_at"] = datetime.now().isoformat()
                self.save()
                return evt
        return None

    def delete_event(self, event_id: str) -> bool:
        initial_count = len(self.events)
        self.events = [e for e in self.events if e["id"] != event_id]
        if len(self.events) < initial_count:
            self.save()
            return True
        return False

# Global singleton
sandbox_store = SandboxStore()
