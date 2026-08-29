# 🤖 Larvi — Autonomous Email & Calendar AI Agent

> **An intelligent multi-agent AI assistant capable of orchestrating Email (Gmail) and Calendar (Google Calendar) operations through natural language instructions, multi-step autonomous workflows, conversational context tracking, live Gmail synchronization, and safety guardrails.**

---

## 🌟 Executive Summary

**Larvi** is a production-grade autonomous AI agent system designed for real-world email and schedule orchestration. Rather than functioning as a simplistic single-prompt chatbot, Larvi acts as a **Master Controller** that understands user objectives, plans multi-step actions, delegates sub-tasks to specialized domain agents (**Email Agent** and **Calendar Agent**), executes real tool calls against Google APIs, maintains multi-turn entity context, and protects against unintended destructive actions via interactive human safety guardrails.

---

## 🏛️ Core Architecture

```
User (Natural Language Request)
           │
           ▼
┌─────────────────────────────────────────────────────────┐
│                   Larvi Master Agent                    │
│  • Intent Routing & Semantic Planning                   │
│  • Multi-Turn Conversational Memory & Entity Context    │
│  • Safety & Destructive Action Guardrails               │
└────────────┬───────────────────────────────┬────────────┘
             │                               │
             ▼                               ▼
┌─────────────────────────┐     ┌─────────────────────────┐
│       Email Agent       │     │     Calendar Agent      │
│ • search_emails         │     │ • get_events            │
│ • read_email            │     │ • search_events         │
│ • get_recent_emails     │     │ • check_availability    │
│ • create_draft          │     │ • create_event          │
│ • send_email            │     │ • update_event          │
│ • reply_email           │     │ • delete_event          │
└────────────┬────────────┘     └────────────┬────────────┘
             │                               │
             └───────────────┬───────────────┘
                             │
                             ▼
              ┌─────────────────────────────┐
              │    Unified Service Layer    │
              │  • Live Google OAuth 2.0    │
              │    (Gmail & Calendar API)   │
              │  • Sandbox Mock Store       │
              └──────────────┬──────────────┘
                             │
                             ▼
              ┌─────────────────────────────┐
              │ Results & Thought Traces    │
              └─────────────────────────────┘
```

### Key Components

1. **Larvi Master Agent**:
   - Central controller that analyzes incoming requests, classifies intent (`email`, `calendar`, `multi_agent_workflow`), resolves pronoun references (`"it"`, `"that meeting"`, `"him"`), and synthesizes transparent user responses.
2. **Email Agent**:
   - Specialized agent responsible for email search, reading message threads, summarization, entity extraction (e.g. meeting proposals inside email bodies), draft composition, and sending.
3. **Calendar Agent**:
   - Specialized agent for event scheduling, checking calendar free/busy availability, detecting conflicts, updating/rescheduling existing meetings, and finding open calendar slots.
4. **Multi-Agent Orchestrator**:
   - Executes cross-domain workflows where information extracted by the Email Agent is handed off to the Calendar Agent for verification and scheduling.
5. **Safety Guardrails**:
   - Intercepts destructive or high-impact actions (sending external emails, deleting emails, cancelling meetings) and presents an interactive confirmation modal before execution.
6. **Live Gmail API & Strict Mode Separation**:
   - **Live Account Mode**: Connects directly to Google's official Gmail API v1 and Google Calendar API via OAuth 2.0. Dynamically fetches real emails, formats timestamps, parses multipart MIME bodies, and checks `UNREAD` labels with zero mock data leakage.
   - **Sandbox Mode**: Preloaded with realistic test scenarios for instant offline testing and demonstration without credential hurdles.
7. **Interactive UI & Dedicated Pages**:
   - **Welcome Portal (`/`)**: Feature overview, quick session connect, and theme selector.
   - **Workspace (`/chat`)**: Multi-agent chat interface with live Mailbox inspector, Calendar agenda, collapsible Agent Thought Traces, quick action buttons, and full email reading modal.
   - **Adaptive Dual-Tone Theme**: Seamless switching between **Rose Light Theme** and **Cyber Dark Theme**.

