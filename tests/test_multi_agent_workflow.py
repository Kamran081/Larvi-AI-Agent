import pytest
from datetime import datetime, timedelta
from app.workflows.orchestrator import workflow_orchestrator
from app.core.state import ConversationContext
from app.services.sandbox_store import sandbox_store

@pytest.fixture(autouse=True)
def reset_store():
    sandbox_store.reset()

def test_workflow_1_email_to_calendar():
    """
    Workflow 1: Email-to-Calendar Meeting Scheduler
    Finds email from Ahmed, extracts details (Sprint Planning at 3 PM), checks availability, and schedules event.
    """
    context = ConversationContext()
    res = workflow_orchestrator.execute_workflow("email_to_calendar_meeting", {
        "sender": "Ahmed",
        "query": "meeting"
    }, context)

    assert res["success"] is True
    assert "Meeting Successfully Scheduled" in res["message"]
    assert res.get("event") is not None
    assert "Sprint Planning" in res["event"]["summary"] or "Ahmed" in res["event"]["summary"]
    # Verify traces are populated
    assert len(res.get("traces", [])) >= 4
    # Verify event persisted in sandbox
    found_events = [e for e in sandbox_store.events if "Sprint Planning" in e["summary"] or "Ahmed" in e["summary"]]
    assert len(found_events) >= 1

def test_workflow_2_availability_reply_draft():
    """
    Workflow 2: Smart Availability Check & Conflict Resolution Reply Draft
    Checks email from Ali, checks calendar free slots, and drafts a polite reply.
    """
    context = ConversationContext()
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    res = workflow_orchestrator.execute_workflow("availability_reply_draft", {
        "sender": "Ali",
        "date": tomorrow
    }, context)

    assert res["success"] is True
    assert "Smart Reply Draft Created" in res["message"]
    assert res.get("draft") is not None
    assert "ali.raza@partner.io" in res["draft"]["to"]
    assert len(sandbox_store.drafts) >= 1

def test_workflow_3_daily_briefing():
    """
    Workflow 3: Daily Executive Briefing & Agenda Synchronizer
    Fetches unread emails and today's meetings, and synthesizes an executive summary.
    """
    context = ConversationContext()
    res = workflow_orchestrator.execute_workflow("daily_briefing", {
        "date": datetime.now().strftime("%Y-%m-%d")
    }, context)

    assert res["success"] is True
    assert "Executive Daily Briefing" in res["message"]
    assert "Inbox Overview" in res["message"]
    assert "Today's Schedule" in res["message"]
