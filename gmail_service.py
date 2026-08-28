import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime

class ConversationContext:
    """
    Manages multi-turn conversation memory, active entity references, and pending confirmations.
    """

    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.history: List[Dict[str, Any]] = []
        self.active_entities: Dict[str, Any] = {
            "last_email": None,      # {id, subject, sender, snippet, thread_id}
            "last_event": None,      # {id, summary, start, end, location}
            "last_person": None,     # {name, email}
            "last_date": None,       # 'YYYY-MM-DD'
            "last_workflow": None    # name of last triggered workflow
        }
        self.pending_confirmation: Optional[Dict[str, Any]] = None

    def add_turn(self, role: str, content: str, traces: Optional[List[Dict[str, Any]]] = None, metadata: Optional[Dict[str, Any]] = None):
        turn = {
            "id": str(uuid.uuid4()),
            "role": role,  # 'user' | 'assistant' | 'system'
            "content": content,
            "traces": traces or [],
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat()
        }
        self.history.append(turn)

    def set_last_email(self, email: Dict[str, Any]):
        self.active_entities["last_email"] = {
            "id": email.get("id"),
            "subject": email.get("subject"),
            "from": email.get("from"),
            "from_name": email.get("from_name"),
            "snippet": email.get("snippet"),
            "thread_id": email.get("thread_id")
        }
        if email.get("from_name"):
            self.set_last_person(email.get("from_name"), email.get("from"))

    def set_last_event(self, event: Dict[str, Any]):
        self.active_entities["last_event"] = {
            "id": event.get("id"),
            "summary": event.get("summary"),
            "start": event.get("start"),
            "end": event.get("end"),
            "location": event.get("location")
        }

    def set_last_person(self, name: str, email: Optional[str] = None):
        self.active_entities["last_person"] = {
            "name": name,
            "email": email
        }

    def set_pending_confirmation(self, action_type: str, description: str, payload: Dict[str, Any], tool_name: str) -> str:
        confirmation_id = str(uuid.uuid4())
        self.pending_confirmation = {
            "id": confirmation_id,
            "action_type": action_type,
            "description": description,
            "payload": payload,
            "tool_name": tool_name,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
        return confirmation_id

    def clear_pending_confirmation(self):
        self.pending_confirmation = None

    def resolve_context_references(self, query: str) -> Dict[str, Any]:
        """
        Extract relevant context references when pronouns like 'it', 'that meeting',
        'that email', 'him', 'her' are used in a follow-up prompt.
        """
        q_lower = query.lower()
        context_hints = {}

        if any(term in q_lower for term in ["it", "that", "the meeting", "this meeting", "reschedule it", "cancel it", "move it"]):
            if self.active_entities.get("last_event"):
                context_hints["referenced_event"] = self.active_entities["last_event"]

        if any(term in q_lower for term in ["that email", "this email", "the email", "his email", "her email", "reply to it"]):
            if self.active_entities.get("last_email"):
                context_hints["referenced_email"] = self.active_entities["last_email"]

        if any(term in q_lower for term in ["him", "her", "them", "to him", "to her"]):
            if self.active_entities.get("last_person"):
                context_hints["referenced_person"] = self.active_entities["last_person"]

        return context_hints

    def get_summary_context(self) -> str:
        """Returns brief text format of active memory for LLM system prompt injection."""
        parts = []
        if self.active_entities.get("last_email"):
            em = self.active_entities["last_email"]
            parts.append(f"Last Email: '{em.get('subject')}' from {em.get('from_name')} (ID: {em.get('id')})")
        if self.active_entities.get("last_event"):
            ev = self.active_entities["last_event"]
            parts.append(f"Last Event: '{ev.get('summary')}' at {ev.get('start')} (ID: {ev.get('id')})")
        if self.active_entities.get("last_person"):
            p = self.active_entities["last_person"]
            parts.append(f"Last Person Mentioned: {p.get('name')} <{p.get('email')}>")
        return " | ".join(parts) if parts else "None"

class SessionManager:
    """Manages active sessions in-memory."""
    def __init__(self):
        self.sessions: Dict[str, ConversationContext] = {}

    def get_or_create(self, session_id: Optional[str] = None) -> ConversationContext:
        if not session_id or session_id not in self.sessions:
            new_id = session_id or str(uuid.uuid4())
            self.sessions[new_id] = ConversationContext(session_id=new_id)
            return self.sessions[new_id]
        return self.sessions[session_id]

# Global singleton
session_manager = SessionManager()
