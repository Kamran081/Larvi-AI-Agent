import pytest
import time
from datetime import datetime, timedelta
from fastapi.testclient import TestClient

from app.main import app
from app.services.sandbox_store import sandbox_store
from app.tools.email_tools import (
    search_emails, read_email, get_recent_emails, create_draft, send_email, reply_email
)
from app.tools.calendar_tools import (
    get_events, search_events, check_availability, create_event, update_event, delete_event
)
from app.agents.email_agent import email_agent
from app.agents.calendar_agent import calendar_agent
from app.agents.master_agent import master_agent
from app.workflows.orchestrator import workflow_orchestrator
from app.core.state import ConversationContext, session_manager
from app.core.guardrails import safety_guard

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_environment():
    sandbox_store.reset()

# ==============================================================================
# STAGE 1: Individual Tool Unit & Boundary Testing
# ==============================================================================
class TestStage1Tools:
    """Stage 1: Validating core tool function execution, return types, and state changes."""

    def test_s1_01_search_emails_filtering(self):
        res = search_emails(sender="Ahmed", query="meeting")
        assert res["success"] is True
        assert res["count"] >= 1
        assert "Ahmed" in res["emails"][0]["from_name"]

    def test_s1_02_read_email_not_found(self):
        res = read_email("non_existent_id_999")
        assert res["success"] is False
        assert "not found" in res["error"].lower()

    def test_s1_03_create_draft_and_send_email_tools(self):
        draft_res = create_draft(to="director@company.org", subject="Q4 Budget", body="Attached is the budget report.")
        assert draft_res["success"] is True
        assert draft_res["draft"]["to"] == "director@company.org"

        send_res = send_email(to="director@company.org", subject="Q4 Budget Final", body="Sending finalized version.")
        assert send_res["success"] is True
        assert send_res["sent"]["subject"] == "Q4 Budget Final"

    def test_s1_04_reply_email_tool(self):
        reply_res = reply_email(email_id="email_msg_001", body="Confirmed, see you tomorrow!")
        assert reply_res["success"] is True
        assert "email_sent" in reply_res["sent"]["id"]

    def test_s1_05_calendar_availability_tool(self):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        avail = check_availability(f"{tomorrow}T10:00:00", f"{tomorrow}T10:30:00")
        assert avail["success"] is True
        assert avail["is_free"] is False
        assert len(avail["conflicts"]) == 1

    def test_s1_06_calendar_crud_lifecycle(self):
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        # Create
        c_res = create_event(
            summary="Stage 1 Integration Test Sync",
            start_time=f"{tomorrow}T18:00:00",
            end_time=f"{tomorrow}T19:00:00",
            location="Room 505"
        )
        assert c_res["success"] is True
        evt_id = c_res["event"]["id"]

        # Update
        u_res = update_event(event_id=evt_id, location="Virtual Google Meet")
        assert u_res["success"] is True
        assert u_res["event"]["location"] == "Virtual Google Meet"

        # Delete
        d_res = delete_event(event_id=evt_id)
        assert d_res["success"] is True
        assert delete_event(event_id=evt_id)["success"] is False

# ==============================================================================
# STAGE 2: Specialized Agent Decision & Natural Language Extraction
# ==============================================================================
class TestStage2Agents:
    """Stage 2: Validating EmailAgent and CalendarAgent autonomous logic and NLP parsing."""

    def test_s2_01_email_agent_entity_extraction(self):
        sample_email = {
            "id": "email_test_101",
            "from": "ahmed.khan@company.org",
            "from_name": "Ahmed Khan",
            "subject": "Sprint Review Sync",
            "body": "Can we sync tomorrow at 3:00 PM on Google Meet for 45 minutes?"
        }
        details = email_agent.extract_meeting_details_from_email(sample_email)
        assert details["proposed_time"] == "15:00:00"
        assert details["duration_minutes"] == 45
        assert details["location"] == "Google Meet"
        assert details["attendees"] == ["ahmed.khan@company.org"]

    def test_s2_02_calendar_agent_conflict_with_alternatives(self):
        context = ConversationContext()
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        # Check slot during Standup (10:00 AM)
        result = calendar_agent.execute_tool("check_availability", {
            "start_time": f"{tomorrow}T10:00:00",
            "end_time": f"{tomorrow}T10:30:00"
        }, context)
        assert result["is_free"] is False
        assert "suggested_alternatives" in result
        assert len(result["suggested_alternatives"]) >= 1

    def test_s2_03_email_agent_summarize_empty_and_populated(self):
        empty_summary = email_agent.summarize_emails([])
        assert "No emails found" in empty_summary

        emails = sandbox_store.emails[:2]
        pop_summary = email_agent.summarize_emails(emails)
        assert "Mailbox Overview" in pop_summary and "2 messages" in pop_summary

