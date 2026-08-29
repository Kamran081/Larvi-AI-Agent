import pytest
from datetime import datetime, timedelta
from app.agents.calendar_agent import calendar_agent
from app.core.state import ConversationContext
from app.services.sandbox_store import sandbox_store

@pytest.fixture(autouse=True)
def reset_store():
    sandbox_store.reset()

def test_get_events():
    context = ConversationContext()
    result = calendar_agent.execute_tool("get_events", {}, context)
    assert result["success"] is True
    assert result["count"] >= 1
    assert context.active_entities["last_event"] is not None

def test_check_availability():
    context = ConversationContext()
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    
    # Check free time (e.g. 08:00 AM)
    res_free = calendar_agent.execute_tool("check_availability", {
        "start_time": f"{tomorrow}T08:00:00",
        "end_time": f"{tomorrow}T09:00:00"
    }, context)
    assert res_free["success"] is True
    assert res_free["is_free"] is True

    # Check busy time (10:00 AM Daily Standup)
    res_busy = calendar_agent.execute_tool("check_availability", {
        "start_time": f"{tomorrow}T10:00:00",
        "end_time": f"{tomorrow}T10:30:00"
    }, context)
    assert res_busy["success"] is True
    assert res_busy["is_free"] is False
    assert len(res_busy["conflicts"]) >= 1

def test_create_event():
    context = ConversationContext()
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = calendar_agent.execute_tool("create_event", {
        "summary": "Product Strategy Review",
        "start_time": f"{tomorrow}T14:00:00",
        "end_time": f"{tomorrow}T15:00:00",
        "description": "Discuss quarterly targets",
        "location": "Room 101"
    }, context)
    assert result["success"] is True
    assert result["event"]["summary"] == "Product Strategy Review"
    assert context.active_entities["last_event"]["summary"] == "Product Strategy Review"

def test_update_event():
    context = ConversationContext()
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    result = calendar_agent.execute_tool("update_event", {
        "event_id": "cal_evt_001",
        "summary": "Updated Standup Title",
        "start_time": f"{tomorrow}T11:00:00",
        "end_time": f"{tomorrow}T11:30:00"
    }, context)
    assert result["success"] is True
    assert result["event"]["summary"] == "Updated Standup Title"

def test_delete_event_safety_guard():
    context = ConversationContext()
    result = calendar_agent.execute_tool("delete_event", {"event_id": "cal_evt_001"}, context)
    assert result.get("requires_confirmation") is True
    assert result.get("action_type") == "delete_event"
    assert context.pending_confirmation is not None
