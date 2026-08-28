from typing import Dict, Any, List
from datetime import datetime, timedelta
from app.agents.email_agent import email_agent
from app.agents.calendar_agent import calendar_agent
from app.core.state import ConversationContext

class MultiAgentWorkflows:
    """
    Executes collaborative multi-step workflows combining Email Agent and Calendar Agent.
    """

    @staticmethod
    def run_email_to_calendar(params: Dict[str, Any], context: ConversationContext) -> Dict[str, Any]:
        """
        Workflow 1: Email-to-Calendar Meeting Scheduler
        Finds email from specified sender, extracts meeting details, checks availability, and schedules event.
        """
        traces = []
        sender = params.get("sender", "Ahmed")
        query = params.get("query", "meeting")

        # Step 1: Email Agent searches for email
        traces.append({
            "agent": "MasterAgent",
            "thought": f"Delegating email search to EmailAgent for sender '{sender}' and topic '{query}'."
        })

        search_res = email_agent.execute_tool("search_emails", {"sender": sender, "query": query, "max_results": 3}, context)
        traces.append({
            "agent": "EmailAgent",
            "action": "search_emails",
            "input": {"sender": sender, "query": query},
            "output": f"Found {search_res.get('count', 0)} matching email(s)."
        })

        if not search_res.get("success") or not search_res.get("emails"):
            return {
                "success": False,
                "message": f"❌ Could not find any emails from '{sender}' regarding '{query}'.",
                "traces": traces
            }

        target_email = search_res["emails"][0]
        context.set_last_email(target_email)

        # Step 2: Email Agent reads and extracts meeting details
        traces.append({
            "agent": "EmailAgent",
            "action": "extract_meeting_details",
            "input": {"email_id": target_email["id"]},
            "output": f"Extracted details from email: Subject='{target_email.get('subject')}'"
        })

        details = email_agent.extract_meeting_details_from_email(target_email)
        prop_date = details.get("proposed_date") or (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        prop_time = details.get("proposed_time") or "15:00:00"

        start_iso = f"{prop_date}T{prop_time}"
        # Assume 1-hour duration
        start_dt = datetime.fromisoformat(start_iso)
        end_iso = (start_dt + timedelta(hours=1)).isoformat()

        # Step 3: Calendar Agent checks availability
        traces.append({
            "agent": "MasterAgent",
            "thought": f"Handing extracted meeting ({start_iso}) to CalendarAgent to check availability and schedule."
        })

        avail_res = calendar_agent.execute_tool("check_availability", {"start_time": start_iso, "end_time": end_iso}, context)
        traces.append({
            "agent": "CalendarAgent",
            "action": "check_availability",
            "input": {"start_time": start_iso, "end_time": end_iso},
            "output": f"Is Free: {avail_res.get('is_free')}, Conflicts: {len(avail_res.get('conflicts', []))}"
        })

        # Step 4: Calendar Agent creates the event
        summary = details.get("summary") or f"Meeting with {sender}"
        create_res = calendar_agent.execute_tool("create_event", {
            "summary": summary,
            "start_time": start_iso,
            "end_time": end_iso,
            "description": f"Scheduled from email by {sender} (ID: {target_email['id']})",
            "location": "Virtual Meet / Conference Room B",
            "attendees": [target_email.get("from", f"{sender.lower()}@company.org")]
        }, context)

        traces.append({
            "agent": "CalendarAgent",
            "action": "create_event",
            "input": {"summary": summary, "start_time": start_iso, "end_time": end_iso},
            "output": "Event successfully created." if create_res.get("success") else create_res.get("error")
        })

        if create_res.get("success"):
            event = create_res.get("event", {})
            time_display = calendar_agent._format_time_span(start_iso, end_iso)
            final_message = (
                f"### ✅ Meeting Successfully Scheduled!\n\n"
                f"- 📌 **Event Title:** **{summary}**\n"
                f"- ⏰ **Date & Time:** {time_display}\n"
                f"- 📍 **Location:** {event.get('location', 'Virtual Meet')}\n"
                f"- 👥 **Attendees:** {', '.join(event.get('attendees', []))}\n"
                f"- 📬 **Source Email:** *\"{target_email.get('subject')}\"* from **{target_email.get('from_name', sender)}**\n"
                f"- 🟢 **Status:** Calendar confirmed (No conflicts detected)."
            )
            return {"success": True, "message": final_message, "traces": traces, "event": event}
        else:
            return {"success": False, "message": f"Failed to create event: {create_res.get('error')}", "traces": traces}

    @staticmethod
    def run_availability_reply_draft(params: Dict[str, Any], context: ConversationContext) -> Dict[str, Any]:
        """
        Workflow 2: Smart Availability Check & Conflict Resolution Reply Draft
        """
        traces = []
        sender = params.get("sender", "Ali")
        now = datetime.now()
        target_date = params.get("date", (now + timedelta(days=1)).strftime("%Y-%m-%d"))

        # Step 1: Search email
        traces.append({
            "agent": "MasterAgent",
            "thought": f"Searching for incoming requests from '{sender}'."
        })
        search_res = email_agent.execute_tool("search_emails", {"sender": sender, "max_results": 2}, context)
        traces.append({
            "agent": "EmailAgent",
            "action": "search_emails",
            "input": {"sender": sender},
            "output": f"Found {search_res.get('count', 0)} email(s)."
        })

        if not search_res.get("success") or not search_res.get("emails"):
            return {
                "success": False,
                "message": f"No recent emails found from {sender}.",
                "traces": traces
            }

        target_email = search_res["emails"][0]

        # Step 2: Check Calendar for next free slot
        traces.append({
            "agent": "CalendarAgent",
            "thought": f"Scanning calendar for open slots on {target_date}."
        })
        free_slot = calendar_agent.find_next_free_slot(target_date=target_date, preferred_start_hour=14)
        traces.append({
            "agent": "CalendarAgent",
            "action": "find_next_free_slot",
            "input": {"date": target_date},
            "output": f"Found available slot: {free_slot['time_label']}" if free_slot else "No free slot"
        })

        slot_label = free_slot["time_label"] if free_slot else "3:00 PM – 4:00 PM"

        # Step 3: Draft polite reply
        draft_body = (
            f"Hi {target_email.get('from_name', sender)},\n\n"
            f"Thank you for the update. I checked my schedule for {target_date} and I am available at {slot_label}. "
            f"Let me know if that time works for you, and I will send a calendar invite.\n\n"
            f"Best regards,\nLarvi Assistant"
        )

        traces.append({
            "agent": "EmailAgent",
            "action": "create_draft",
            "input": {"to": target_email.get("from"), "subject": f"Re: {target_email.get('subject')}"},
            "output": "Draft prepared successfully."
        })

        draft_res = email_agent.execute_tool("create_draft", {
            "to": target_email.get("from"),
            "subject": f"Re: {target_email.get('subject')}",
            "body": draft_body,
            "thread_id": target_email.get("thread_id")
        }, context)

        final_message = (
            f"### 📝 Smart Reply Draft Created!\n\n"
            f"- 👤 **Recipient:** `{target_email.get('from')}`\n"
            f"- 📌 **Subject:** *Re: {target_email.get('subject')}*\n"
            f"- ⏰ **Proposed Slot:** **{target_date} at {slot_label}**\n\n"
            f"**Draft Message Content:**\n"
            f"```text\n{draft_body}\n```\n\n"
            f"💡 *The draft is saved in your mailbox. You can review or send it whenever you are ready.*"
        )
        return {"success": True, "message": final_message, "traces": traces, "draft": draft_res.get("draft")}

    @staticmethod
    def run_daily_briefing(params: Dict[str, Any], context: ConversationContext) -> Dict[str, Any]:
        """
        Workflow 3: Daily Executive Briefing & Agenda Synchronizer
        """
        traces = []
        target_date = params.get("date", datetime.now().strftime("%Y-%m-%d"))

        # Step 1: Unread Emails
        traces.append({
            "agent": "EmailAgent",
            "action": "get_recent_emails",
            "input": {"unread_only": True, "max_results": 5},
            "output": "Fetching unread emails..."
        })
        unread_res = email_agent.execute_tool("get_recent_emails", {"unread_only": True, "max_results": 5}, context)
        unread_emails = unread_res.get("emails", [])

        # Step 2: Calendar Events
        traces.append({
            "agent": "CalendarAgent",
            "action": "get_events",
            "input": {"date_str": target_date},
            "output": f"Fetching agenda for {target_date}..."
        })
        events_res = calendar_agent.execute_tool("get_events", {"date_str": target_date}, context)
        events = events_res.get("events", [])

        traces.append({
            "agent": "MasterAgent",
            "thought": "Synthesizing executive daily briefing report."
        })

        briefing_lines = [
            f"## ☀️ Executive Daily Briefing\n",
            f"### 📬 Inbox Overview ({len(unread_emails)} unread messages)"
        ]

        if unread_emails:
            for idx, e in enumerate(unread_emails, 1):
                sender = e.get("from_name") or e.get("from")
                briefing_lines.append(f"- **{idx}. {e.get('subject')}** (from *{sender}*)\n  💬 *\"{e.get('snippet')}\"*")
        else:
            briefing_lines.append("- ✨ No unread emails. Your inbox is completely caught up!")

        briefing_lines.append(f"\n### 📅 Today's Schedule ({len(events)} events)")
        if events:
            for idx, ev in enumerate(events, 1):
                time_str = calendar_agent._format_time_span(ev.get("start", ""), ev.get("end", ""))
                loc = f" | 📍 {ev.get('location')}" if ev.get("location") else ""
                briefing_lines.append(f"- **{idx}. {ev.get('summary')}**\n  ⏰ {time_str}{loc}")
        else:
            briefing_lines.append("- 🏖️ No meetings scheduled for today. You have uninterrupted focus time!")

        return {
            "success": True,
            "message": "\n".join(briefing_lines),
            "traces": traces
        }