# ==============================================================================
# STAGE 3: Multi-Agent Collaborative Workflows
# ==============================================================================
class TestStage3Workflows:
    """Stage 3: Validating end-to-end multi-agent orchestration pipelines."""

    def test_s3_01_workflow_1_email_to_calendar(self):
        context = ConversationContext()
        start_time = time.time()
        res = workflow_orchestrator.execute_workflow("email_to_calendar_meeting", {
            "sender": "Ahmed",
            "query": "Sprint Planning"
        }, context)
        duration = time.time() - start_time

        assert res["success"] is True
        assert duration < 10.0  # Flexible execution threshold
        assert "Meeting Successfully Scheduled" in res["message"]
        # Verify trace steps include both MasterAgent, EmailAgent, and CalendarAgent
        agents_in_trace = set(t.get("agent") for t in res.get("traces", []))
        assert "MasterAgent" in agents_in_trace
        assert "EmailAgent" in agents_in_trace
        assert "CalendarAgent" in agents_in_trace

    def test_s3_02_workflow_2_availability_reply_draft(self):
        context = ConversationContext()
        res = workflow_orchestrator.execute_workflow("availability_reply_draft", {
            "sender": "Ali"
        }, context)
        assert res["success"] is True
        assert res.get("draft") is not None
        assert "ali.raza@partner.io" in res["draft"]["to"]
        assert "Larvi Assistant" in res["draft"]["body"]

    def test_s3_03_workflow_3_daily_briefing(self):
        context = ConversationContext()
        res = workflow_orchestrator.execute_workflow("daily_briefing", {}, context)
        assert res["success"] is True
        assert "Executive Daily Briefing" in res["message"]
        assert "Inbox Overview" in res["message"]

# ==============================================================================
# STAGE 4: Multi-Turn Context & Pronoun Resolution
# ==============================================================================
class TestStage4ContextManagement:
    """Stage 4: Validating conversational memory across multi-turn user dialogues."""

    def test_s4_01_multi_turn_pronoun_reschedule(self):
        session_id = "stage4_session_01"

        # Turn 1: Retrieve meetings
        t1 = master_agent.process_message("What meetings do I have tomorrow?", session_id=session_id)
        assert "Agenda" in t1["response"]

        # Turn 2: Follow-up pronoun reference "Move it to 5 PM"
        t2 = master_agent.process_message("Move it to 5 PM", session_id=session_id)
        assert "Calendar Updated" in t2["response"] and "5:00 PM" in t2["response"]

        # Turn 3: Follow-up query about updated meeting
        t3 = master_agent.process_message("What meetings do I have tomorrow?", session_id=session_id)
        assert "5:00 PM" in t3["response"] or "17:00:00" in t3["response"]

# ==============================================================================
# STAGE 5: Safety Guardrails & Human Confirmation Lifecycle
# ==============================================================================
class TestStage5SafetyGuardrails:
    """Stage 5: Validating intercept, staging, rejection, and verified execution."""

    def test_s5_01_send_email_staged_and_rejected(self):
        session_id = "stage5_session_reject"
        initial_sent_count = len([e for e in sandbox_store.emails if "SENT" in e.get("labels", [])])

        # Step 1: Request sending an email
        res = master_agent.process_message("Send Ali an email about the project update", session_id=session_id)
        assert res["requires_confirmation"] is True
        conf_id = res["confirmation_id"]

        # Step 2: Reject the action
        reject_res = master_agent.handle_confirmation(session_id=session_id, confirmation_id=conf_id, approved=False)
        assert reject_res["success"] is True
        assert reject_res["approved"] is False
        assert "Action Cancelled" in reject_res["message"]

        # Verify no email was actually sent
        current_sent_count = len([e for e in sandbox_store.emails if "SENT" in e.get("labels", [])])
        assert current_sent_count == initial_sent_count

    def test_s5_02_delete_meeting_staged_and_approved(self):
        session_id = "stage5_session_approve"
        initial_event_count = len(sandbox_store.events)

        # Step 1: Request deleting a meeting
        res = master_agent.process_message("Cancel tomorrow's project meeting", session_id=session_id)
        assert res["requires_confirmation"] is True
        conf_id = res["confirmation_id"]

        # Step 2: Approve the action
        approve_res = master_agent.handle_confirmation(session_id=session_id, confirmation_id=conf_id, approved=True)
        assert approve_res["success"] is True
        assert approve_res["approved"] is True
        assert "Confirmed & Executed" in approve_res["message"]

        # Verify event was deleted from store
        assert len(sandbox_store.events) == initial_event_count - 1

# ==============================================================================
# STAGE 6: REST API Endpoint Contracts & Error Handling
# ==============================================================================
class TestStage6APIContracts:
    """Stage 6: Validating FastAPI HTTP contracts and status codes."""

    def test_s6_01_health_and_oauth_status(self):
        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        assert r_health.json()["status"] == "healthy"

        r_oauth = client.get("/api/oauth/status")
        assert r_oauth.status_code == 200
        assert "is_authenticated" in r_oauth.json()

    def test_s6_02_sandbox_reset_and_data_inspection(self):
        # Create extra draft
        client.post("/api/chat", json={"message": "Draft a reply to Sarah"})
        
        # Reset
        r_reset = client.post("/api/sandbox/reset")
        assert r_reset.status_code == 200

        # Inspect data
        r_data = client.get("/api/sandbox/data")
        assert r_data.status_code == 200
        assert len(r_data.json()["drafts"]) == 0
        assert len(r_data.json()["emails"]) == 4

    def test_s6_03_invalid_empty_chat_request(self):
        r_empty = client.post("/api/chat", json={"message": "   "})
        assert r_empty.status_code == 400
