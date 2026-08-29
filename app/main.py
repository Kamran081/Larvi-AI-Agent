import os
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List

from app.config import settings
from app.agents.master_agent import master_agent
from app.services.google_auth import google_auth_service
from app.services.sandbox_store import sandbox_store
from app.core.state import session_manager
from app.core.llm import llm_client

app = FastAPI(
    title="Larvi — Autonomous Email & Calendar AI Agent",
    version="1.0.0",
    description="Autonomous AI Agent coordinating specialized Email and Calendar agents via Google APIs & multi-agent workflows."
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files directory
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
(STATIC_DIR / "css").mkdir(parents=True, exist_ok=True)
(STATIC_DIR / "js").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Request Models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ConfirmationRequest(BaseModel):
    session_id: str
    confirmation_id: str
    approved: bool

class UserConnectRequest(BaseModel):
    email: str

# ------------------------------------------------------------------------------
# Page Navigation Routes
# ------------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
@app.get("/welcome", response_class=HTMLResponse)
async def serve_welcome_page():
    """Serves the dedicated Welcome / Landing Screen."""
    welcome_path = STATIC_DIR / "welcome.html"
    if welcome_path.exists():
        with open(welcome_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    # Fallback to index if welcome.html missing
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Larvi Agent</h1><p><a href='/chat'>Enter Workspace</a></p>")

@app.get("/chat", response_class=HTMLResponse)
@app.get("/app", response_class=HTMLResponse)
async def serve_chat_page():
    """Serves the dedicated Chat Workspace & Inspector Dashboard."""
    chat_path = STATIC_DIR / "chat.html"
    if chat_path.exists():
        with open(chat_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Chat Workspace Loading...</h1>")

# ------------------------------------------------------------------------------
# API Endpoints
# ------------------------------------------------------------------------------
@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    """
    Main conversational agent endpoint.
    Processes user natural language request through Larvi Master Agent.
    """
    if not req.message or not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    result = master_agent.process_message(req.message.strip(), session_id=req.session_id)
    return result

@app.post("/api/confirm")
async def confirmation_endpoint(req: ConfirmationRequest):
    """
    Handles user confirmation for staged high-risk / destructive actions.
    """
    result = master_agent.handle_confirmation(
        session_id=req.session_id,
        confirmation_id=req.confirmation_id,
        approved=req.approved
    )
    return result

@app.get("/api/oauth/status")
async def oauth_status():
    """
    Returns Google Authentication & Integration status.
    """
    return google_auth_service.get_auth_status()

class SaveCredentialsRequest(BaseModel):
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    credentials_json: Optional[str] = None

@app.get("/api/oauth/login")
async def oauth_login():
    """
    Initiates Google OAuth 2.0 flow.
    """
    auth_url = google_auth_service.get_authorization_url()
    has_creds = bool(auth_url and auth_url.startswith("http"))
    return {
        "has_credentials": has_creds,
        "auth_url": auth_url or "/chat?oauth_modal=true"
    }

@app.post("/api/oauth/save-credentials")
async def save_client_credentials_endpoint(req: SaveCredentialsRequest):
    """
    Saves Google OAuth 2.0 Client credentials (JSON file content or ID + Secret)
    and returns generated Google authorization URL.
    """
    success = False
    if req.credentials_json:
        success = google_auth_service.save_credentials_file_content(req.credentials_json)
    elif req.client_id and req.client_secret:
        success = google_auth_service.save_client_credentials(req.client_id, req.client_secret)

    if not success:
        raise HTTPException(status_code=400, detail="Invalid Google OAuth credentials. Please verify your Client ID and Client Secret.")

    auth_url = google_auth_service.get_authorization_url()
    return {
        "success": True,
        "message": "Google OAuth credentials configured successfully!",
        "auth_url": auth_url
    }

@app.post("/api/oauth/connect")
@app.post("/api/oauth/demo-connect")
async def connect_email_account(req: UserConnectRequest):
    """
    Connect any user-specified Gmail or Workspace address for live agent interactions.
    """
    if not req.email or "@" not in req.email:
        raise HTTPException(status_code=400, detail="Please provide a valid email address.")
    res = google_auth_service.connect_user_email(email=req.email)
    return res

@app.post("/api/oauth/disconnect")
async def oauth_disconnect():
    """
    Disconnect Google account and switch back to Sandbox mode.
    """
    google_auth_service.disconnect()
    return {"success": True, "message": "Google account disconnected. Switched to Sandbox mode."}

@app.get("/api/auth/google/callback")
async def oauth_callback(code: Optional[str] = Query(None), error: Optional[str] = Query(None)):
    """
    Handles redirect callback from Google OAuth 2.0.
    """
    if error:
        return HTMLResponse(content=f"<h3>Authentication Failed</h3><p>{error}</p><a href='/chat'>Return to Larvi</a>")
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")

    success = google_auth_service.exchange_code_for_token(code)
    if success:
        return HTMLResponse(content="""
        <html>
            <body style="font-family:system-ui,sans-serif; text-align:center; padding:50px; background:#0f172a; color:#f8fafc;">
                <h2 style="color:#10b981;">✅ Google Account Successfully Connected!</h2>
                <p>Gmail and Google Calendar APIs are now active for Larvi.</p>
                <a href="/chat" style="display:inline-block; margin-top:20px; padding:10px 20px; background:#db2777; color:white; text-decoration:none; border-radius:12px; font-weight:bold;">Launch Workspace</a>
            </body>
        </html>
        """)
    return HTMLResponse(content="<h3>Token exchange failed</h3><a href='/chat'>Return</a>")

from app.services.gmail_service import gmail_service
from app.services.calendar_service import calendar_service

@app.get("/api/mailbox/emails")
@app.get("/api/mailbox/refresh")
async def get_mailbox_emails(unread_only: bool = False, max_results: int = 20):
    """
    Fetches real emails from Gmail API if Google account is connected,
    or returns sandbox mock emails if in Sandbox mode.
    """
    return gmail_service.get_mailbox_emails(max_results=max_results, unread_only=unread_only)

@app.get("/api/mailbox/email/{email_id}")
async def get_mailbox_email_detail(email_id: str):
    """
    Fetches full content, body, and headers of a specific email for viewing.
    """
    email = gmail_service.get_email_by_id(email_id)
    if email:
        return {"success": True, "email": email}
    return {"success": False, "error": f"Email with ID '{email_id}' could not be retrieved."}

@app.get("/api/calendar/events")
@app.get("/api/calendar/refresh")
async def get_calendar_events_endpoint(date: Optional[str] = None, max_results: int = 20):
    """
    Fetches real events from Google Calendar API if Google account is connected,
    or returns sandbox mock events if in Sandbox mode.
    """
    return calendar_service.get_calendar_events(date_str=date, max_results=max_results)

@app.get("/api/sandbox/data")
async def get_sandbox_data():
    """
    Returns live state of mailbox and calendar data for UI inspection.
    Dynamically routes to real Gmail/Calendar if authenticated, or sandbox store if in mock mode.
    """
    mailbox_res = gmail_service.get_mailbox_emails()
    calendar_res = calendar_service.get_calendar_events()

    return {
        "mode": mailbox_res.get("mode", "sandbox"),
        "user_email": mailbox_res.get("user_email", "Sandbox Mode (Mock Data)"),
        "emails": mailbox_res.get("emails", []),
        "events": calendar_res.get("events", []),
        "drafts": sandbox_store.drafts,
        "error": mailbox_res.get("error") or calendar_res.get("error")
    }

@app.post("/api/sandbox/reset")
async def reset_sandbox():
    """
    Resets sandbox database to seed state.
    """
    sandbox_store.reset()
    return {"success": True, "message": "Sandbox store reset to default seed state."}

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "Larvi Autonomous AI Agent",
        "mode": settings.LARVI_MODE,
        "llm_live": llm_client.is_live_llm_available()
    }