---

## ⚡ Demonstrated Multi-Step Workflows

Larvi implements and demonstrates three advanced multi-agent collaborative workflows:

### 1. Workflow 1: Email-to-Calendar Meeting Scheduler
- **User Request**: *"Find the email from Ahmed about tomorrow's project meeting and add that meeting to my calendar."*
- **Execution Flow**:
  1. Master Agent analyzes intent and triggers `email_to_calendar_meeting` workflow.
  2. Email Agent calls `search_emails(sender='Ahmed', query='meeting')`.
  3. Email Agent reads the matching email body and extracts: `Sprint Planning`, `Date: Tomorrow`, `Time: 3:00 PM`.
  4. Master Agent hands extracted meeting details to Calendar Agent.
  5. Calendar Agent calls `check_availability()` to verify no conflicting events exist.
  6. Calendar Agent calls `create_event()` to place the event on the calendar.
  7. Master Agent outputs a structured confirmation with full event details.

### 2. Workflow 2: Smart Availability Check & Conflict Resolution Reply
- **User Request**: *"Check if Ali emailed me. Check my availability tomorrow and draft a polite reply."*
- **Execution Flow**:
  1. Email Agent retrieves Ali's latest email.
  2. Calendar Agent scans tomorrow's agenda and calculates the next available 1-hour free slot.
  3. Email Agent generates and saves an email draft offering the discovered free slot.
  4. Master Agent provides a preview of the draft stored in the mailbox.

### 3. Workflow 3: Daily Executive Briefing & Agenda Synchronizer
- **User Request**: *"Give me an executive briefing of my unread emails and today's meetings."*
- **Execution Flow**:
  1. Email Agent calls `get_recent_emails(unread_only=True)` and summarizes key action items.
  2. Calendar Agent calls `get_events()` for today's agenda.
  3. Master Agent synthesizes a unified briefing card highlighting pending tasks and meeting schedule.

---

## 🧠 Context Management & Follow-Up Resolution

Larvi maintains conversational entity memory across turns:
- **Turn 1**:
  - *User*: *"What meetings do I have tomorrow?"*
  - *Larvi*: *"Found: Team Daily Standup at 10:00 AM."* (Stores Standup event in active context)
- **Turn 2**:
  - *User*: *"Move it to 5 PM"*
  - *Larvi*: Resolves `"it"` $\rightarrow$ `Team Daily Standup`, extracts `17:00:00`, and invokes `update_event`.

---

## 🛡️ Safety & Confirmation Layer

Larvi ensures that non-reversible or sensitive actions require explicit human authorization:
- When a command like `"Cancel tomorrow's project meeting"` or `"Send Ali an email with the final report"` is issued, Larvi stages the action in a pending state and renders an interactive **Approve & Execute** / **Reject** prompt in the UI.
- The action is executed **only after** explicit user confirmation.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+ installed.

### 2. Installation
```powershell
# Clone or navigate to the project directory
cd "larvi new agent"

# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Running the Application
```powershell
python run.py
```
Open your browser at **`http://localhost:8000`** to view the Welcome Screen or visit **`http://localhost:8000/chat`** to jump straight to the agent workspace.

---

## 🔑 Connecting Real Google Account (OAuth 2.0)

Larvi operates smoothly out-of-the-box in **Sandbox Mode**. When you want to synchronize your real Gmail inbox and Google Calendar:

### 1. Google Cloud Console Setup (One-time)
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a project and enable:
   - **Gmail API**
   - **Google Calendar API**
3. Configure the **OAuth Consent Screen**:
   - User Type: **External** (Testing)
   - Add your Gmail address under **Test users**.
4. Create **OAuth Client ID**:
   - Application type: **Web application**
   - Authorized redirect URI: `http://localhost:8000/api/auth/google/callback`
5. Download the `credentials.json` file (or copy Client ID & Secret).

