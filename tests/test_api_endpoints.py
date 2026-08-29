import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.sandbox_store import sandbox_store

client = TestClient(app)

@pytest.fixture(autouse=True)
def reset_store():
    sandbox_store.reset()

def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "Larvi Autonomous AI Agent"

def test_oauth_status_endpoint():
    response = client.get("/api/oauth/status")
    assert response.status_code == 200
    data = response.json()
    assert "is_authenticated" in data
    assert "scopes" in data

def test_sandbox_data_endpoint():
    response = client.get("/api/sandbox/data")
    assert response.status_code == 200
    data = response.json()
    assert "emails" in data
    assert "events" in data
    assert len(data["emails"]) >= 1

def test_chat_endpoint_simple():
    response = client.post("/api/chat", json={"message": "Show me my latest emails"})
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "traces" in data

def test_chat_endpoint_workflow():
    response = client.post("/api/chat", json={
        "message": "Find the email from Ahmed about the project meeting and add that meeting to my calendar."
    })
    assert response.status_code == 200
    data = response.json()
    assert "Meeting Successfully Scheduled" in data["response"]
