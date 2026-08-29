import pytest
from app.agents.email_agent import email_agent
from app.core.state import ConversationContext
from app.services.sandbox_store import sandbox_store

@pytest.fixture(autouse=True)
def reset_store():
    sandbox_store.reset()

def test_search_emails_by_sender():
    context = ConversationContext()
    result = email_agent.execute_tool("search_emails", {"sender": "Ahmed"}, context)
    assert result["success"] is True
    assert result["count"] >= 1
    assert any("Ahmed" in e.get("from_name", "") for e in result["emails"])
    # Context should be updated
    assert context.active_entities["last_email"] is not None
    assert context.active_entities["last_person"]["name"] == "Ahmed Khan"

def test_search_emails_by_query():
    context = ConversationContext()
    result = email_agent.execute_tool("search_emails", {"query": "Sprint Planning"}, context)
    assert result["success"] is True
    assert result["count"] >= 1
    assert "Sprint Planning" in result["emails"][0]["subject"]

def test_read_email_by_id():
    context = ConversationContext()
    result = email_agent.execute_tool("read_email", {"email_id": "email_msg_001"}, context)
    assert result["success"] is True
    assert result["email"]["id"] == "email_msg_001"
    assert "Ahmed" in result["email"]["from_name"]

def test_create_draft():
    context = ConversationContext()
    result = email_agent.execute_tool("create_draft", {
        "to": "test@partner.com",
        "subject": "Follow up",
        "body": "Let's sync next week."
    }, context)
    assert result["success"] is True
    assert result["draft"]["to"] == "test@partner.com"
    assert len(sandbox_store.drafts) >= 1

def test_send_email_safety_guard():
    context = ConversationContext()
    # Sending email triggers safety guardrail
    result = email_agent.execute_tool("send_email", {
        "to": "test@partner.com",
        "subject": "Important update",
        "body": "Here is the critical information."
    }, context)
    assert result.get("requires_confirmation") is True
    assert result.get("action_type") == "send_email"
    assert context.pending_confirmation is not None