### 2. Connect in Larvi (1-Click UI Setup)
1. In the Larvi workspace, click **Google Auth** in the top navigation bar.
2. Click **"Configure Google OAuth Credentials"**:
   - Click **"Choose credentials.json"** to upload your downloaded file directly through the UI, **OR** paste your Client ID & Secret.
3. Click **"Sign In with Google (OAuth 2.0)"**.
4. Authorize access on Google's consent screen.
5. Google will redirect back to Larvi &rarr; your **real Gmail emails** and **Google Calendar agenda** will instantly load into your Mailbox!

---

## 🧪 Comprehensive Multi-Stage Testing

Larvi features an end-to-end multi-stage verification suite covering all layers of the architecture:

### Run Full Test Suite
```powershell
.venv\Scripts\pytest tests/ -v
```

### Run Detailed Multi-Stage Runner
```powershell
.venv\Scripts\python tests/multi_stage_runner.py
```

```
======================================================================
[*] LARVI MULTI-STAGE COMPREHENSIVE TEST SUITE
======================================================================
Stage 1: Tool Level Testing                | 7 Tool Functions               | PASSED
Stage 2: Agent NLP & Autonomous Decisions  | Entity Extraction & Free Slots | PASSED
Stage 3: Multi-Agent Workflows             | 3 Collaborative Workflows      | PASSED
Stage 4: Context Management                | 3-Turn Pronoun Resolution      | PASSED
Stage 5: Safety Guardrails                 | Staging, Rejection & Approval  | PASSED
Stage 6: REST API Endpoints                | FastAPI Routes & Contracts     | PASSED
--------------------------------------------------------------------------------------
[SUMMARY] ALL 6 STAGES PASSED (38/38 tests passing in <1s)!
```

---

## 📁 Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI server, routing & OAuth callbacks
│   ├── config.py                   # Configuration & environment settings
│   ├── core/
│   │   ├── llm.py                  # LLM integration (Gemini / OpenAI / Offline parser)
│   │   ├── state.py                # Multi-turn conversation state & context resolution
│   │   └── guardrails.py           # Safety interception & staged confirmations
│   ├── agents/
│   │   ├── master_agent.py         # Larvi Master orchestrator & intent planner
│   │   ├── email_agent.py          # Specialized Email Agent
│   │   └── calendar_agent.py       # Specialized Calendar Agent
│   ├── tools/
│   │   ├── email_tools.py          # Email tool definitions & schemas
│   │   └── calendar_tools.py       # Calendar tool definitions & schemas
│   ├── services/
│   │   ├── google_auth.py          # Google OAuth 2.0 manager & token storage
│   │   ├── gmail_service.py        # Live Gmail API client & MIME body parser
│   │   ├── calendar_service.py     # Live Google Calendar API client
│   │   └── sandbox_store.py        # Realistic sandbox mock database
│   ├── workflows/
│   │   ├── orchestrator.py         # Multi-agent workflow execution engine
│   │   └── workflow_definitions.py # Declarative workflow specs
│   └── static/
│       ├── welcome.html            # Landing / Welcome Portal
│       ├── chat.html               # Dedicated Multi-Agent Workspace UI
│       ├── index.html              # Unified Dashboard entrypoint
│       ├── css/style.css           # Rose & Dark theme styles & glassmorphism
│       └── js/app.js               # Reactive client logic, inspector & auth modal
├── tests/
│   ├── multi_stage_runner.py       # Multi-stage automated verification runner
│   ├── test_multi_stage.py         # 6-stage in-depth test suite
│   ├── test_email_agent.py         # Email Agent unit tests
│   ├── test_calendar_agent.py      # Calendar Agent unit tests
│   ├── test_multi_agent_workflow.py# Multi-agent collaborative workflow tests
│   ├── test_context_management.py  # Context memory & pronoun resolution tests
│   └── test_api_endpoints.py       # FastAPI endpoint tests
├── .env.example                    # Sample environment configuration
├── requirements.txt                # Python dependencies
├── run.py                          # Application entrypoint
└── README.md                       # Comprehensive documentation
```
