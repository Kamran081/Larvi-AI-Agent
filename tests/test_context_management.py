import pytest
from app.agents.master_agent import master_agent
from app.core.state import session_manager
from app.services.sandbox_store import sandbox_store

@pytest.fixture(autouse=True)
def reset_store():
    sandbox_store.reset()

def test_contextual_follow_up_reschedule():
    """
    Test turn 1: "Find my meeting with Ali tomorrow" / "What meetings do I have tomorrow?"
    Test turn 2: "Move it to 5 PM" -> correctly targets the previous meeting ID from active context.
    """
    session_id = "test_context_session"

    # Turn 1: Ask about meetings
    res1 = master_agent.process_message("What meetings do I have tomorrow?", session_id=session_id)
    assert res1.get("response") is not None
    ctx = session_manager.get_or_create(session_id)
    assert ctx.active_entities.get("last_event") is not None
    target_event_id = ctx.active_entities["last_event"]["id"]

    # Turn 2: Follow-up instruction using pronoun "it"
    res2 = master_agent.process_message("Move it to 5 PM", session_id=session_id)
    assert res2.get("response") is not None
    assert "Event Updated/Scheduled" in res2["response"] or "Confirmed" in res2["response"]

    # Verify event time was updated
    updated_evt = sandbox_store.get_event_by_id(target_event_id)
    assert updated_evt is not None
    assert "17:00:00" in updated_evt["start"]

def test_safety_confirmation_lifecycle():
    """
    Test that a destructive action (e.g. deleting meeting or sending email) stages confirmation,
    and then executes upon explicit approval.
    """
    session_id = "test_safety_session"

    # User requests deleting a meeting
    res = master_agent.process_message("Cancel tomorrow's project meeting", session_id=session_id)
    assert res.get("requires_confirmation") is True
    conf_id = res.get("confirmation_id")
    assert conf_id is not None

    # Approve the action
    approval_res = master_agent.handle_confirmation(session_id=session_id, confirmation_id=conf_id, approved=True)
    assert approval_res["success"] is True
    assert approval_res["approved"] is True
    assert "Confirmed & Executed" in approval_res["message"]
