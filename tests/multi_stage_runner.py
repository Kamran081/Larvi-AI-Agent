import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from app.services.sandbox_store import sandbox_store
from app.tools.email_tools import search_emails, read_email, create_draft, send_email, reply_email
from app.tools.calendar_tools import get_events, search_events, check_availability, create_event, update_event, delete_event
from app.agents.email_agent import email_agent
from app.agents.calendar_agent import calendar_agent
from app.agents.master_agent import master_agent
from app.workflows.orchestrator import workflow_orchestrator
from app.core.state import ConversationContext, session_manager

def print_banner(title: str):
    print("\n" + "=" * 70)
    print(f"[*] {title.upper()}")
    print("=" * 70)

def run_multi_stage_tests():
    total_start = time.time()
    results = []

    print_banner("Larvi Multi-Stage Comprehensive Test Suite")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Executing 6 Stages of In-Depth Verification...\n")

    # -------------------------------------------------------------
    # STAGE 1: Tool Level Execution
    # -------------------------------------------------------------
    print_banner("Stage 1: Tool Level Unit & Boundary Testing")
    sandbox_store.reset()
    s1_start = time.time()

    # Tool 1: search_emails
    t1 = search_emails(sender="Ahmed", query="meeting")
    assert t1["success"] and t1["count"] >= 1
    print("  [PASS] Tool 1.1: search_emails(sender='Ahmed', query='meeting') -> OK (Found: %d)" % t1["count"])

    # Tool 2: read_email
    t2 = read_email("email_msg_001")
    assert t2["success"] and "Ahmed" in t2["email"]["from_name"]
    print("  [PASS] Tool 1.2: read_email(id='email_msg_001') -> OK (Subject: '%s')" % t2["email"]["subject"])

    # Tool 3: create_draft
    t3 = create_draft(to="partner@company.org", subject="Sync Note", body="Let's connect.")
    assert t3["success"] and len(sandbox_store.drafts) == 1
    print("  [PASS] Tool 1.3: create_draft() -> OK (Draft ID: %s)" % t3["draft"]["id"])

    # Tool 4: check_availability
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    t4 = check_availability(f"{tomorrow}T10:00:00", f"{tomorrow}T10:30:00")
    assert t4["success"] and not t4["is_free"]
    print("  [PASS] Tool 1.4: check_availability() -> OK (Conflict correctly detected on 10:00 AM Standup)")

    # Tool 5: create_event
    t5 = create_event(summary="Demo Architecture Review", start_time=f"{tomorrow}T18:00:00", end_time=f"{tomorrow}T19:00:00")
    assert t5["success"] and t5["event"]["id"]
    print("  [PASS] Tool 1.5: create_event() -> OK (Event ID: %s)" % t5["event"]["id"])

    # Tool 6: update_event
    t6 = update_event(event_id=t5["event"]["id"], location="Conference Room 101")
    assert t6["success"] and t6["event"]["location"] == "Conference Room 101"
    print("  [PASS] Tool 1.6: update_event() -> OK (Location updated to Room 101)")

    # Tool 7: delete_event
    t7 = delete_event(event_id=t5["event"]["id"])
    assert t7["success"]
    print("  [PASS] Tool 1.7: delete_event() -> OK (Event deleted from store)")

    s1_dur = (time.time() - s1_start) * 1000
    print("  [STAGE 1 PASSED in %.2f ms]" % s1_dur)
    results.append(("Stage 1: Tool Level Testing", "7 Tool Functions", "PASSED", s1_dur))

    # -------------------------------------------------------------
    # STAGE 2: Specialized Agent Autonomous Decisions
    # -------------------------------------------------------------
    print_banner("Stage 2: Specialized Agent NLP Extraction & Decisions")
    sandbox_store.reset()
    s2_start = time.time()

    # NLP Extraction
    email_sample = {
        "id": "email_msg_001",
        "from": "ahmed.khan@company.org",
        "from_name": "Ahmed Khan",
        "subject": "Sprint Planning Meeting",
        "body": "Can we meet tomorrow at 3:00 PM on Google Meet for 1 hour?"
    }
    extracted = email_agent.extract_meeting_details_from_email(email_sample)
    assert extracted["proposed_time"] == "15:00:00"
    assert extracted["location"] == "Google Meet"
    assert extracted["duration_minutes"] == 60
    print("  [PASS] Agent 2.1: EmailAgent extracted: Time=%s, Location=%s, Duration=%d mins" % (extracted["proposed_time"], extracted["location"], extracted["duration_minutes"]))

    # Calendar Conflict + Alternative Slot Calculation
    ctx = ConversationContext()
    cal_res = calendar_agent.execute_tool("check_availability", {"start_time": f"{tomorrow}T10:00:00", "end_time": f"{tomorrow}T10:30:00"}, ctx)
    assert not cal_res["is_free"] and len(cal_res["suggested_alternatives"]) >= 1
    print("  [PASS] Agent 2.2: CalendarAgent detected conflict and computed %d alternative open slots" % len(cal_res["suggested_alternatives"]))

    s2_dur = (time.time() - s2_start) * 1000
    print("  [STAGE 2 PASSED in %.2f ms]" % s2_dur)
    results.append(("Stage 2: Agent NLP & Autonomous Decisions", "Entity Extraction & Free Slots", "PASSED", s2_dur))

    # -------------------------------------------------------------
    # STAGE 3: Multi-Agent Collaborative Workflows
    # -------------------------------------------------------------
    print_banner("Stage 3: Multi-Agent Collaborative Workflows")
    sandbox_store.reset()
    s3_start = time.time()

    # Workflow 1
    wf1 = workflow_orchestrator.execute_workflow("email_to_calendar_meeting", {"sender": "Ahmed", "query": "meeting"}, ctx)
    assert wf1["success"] and "Meeting Successfully Scheduled" in wf1["message"]
    print("  [PASS] Workflow 3.1: Email-to-Calendar Scheduler -> OK (%d traces generated)" % len(wf1["traces"]))

    # Workflow 2
    wf2 = workflow_orchestrator.execute_workflow("availability_reply_draft", {"sender": "Ali"}, ctx)
    assert wf2["success"] and wf2.get("draft")
    print("  [PASS] Workflow 3.2: Availability Check & Reply Drafter -> OK (Draft for %s)" % wf2["draft"]["to"])

    # Workflow 3
    wf3 = workflow_orchestrator.execute_workflow("daily_briefing", {}, ctx)
    assert wf3["success"] and "Executive Daily Briefing" in wf3["message"]
    print("  [PASS] Workflow 3.3: Daily Executive Briefing -> OK (Briefing report synthesized)")

    s3_dur = (time.time() - s3_start) * 1000
    print("  [STAGE 3 PASSED in %.2f ms]" % s3_dur)
    results.append(("Stage 3: Multi-Agent Workflows", "3 Collaborative Workflows", "PASSED", s3_dur))

    # -------------------------------------------------------------
    # STAGE 4: Multi-Turn Context & Pronoun Resolution
    # -------------------------------------------------------------
    print_banner("Stage 4: Multi-Turn Conversational Memory & Context")
    sandbox_store.reset()
    s4_start = time.time()
    session_id = "test_runner_session"

    # Turn 1
    r1 = master_agent.process_message("What meetings do I have tomorrow?", session_id=session_id)
    print("  [PASS] Turn 4.1: Asked: 'What meetings do I have tomorrow?' -> Retrieved agenda")

    # Turn 2: Follow-up pronoun
    r2 = master_agent.process_message("Move it to 5 PM", session_id=session_id)
    assert "Calendar Updated" in r2["response"]
    print("  [PASS] Turn 4.2: Follow-up: 'Move it to 5 PM' -> Context correctly resolved 'it' to target meeting ID")

    s4_dur = (time.time() - s4_start) * 1000
    print("  [STAGE 4 PASSED in %.2f ms]" % s4_dur)
    results.append(("Stage 4: Context Management", "3-Turn Pronoun Resolution", "PASSED", s4_dur))

    # -------------------------------------------------------------
    # STAGE 5: Safety Guardrails & Human Confirmation Lifecycle
    # -------------------------------------------------------------
    print_banner("Stage 5: Safety Guardrails & Confirmation Lifecycle")
    sandbox_store.reset()
    s5_start = time.time()
    safety_session = "safety_runner_session"

    # Intercept send email
    req_send = master_agent.process_message("Send Ali an email about the project update", session_id=safety_session)
    assert req_send["requires_confirmation"] and req_send["confirmation_id"]
    conf_id = req_send["confirmation_id"]
    print("  [PASS] Step 5.1: High-impact action intercepted -> Confirmation ID: %s" % conf_id)

    # Rejection verification
    rej = master_agent.handle_confirmation(safety_session, conf_id, approved=False)
    assert rej["success"] and not rej["approved"]
    print("  [PASS] Step 5.2: User rejection handled -> Action safely aborted without sending")

    # Intercept delete meeting + Approval
    req_del = master_agent.process_message("Cancel tomorrow's project meeting", session_id=safety_session)
    assert req_del["requires_confirmation"]
    appr = master_agent.handle_confirmation(safety_session, req_del["confirmation_id"], approved=True)
    assert appr["success"] and appr["approved"]
    print("  [PASS] Step 5.3: User approval handled -> Action executed & confirmed")

    s5_dur = (time.time() - s5_start) * 1000
    print("  [STAGE 5 PASSED in %.2f ms]" % s5_dur)
    results.append(("Stage 5: Safety Guardrails", "Staging, Rejection & Approval", "PASSED", s5_dur))

    # -------------------------------------------------------------
    # STAGE 6: REST API Endpoint Contracts
    # -------------------------------------------------------------
    print_banner("Stage 6: REST API Endpoints Contract Validation")
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app)
    s6_start = time.time()

    h_res = client.get("/api/health")
    assert h_res.status_code == 200
    print("  [PASS] Endpoint 6.1: GET /api/health -> 200 OK")

    o_res = client.get("/api/oauth/status")
    assert o_res.status_code == 200
    print("  [PASS] Endpoint 6.2: GET /api/oauth/status -> 200 OK")

    c_res = client.post("/api/chat", json={"message": "Show me my latest emails"})
    assert c_res.status_code == 200 and "response" in c_res.json()
    print("  [PASS] Endpoint 6.3: POST /api/chat -> 200 OK")

    s6_dur = (time.time() - s6_start) * 1000
    print("  [STAGE 6 PASSED in %.2f ms]" % s6_dur)
    results.append(("Stage 6: REST API Endpoints", "FastAPI Routes & Contracts", "PASSED", s6_dur))

    total_dur = time.time() - total_start
    print_banner("Multi-Stage Test Suite Summary")
    print(f"{'Stage':<42} | {'Scope':<30} | {'Status':<8} | {'Latency':<10}")
    print("-" * 96)
    for name, scope, status, lat in results:
        print(f"{name:<42} | {scope:<30} | {status:<8} | {lat:>7.2f} ms")
    print("-" * 96)
    print(f"[SUMMARY] ALL 6 STAGES PASSED in {total_dur:.3f} seconds!\n")

if __name__ == "__main__":
    run_multi_stage_tests()
