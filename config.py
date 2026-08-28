from typing import Dict, Any, List, Optional

from app.tools.email_tools import (
    search_emails,
    read_email,
    get_recent_emails,
    list_emails,
    create_draft,
    send_email,
    reply_email,
    EMAIL_TOOL_DEFINITIONS
)

from app.core.guardrails import safety_guard
from app.core.state import ConversationContext


class EmailAgent:
    """
    Specialized Agent for Email Management.

    Handles:
    - Searching emails
    - Listing recent emails
    - Reading emails
    - Creating drafts
    - Sending emails
    - Replying to emails
    - Maintaining email context
    - Safety confirmation for sending/replying
    """

    def __init__(self):
        self.name = "EmailAgent"
        self.tool_definitions = EMAIL_TOOL_DEFINITIONS

    # ========================================================
    # TOOL EXECUTION
    # ========================================================

    def execute_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: ConversationContext
    ) -> Dict[str, Any]:
        """
        Execute an email tool with safety verification
        and conversation-context updates.
        """

        # ----------------------------------------------------
        # Safety Guard
        # ----------------------------------------------------

        needs_confirm, action_type, description = (
            safety_guard.requires_confirmation(
                tool_name,
                args
            )
        )

        if needs_confirm:
            return safety_guard.intercept_and_stage(
                context=context,
                tool_name=tool_name,
                tool_args=args,
                custom_description=description
            )

        # ----------------------------------------------------
        # SEARCH EMAILS
        # ----------------------------------------------------

        if tool_name == "search_emails":

            result = search_emails(**args)

            if (
                result.get("success")
                and result.get("emails")
            ):
                context.set_last_email(
                    result["emails"][0]
                )

            return result

        # ----------------------------------------------------
        # READ EMAIL
        # ----------------------------------------------------

        elif tool_name == "read_email":

            result = read_email(**args)

            if (
                result.get("success")
                and result.get("email")
            ):
                context.set_last_email(
                    result["email"]
                )

            return result

        # ----------------------------------------------------
        # GET RECENT EMAILS
        # ----------------------------------------------------

        elif tool_name == "get_recent_emails":

            result = get_recent_emails(**args)

            if (
                result.get("success")
                and result.get("emails")
            ):
                context.set_last_email(
                    result["emails"][0]
                )

            return result

        # ----------------------------------------------------
        # LIST EMAILS
        # ----------------------------------------------------

        elif tool_name == "list_emails":

            result = list_emails(**args)

            if (
                result.get("success")
                and result.get("emails")
            ):
                context.set_last_email(
                    result["emails"][0]
                )

            return result

        # ----------------------------------------------------
        # CREATE DRAFT
        # ----------------------------------------------------

        elif tool_name == "create_draft":

            return create_draft(**args)

        # ----------------------------------------------------
        # SEND EMAIL
        # ----------------------------------------------------

        elif tool_name == "send_email":

            return send_email(**args)

        # ----------------------------------------------------
        # REPLY EMAIL
        # ----------------------------------------------------

        elif tool_name == "reply_email":

            return reply_email(**args)

        # ----------------------------------------------------
        # UNKNOWN TOOL
        # ----------------------------------------------------

        else:

            return {
                "success": False,
                "error": (
                    f"Unknown email tool "
                    f"'{tool_name}'"
                )
            }

    # ========================================================
    # EMAIL SUMMARY
    # ========================================================

    def summarize_emails(
        self,
        emails: List[Dict[str, Any]]
    ) -> str:
        """
        Generate a structured human-readable
        summary of emails.
        """

        if not emails:

            return (
                "📬 **No emails found** matching "
                "your criteria. Your inbox is clean!"
            )

        header = (
            f"### 📬 Mailbox Overview "
            f"({len(emails)} message"
            f"{'s' if len(emails) != 1 else ''})\n\n"
        )

        items = []

        for idx, email in enumerate(emails, 1):

            sender = (
                email.get("from_name")
                or email.get("from")
                or "Unknown sender"
            )

            subject = email.get(
                "subject",
                "No subject"
            )

            date = email.get(
                "date",
                ""
            )

            snippet = (
                email.get(
                    "snippet",
                    ""
                )
                .strip()
            )

            unread_badge = (
                "🔴 `UNREAD`"
                if email.get("is_unread")
                else "⚪ `READ`"
            )

            item_md = (
                f"**{idx}. {unread_badge} {subject}**\n"
                f"- 👤 **From:** {sender} "
                f"(`{email.get('from', '')}`)\n"
                f"- 📅 **Date:** {date}\n"
                f"- 💬 **Preview:** "
                f"*\"{snippet}\"*"
            )

            items.append(item_md)

        return (
            header
            + "\n\n---\n\n".join(items)
        )

    # ========================================================
    # EXTRACT MEETING DETAILS
    # ========================================================

    def extract_meeting_details_from_email(
        self,
        email: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze an email body and extract:
        - Meeting subject
        - Proposed date
        - Proposed time
        - Duration
        - Location
        - Attendees
        """

        import re
        from datetime import datetime, timedelta

        body = (
            email.get("body", "")
            + " "
            + email.get("subject", "")
        )

        body_lower = body.lower()

        extracted = {
            "summary": (
                f"Meeting: "
                f"{email.get('subject', 'Discussion')}"
            ),
            "proposed_date": None,
            "proposed_time": None,
            "duration_minutes": 60,
            "location": "Virtual Meet",
            "attendees": (
                [email.get("from")]
                if email.get("from")
                else []
            ),
            "source_email_id": email.get("id")
        }

        # ----------------------------------------------------
        # LOCATION
        # ----------------------------------------------------

        if (
            "google meet" in body_lower
            or "meet.google.com" in body_lower
        ):

            extracted["location"] = "Google Meet"

        elif "zoom" in body_lower:

            extracted["location"] = "Zoom Call"

        elif (
            "conference room" in body_lower
            or "room" in body_lower
            or "office" in body_lower
        ):

            room_match = re.search(
                r"(conference room [a-z0-9]+|room \d+|office \d+)",
                body_lower
            )

            if room_match:
                extracted["location"] = (
                    room_match.group(1).title()
                )

        # ----------------------------------------------------
        # DURATION
        # ----------------------------------------------------

        dur_match = re.search(
            r"(\d+)\s*(?:hour|hr|minute|min)",
            body_lower
        )

        if dur_match:

            value = int(
                dur_match.group(1)
            )

            unit = dur_match.group(0)

            if (
                "hour" in unit
                or "hr" in unit
            ):
                extracted["duration_minutes"] = (
                    value * 60
                )
            else:
                extracted["duration_minutes"] = value

        # ----------------------------------------------------
        # TIME
        # ----------------------------------------------------

        time_match = re.search(
            r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\b",
            body_lower
        )

        if time_match:

            hour = int(
                time_match.group(1)
            )

            minute = (
                int(time_match.group(2))
                if time_match.group(2)
                else 0
            )

            meridiem = (
                time_match.group(3)
            )

            if meridiem == "pm" and hour < 12:
                hour += 12

            elif meridiem == "am" and hour == 12:
                hour = 0

            elif not meridiem and hour <= 7:
                # Assume afternoon for ambiguous
                # small hour values.
                hour += 12

            extracted["proposed_time"] = (
                f"{hour:02d}:{minute:02d}:00"
            )

        # ----------------------------------------------------
        # DATE
        # ----------------------------------------------------

        now = datetime.now()

        if "day after tomorrow" in body_lower:

            extracted["proposed_date"] = (
                now + timedelta(days=2)
            ).strftime("%Y-%m-%d")

        elif "tomorrow" in body_lower:

            extracted["proposed_date"] = (
                now + timedelta(days=1)
            ).strftime("%Y-%m-%d")

        elif "today" in body_lower:

            extracted["proposed_date"] = (
                now.strftime("%Y-%m-%d")
            )

        else:

            date_match = re.search(
                r"\b(\d{4}-\d{2}-\d{2})\b",
                body
            )

            if date_match:

                extracted["proposed_date"] = (
                    date_match.group(1)
                )

            else:

                extracted["proposed_date"] = (
                    now + timedelta(days=1)
                ).strftime("%Y-%m-%d")

        return extracted


# ============================================================
# GLOBAL EMAIL AGENT
# ============================================================

email_agent = EmailAgent()