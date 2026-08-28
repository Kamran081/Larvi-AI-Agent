import os
import json
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

from app.config import settings


class LLMClient:
    """
    Unified LLM Client.

    Supports:
    - Google Gemini using google-genai
    - OpenAI API key detection
    - Deterministic fallback planner

    The deterministic planner ensures that basic email and
    calendar commands continue working even if the live LLM
    is unavailable.
    """

    def __init__(self):
        self.gemini_key = settings.GEMINI_API_KEY
        self.openai_key = settings.OPENAI_API_KEY
        self.model_name = settings.DEFAULT_MODEL
        self._gemini_client = None

        if self.gemini_key:
            try:
                from google import genai

                self._gemini_client = genai.Client(
                    api_key=self.gemini_key
                )

                print("[LLMClient] Gemini client initialized.")

            except Exception as e:
                print(
                    f"[LLMClient] Failed to initialize Gemini client: {e}"
                )

    # ============================================================
    # STATUS
    # ============================================================

    def is_live_llm_available(self) -> bool:
        return bool(
            self._gemini_client or self.openai_key
        )

    # ============================================================
    # MAIN PLANNER
    # ============================================================

    def plan_and_extract(
        self,
        prompt: str,
        context_str: str,
        active_date_str: Optional[str] = None
    ) -> Dict[str, Any]:

        now = datetime.now()

        date_today = (
            active_date_str
            or now.strftime("%Y-%m-%d")
        )

        date_tomorrow = (
            now + timedelta(days=1)
        ).strftime("%Y-%m-%d")

        # --------------------------------------------------------
        # GEMINI
        # --------------------------------------------------------

        if self._gemini_client:

            try:

                system_instruction = (
                    "You are the Core Planner of Larvi AI Agent.\n"
                    "Return ONLY valid JSON.\n\n"

                    f"Today's date: {date_today}\n"
                    f"Tomorrow's date: {date_tomorrow}\n\n"

                    f"Conversation context:\n"
                    f"{context_str}\n\n"

                    "IMPORTANT RULES:\n"

                    "1. Understand email and calendar requests.\n"

                    "2. If the user provides an email address, "
                    "use that exact email address.\n"

                    "3. Never replace a user-provided email address "
                    "with a hardcoded address.\n"

                    "4. For email drafts, extract recipient, subject "
                    "and body from the user's request.\n"

                    "5. For send-email requests, extract recipient, "
                    "subject and body whenever provided.\n"

                    "6. If the user says 'find emails from SHEIN', "
                    "use SHEIN as the sender.\n"

                    "7. If the user says 'show recent emails', "
                    "use get_recent_emails.\n"

                    "8. If the user says 'show unread emails', "
                    "use get_recent_emails with unread_only=true.\n"

                    "9. If the user says 'it', 'that meeting', "
                    "'this meeting', or 'the event', use the last "
                    "event from conversation context.\n"

                    "10. If the user says 'move it to 5 PM', "
                    "update the existing event instead of creating "
                    "a new event.\n"

                    "11. If the user says 'change the title to X', "
                    "update the existing event.\n"

                    "12. Preserve existing event date unless the "
                    "user explicitly provides another date.\n"

                    "13. Preserve existing duration when changing "
                    "only the start time.\n\n"

                    "Valid intent values:\n"
                    "email, calendar, multi_agent_workflow, general\n\n"

                    "Valid agents:\n"
                    "EmailAgent, CalendarAgent, "
                    "MultiAgentWorkflow, MasterAgent\n\n"

                    "Return JSON fields:\n"
                    "intent, agent, workflow_name, tool_calls, thought\n\n"

                    "tool_calls format:\n"
                    "[{\"agent\": \"EmailAgent\", "
                    "\"tool_name\": \"send_email\", "
                    "\"args\": {}}]"
                )

                response = self._gemini_client.models.generate_content(
                    model=self.model_name,
                    contents=(
                        system_instruction
                        + "\n\nUser Request: "
                        + prompt
                    )
                )

                text = response.text.strip()

                clean_json = re.sub(
                    r"^```json\s*|\s*```$",
                    "",
                    text,
                    flags=re.MULTILINE
                ).strip()

                return json.loads(clean_json)

            except Exception as e:

                print(
                    f"[LLMClient] Live planning error: {e}"
                )

                print(
                    "[LLMClient] Using deterministic planner."
                )

        # --------------------------------------------------------
        # FALLBACK
        # --------------------------------------------------------

        return self._deterministic_plan(
            prompt,
            context_str,
            date_today,
            date_tomorrow
        )

    # ============================================================
    # EMAIL HELPERS
    # ============================================================

    def _extract_email_address(
        self,
        text: str
    ) -> Optional[str]:

        match = re.search(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            text
        )

        if match:
            return match.group(0)

        return None

    def _extract_email_subject(
        self,
        text: str
    ) -> Optional[str]:

        patterns = [
            r"subject\s+(?:is|to|:)\s*[\"']?(.+?)[\"']?(?=\s+(?:saying|that|with body|body|message)\b|$)",
            r"subject\s*[=:]\s*[\"']?(.+?)[\"']?(?=\s+(?:saying|that|with body|body|message)\b|$)",
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text,
                re.IGNORECASE
            )

            if match:

                subject = match.group(1).strip()

                subject = subject.strip(
                    " \t\n\r\"'"
                )

                if subject:
                    return subject

        return None

    def _extract_email_body(
        self,
        text: str
    ) -> Optional[str]:

        patterns = [

            r"\bsaying\s+(.+)$",

            r"\bthat\s+(.+)$",

            r"\bwith\s+(?:the\s+)?body\s*[:\-]?\s*(.+)$",

            r"\bbody\s*[:\-]\s*(.+)$",

            r"\bmessage\s*[:\-]\s*(.+)$",
        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                text,
                re.IGNORECASE
            )

            if match:

                body = match.group(1).strip()

                body = body.strip(
                    " \t\n\r\"'"
                )

                if body:
                    return body

        return None

    def _extract_sender(
        self,
        text: str
    ) -> str:

        # from: shein@email.com
        match = re.search(
            r"\bfrom\s*:\s*([^\s,]+@[^\s,]+)",
            text,
            re.IGNORECASE
        )

        if match:
            return match.group(1)

        # from SHEIN
        match = re.search(
            r"\bfrom\s+([A-Za-z0-9_.@-]+)",
            text,
            re.IGNORECASE
        )

        if match:

            sender = match.group(1)

            # Remove common trailing words
            sender = re.sub(
                r"\b(?:and|with|about|subject)\b.*$",
                "",
                sender,
                flags=re.IGNORECASE
            )

            return sender.strip()

        return ""

    # ============================================================
    # TIME EXTRACTION
    # ============================================================

    def _extract_time(
        self,
        text: str
    ) -> Optional[tuple]:

        text = text.lower()

        match = re.search(
            r"(?:at|to|from)?\s*"
            r"(\d{1,2})"
            r"(?:[:.](\d{2}))?"
            r"\s*(am|pm)\b",
            text
        )

        if match:

            hour = int(match.group(1))

            minute = int(
                match.group(2) or 0
            )

            meridiem = match.group(3)

            if meridiem == "pm" and hour < 12:
                hour += 12

            elif meridiem == "am" and hour == 12:
                hour = 0

            return hour, minute

        match = re.search(
            r"(?:at|to|from)?\s*"
            r"(\d{1,2}):(\d{2})\b",
            text
        )

        if match:

            hour = int(match.group(1))
            minute = int(match.group(2))

            if 0 <= hour <= 23:
                return hour, minute

        return None

    # ============================================================
    # EVENT DATE
    # ============================================================

    def _extract_event_date(
        self,
        context_str: str,
        fallback_date: str
    ) -> str:

        match = re.search(
            r"(20\d{2}-\d{2}-\d{2})",
            context_str
        )

        if match:
            return match.group(1)

        return fallback_date

    # ============================================================
    # TITLE EXTRACTION
    # ============================================================

    def _extract_title(
        self,
        prompt: str
    ) -> Optional[str]:

        patterns = [

            r"\bcalled\s+(.+?)(?=\s+(?:tomorrow|today|at|on)\b|$)",

            r"\bnamed\s+(.+?)(?=\s+(?:tomorrow|today|at|on)\b|$)",

            r"\btitled\s+(.+?)(?=\s+(?:tomorrow|today|at|on)\b|$)",

            r"\btitle\s+(?:is|to|as)\s+(.+?)$",

            r"\bname\s+(?:is|to|as)\s+(.+?)$",

        ]

        for pattern in patterns:

            match = re.search(
                pattern,
                prompt,
                re.IGNORECASE
            )

            if match:

                title = match.group(1).strip()

                title = title.strip(
                    " \t\n\r\"'"
                )

                if title:
                    return title

        return None

    # ============================================================
    # DETERMINISTIC PLANNER
    # ============================================================

    def _deterministic_plan(
        self,
        prompt: str,
        context_str: str,
        date_today: str,
        date_tomorrow: str
    ) -> Dict[str, Any]:

        original_prompt = prompt.strip()
        p = original_prompt.lower()

        # ========================================================
        # 1. EMAIL DRAFT
        # ========================================================

        if (
            "draft" in p
            and
            (
                "email" in p
                or "mail" in p
            )
        ):

            recipient = self._extract_email_address(
                original_prompt
            )

            if not recipient:

                recipient = (
                    "ali.raza@partner.io"
                    if "ali" in p
                    else (
                        "ahmed.khan@company.org"
                        if "ahmed" in p
                        else "partner@company.org"
                    )
                )

            subject = (
                self._extract_email_subject(
                    original_prompt
                )
                or "Draft: Follow-up Sync"
            )

            body = (
                self._extract_email_body(
                    original_prompt
                )
                or (
                    "Hi,\n\n"
                    "Thank you for reaching out. "
                    "Let's connect soon.\n\n"
                    "Best,\n"
                    "Larvi Assistant"
                )
            )

            return {
                "intent": "email",
                "agent": "EmailAgent",
                "thought": (
                    f"Creating an email draft for {recipient}."
                ),
                "tool_calls": [
                    {
                        "agent": "EmailAgent",
                        "tool_name": "create_draft",
                        "args": {
                            "to": recipient,
                            "subject": subject,
                            "body": body
                        }
                    }
                ]
            }

        # ========================================================
        # 2. SEND EMAIL
        # ========================================================

        if (
            (
                p.startswith("send")
                or "send an email" in p
                or "send email" in p
                or "write an email to" in p
            )
            and
            (
                "email" in p
                or "mail" in p
            )
        ):

            recipient = self._extract_email_address(
                original_prompt
            )

            if not recipient:

                recipient = (
                    "ali.raza@partner.io"
                    if "ali" in p
                    else (
                        "ahmed.khan@company.org"
                        if "ahmed" in p
                        else "colleague@company.org"
                    )
                )

            subject = (
                self._extract_email_subject(
                    original_prompt
                )
                or (
                    "Project Update"
                    if "project" in p
                    else "Follow-up"
                )
            )

            body = (
                self._extract_email_body(
                    original_prompt
                )
                or (
                    "Hello,\n\n"
                    "Following up on our discussion. "
                    "Please let me know if you need "
                    "any additional details.\n\n"
                    "Best regards,"
                )
            )

            return {
                "intent": "email",
                "agent": "EmailAgent",
                "thought": (
                    f"Sending an email to {recipient}."
                ),
                "tool_calls": [
                    {
                        "agent": "EmailAgent",
                        "tool_name": "send_email",
                        "args": {
                            "to": recipient,
                            "subject": subject,
                            "body": body
                        }
                    }
                ]
            }

        # ========================================================
        # 3. EMAIL -> CALENDAR WORKFLOW
        # ========================================================

        if (
            (
                "email" in p
                or "mail" in p
                or "from" in p
            )
            and
            (
                "calendar" in p
                or "schedule" in p
                or "meeting" in p
                or "event" in p
            )
            and
            (
                "find" in p
                or "check" in p
                or "extract" in p
                or "put" in p
                or "set" in p
                or "book" in p
            )
        ):

            sender = self._extract_sender(
                original_prompt
            )

            return {
                "intent": "multi_agent_workflow",
                "agent": "MultiAgentWorkflow",
                "workflow_name": "email_to_calendar_meeting",
                "thought": (
                    "Coordinating EmailAgent and "
                    "CalendarAgent."
                ),
                "parameters": {
                    "sender": sender or "Ahmed",
                    "query": "meeting",
                    "date_hint": date_tomorrow
                }
            }

        # ========================================================
        # 4. AVAILABILITY + REPLY
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "free",
                    "available",
                    "availability",
                    "conflict"
                ]
            )
            and
            any(
                w in p
                for w in [
                    "draft",
                    "reply",
                    "email",
                    "message",
                    "respond"
                ]
            )
        ):

            return {
                "intent": "multi_agent_workflow",
                "agent": "MultiAgentWorkflow",
                "workflow_name": "availability_reply_draft",
                "thought": (
                    "Checking calendar availability "
                    "and preparing an email response."
                ),
                "parameters": {
                    "sender": (
                        self._extract_sender(
                            original_prompt
                        )
                        or "Ali"
                    ),
                    "date": date_tomorrow
                }
            }

        # ========================================================
        # 5. DAILY BRIEFING
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "briefing",
                    "summary of my day",
                    "daily overview",
                    "morning update",
                    "executive update",
                    "catch me up"
                ]
            )
            or
            "daily briefing" in p
        ):

            return {
                "intent": "multi_agent_workflow",
                "agent": "MultiAgentWorkflow",
                "workflow_name": "daily_briefing",
                "thought": (
                    "Compiling emails and calendar events."
                ),
                "parameters": {
                    "date": date_today
                }
            }

        # ========================================================
        # 6. CHANGE EVENT TITLE
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "change",
                    "rename",
                    "update"
                ]
            )
            and
            (
                "title" in p
                or "name" in p
            )
        ):

            new_title = self._extract_title(
                original_prompt
            )

            if not new_title:

                match = re.search(
                    r"(?:title|name)\s+(?:to|as)\s+(.+)$",
                    original_prompt,
                    re.IGNORECASE
                )

                if match:
                    new_title = (
                        match.group(1)
                        .strip()
                        .strip("\"'")
                    )

            if new_title:

                return {
                    "intent": "calendar",
                    "agent": "CalendarAgent",
                    "thought": (
                        f"Changing the referenced event title "
                        f"to '{new_title}'."
                    ),
                    "tool_calls": [
                        {
                            "agent": "CalendarAgent",
                            "tool_name": "update_event",
                            "args": {
                                "use_context_event": True,
                                "summary": new_title
                            }
                        }
                    ]
                }

        # ========================================================
        # 7. MOVE / RESCHEDULE EVENT
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "move",
                    "reschedule",
                    "push",
                    "delay",
                    "postpone"
                ]
            )
            and
            (
                "it" in p
                or "meeting" in p
                or "event" in p
                or "pm" in p
                or "am" in p
            )
        ):

            extracted_time = self._extract_time(
                p
            )

            if extracted_time:

                start_hour, minute = extracted_time

                event_date = self._extract_event_date(
                    context_str,
                    date_tomorrow
                )

                start_time = (
                    f"{event_date}T"
                    f"{start_hour:02d}:"
                    f"{minute:02d}:00"
                )

                end_hour = start_hour + 1

                if end_hour >= 24:

                    next_date = (
                        datetime.strptime(
                            event_date,
                            "%Y-%m-%d"
                        )
                        + timedelta(days=1)
                    ).strftime("%Y-%m-%d")

                    end_time = (
                        f"{next_date}T"
                        f"{end_hour - 24:02d}:"
                        f"{minute:02d}:00"
                    )

                else:

                    end_time = (
                        f"{event_date}T"
                        f"{end_hour:02d}:"
                        f"{minute:02d}:00"
                    )

                return {
                    "intent": "calendar",
                    "agent": "CalendarAgent",
                    "thought": (
                        "Rescheduling the referenced event."
                    ),
                    "tool_calls": [
                        {
                            "agent": "CalendarAgent",
                            "tool_name": "update_event",
                            "args": {
                                "use_context_event": True,
                                "start_time": start_time,
                                "end_time": end_time
                            }
                        }
                    ]
                }

        # ========================================================
        # 8. CALENDAR AVAILABILITY
        # ========================================================

        if any(
            w in p
            for w in [
                "free",
                "available",
                "availability",
                "busy",
                "conflict",
                "free slot",
                "open slot"
            ]
        ):

            target_date = (
                date_tomorrow
                if "tomorrow" in p
                else date_today
            )

            start_iso = (
                f"{target_date}T16:00:00"
            )

            end_iso = (
                f"{target_date}T17:00:00"
            )

            extracted_time = self._extract_time(
                p
            )

            if extracted_time:

                hr, minute = extracted_time

                start_iso = (
                    f"{target_date}T"
                    f"{hr:02d}:"
                    f"{minute:02d}:00"
                )

                end_hour = (
                    hr + 1
                ) % 24

                end_iso = (
                    f"{target_date}T"
                    f"{end_hour:02d}:"
                    f"{minute:02d}:00"
                )

            return {
                "intent": "calendar",
                "agent": "CalendarAgent",
                "thought": (
                    "Checking calendar availability."
                ),
                "tool_calls": [
                    {
                        "agent": "CalendarAgent",
                        "tool_name": "check_availability",
                        "args": {
                            "start_time": start_iso,
                            "end_time": end_iso
                        }
                    }
                ]
            }

        # ========================================================
        # 9. CREATE CALENDAR EVENT
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "schedule",
                    "create",
                    "book",
                    "set up",
                    "add",
                    "plan"
                ]
            )
            and
            any(
                w in p
                for w in [
                    "meeting",
                    "event",
                    "call",
                    "sync",
                    "standup",
                    "appointment",
                    "session"
                ]
            )
        ):

            target_date = (
                date_tomorrow
                if "tomorrow" in p
                else date_today
            )

            summary = (
                self._extract_title(
                    original_prompt
                )
                or "New Meeting"
            )

            if summary == "New Meeting":

                if "with ali" in p:
                    summary = "Meeting with Ali"

                elif "with ahmed" in p:
                    summary = "Meeting with Ahmed"

                elif "project" in p:
                    summary = "Project Discussion"

                elif "standup" in p:
                    summary = "Team Standup"

            extracted_time = self._extract_time(
                p
            )

            if extracted_time:

                start_hr, minute = extracted_time

            else:

                start_hr = 15
                minute = 0

            start_time = (
                f"{target_date}T"
                f"{start_hr:02d}:"
                f"{minute:02d}:00"
            )

            end_hour = start_hr + 1

            if end_hour >= 24:

                next_date = (
                    datetime.strptime(
                        target_date,
                        "%Y-%m-%d"
                    )
                    + timedelta(days=1)
                ).strftime("%Y-%m-%d")

                end_time = (
                    f"{next_date}T"
                    f"{end_hour - 24:02d}:"
                    f"{minute:02d}:00"
                )

            else:

                end_time = (
                    f"{target_date}T"
                    f"{end_hour:02d}:"
                    f"{minute:02d}:00"
                )

            return {
                "intent": "calendar",
                "agent": "CalendarAgent",
                "thought": (
                    f"Creating calendar event '{summary}'."
                ),
                "tool_calls": [
                    {
                        "agent": "CalendarAgent",
                        "tool_name": "create_event",
                        "args": {
                            "summary": summary,
                            "start_time": start_time,
                            "end_time": end_time,
                            "description": (
                                "Scheduled via Larvi AI Agent"
                            )
                        }
                    }
                ]
            }

        # ========================================================
        # 10. DELETE EVENT
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "cancel",
                    "delete",
                    "remove",
                    "drop",
                    "clear"
                ]
            )
            and
            any(
                w in p
                for w in [
                    "meeting",
                    "event",
                    "call",
                    "appointment",
                    "standup",
                    "sync"
                ]
            )
        ):

            return {
                "intent": "calendar",
                "agent": "CalendarAgent",
                "thought": (
                    "Cancelling the referenced calendar event."
                ),
                "tool_calls": [
                    {
                        "agent": "CalendarAgent",
                        "tool_name": "delete_event",
                        "args": {
                            "use_context_event": True,
                            "query": (
                                "project"
                                if "project" in p
                                else (
                                    "standup"
                                    if "standup" in p
                                    else ""
                                )
                            )
                        }
                    }
                ]
            }

        # ========================================================
        # 11. RECENT EMAILS
        # ========================================================

        if (
            (
                "recent emails" in p
                or "recent email" in p
                or "latest emails" in p
                or "latest email" in p
                or "show my emails" in p
                or "show emails" in p
            )
            and
            "unread" not in p
        ):

            return {
                "intent": "email",
                "agent": "EmailAgent",
                "thought": (
                    "Retrieving recent emails."
                ),
                "tool_calls": [
                    {
                        "agent": "EmailAgent",
                        "tool_name": "get_recent_emails",
                        "args": {
                            "unread_only": False,
                            "max_results": 5
                        }
                    }
                ]
            }

        # ========================================================
        # 12. UNREAD EMAILS
        # ========================================================

        if (
            "unread" in p
            and
            (
                "email" in p
                or "emails" in p
                or "mail" in p
                or "messages" in p
                or "inbox" in p
            )
        ):

            return {
                "intent": "email",
                "agent": "EmailAgent",
                "thought": (
                    "Retrieving unread emails."
                ),
                "tool_calls": [
                    {
                        "agent": "EmailAgent",
                        "tool_name": "get_recent_emails",
                        "args": {
                            "unread_only": True,
                            "max_results": 5
                        }
                    }
                ]
            }

        # ========================================================
        # 13. SEARCH EMAILS
        # ========================================================

        if (
            (
                "find emails" in p
                or "find email" in p
                or "search emails" in p
                or "search email" in p
                or "emails from" in p
                or "email from" in p
                or "mail from" in p
            )
        ):

            sender = self._extract_sender(
                original_prompt
            )

            query = ""

            if "meeting" in p:
                query = "meeting"

            elif "project" in p:
                query = "project"

            elif "marketing" in p:
                query = "marketing"

            return {
                "intent": "email",
                "agent": "EmailAgent",
                "thought": (
                    f"Searching emails from '{sender}'."
                ),
                "tool_calls": [
                    {
                        "agent": "EmailAgent",
                        "tool_name": "search_emails",
                        "args": {
                            "sender": sender,
                            "query": query,
                            "max_results": 5
                        }
                    }
                ]
            }

        # ========================================================
        # 14. VIEW CALENDAR
        # ========================================================

        if (
            any(
                w in p
                for w in [
                    "calendar",
                    "events",
                    "agenda",
                    "appointments",
                    "upcoming meetings",
                    "my meetings"
                ]
            )
        ):

            target_date = (
                date_tomorrow
                if "tomorrow" in p
                else (
                    date_today
                    if "today" in p
                    else None
                )
            )

            return {
                "intent": "calendar",
                "agent": "CalendarAgent",
                "thought": (
                    "Fetching calendar events."
                ),
                "tool_calls": [
                    {
                        "agent": "CalendarAgent",
                        "tool_name": "get_events",
                        "args": {
                            "date_str": target_date
                        }
                    }
                ]
            }

        # ========================================================
        # 15. GENERAL FALLBACK
        # ========================================================

        return {
            "intent": "general",
            "agent": "MasterAgent",
            "thought": (
                "General conversational assistance."
            ),
            "tool_calls": []
        }


# ================================================================
# GLOBAL SINGLETON
# ================================================================

llm_client = LLMClient()