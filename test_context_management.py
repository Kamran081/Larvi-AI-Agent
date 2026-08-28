from typing import Dict, Any, List, Optional

from app.services.gmail_service import gmail_service


# ============================================================
# SEARCH EMAILS
# ============================================================

def search_emails(
    query: str = "",
    sender: str = "",
    subject: str = "",
    unread_only: bool = False,
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Search for emails matching given criteria.
    """

    try:
        emails = gmail_service.search_emails(
            query=query,
            sender=sender,
            subject=subject,
            unread_only=unread_only,
            max_results=max_results
        )

        return {
            "success": True,
            "count": len(emails),
            "emails": emails,
            "query_used": {
                "query": query,
                "sender": sender,
                "subject": subject,
                "unread_only": unread_only
            }
        }

    except Exception as e:
        return {
            "success": False,
            "count": 0,
            "emails": [],
            "error": str(e)
        }


# ============================================================
# READ EMAIL
# ============================================================

def read_email(
    email_id: str
) -> Dict[str, Any]:
    """
    Retrieve full content and headers of a specific email.
    """

    if not email_id:
        return {
            "success": False,
            "error": "Email ID is required."
        }

    try:
        email = gmail_service.get_email_by_id(email_id)

        if email:
            return {
                "success": True,
                "email": email
            }

        return {
            "success": False,
            "error": f"Email with ID '{email_id}' not found."
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# GET RECENT EMAILS
# ============================================================

def get_recent_emails(
    max_results: int = 5,
    unread_only: bool = False
) -> Dict[str, Any]:
    """
    Get the most recent emails from the user's inbox.
    """

    try:
        emails = gmail_service.search_emails(
            unread_only=unread_only,
            max_results=max_results
        )

        return {
            "success": True,
            "count": len(emails),
            "emails": emails,
            "unread_only": unread_only
        }

    except Exception as e:
        return {
            "success": False,
            "count": 0,
            "emails": [],
            "error": str(e)
        }


# ============================================================
# LIST EMAILS
# ============================================================

def list_emails(
    max_results: int = 10,
    unread_only: bool = False
) -> Dict[str, Any]:
    """
    List recent emails from the user's Gmail inbox.

    This is an alias-style tool for requests such as:
    - Show my emails
    - List my emails
    - Check my inbox
    - Show recent emails
    - Show unread emails
    """

    try:
        emails = gmail_service.search_emails(
            unread_only=unread_only,
            max_results=max_results
        )

        return {
            "success": True,
            "count": len(emails),
            "emails": emails,
            "unread_only": unread_only
        }

    except Exception as e:
        return {
            "success": False,
            "count": 0,
            "emails": [],
            "error": str(e)
        }


# ============================================================
# CREATE DRAFT
# ============================================================

def create_draft(
    to: str,
    subject: str,
    body: str,
    thread_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a new email draft without sending it.
    """

    if not to:
        return {
            "success": False,
            "error": "Recipient email address is required."
        }

    if not subject:
        return {
            "success": False,
            "error": "Email subject is required."
        }

    if not body:
        return {
            "success": False,
            "error": "Email body is required."
        }

    try:
        draft = gmail_service.create_draft(
            to=to,
            subject=subject,
            body=body,
            thread_id=thread_id
        )

        if isinstance(draft, dict) and draft.get("success") is False:
            return {
                "success": False,
                "error": draft.get(
                    "error",
                    "Failed to create email draft."
                )
            }

        return {
            "success": True,
            "draft": draft,
            "message": (
                f"Draft created for {to} "
                f"with subject '{subject}'."
            )
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# SEND EMAIL
# ============================================================

def send_email(
    to: str,
    subject: str,
    body: str,
    thread_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Send an email to a recipient.

    Actual sending should be protected by the SafetyGuard
    before this function is executed.
    """

    if not to:
        return {
            "success": False,
            "error": "Recipient email address is required."
        }

    if not subject:
        return {
            "success": False,
            "error": "Email subject is required."
        }

    if not body:
        return {
            "success": False,
            "error": "Email body is required."
        }

    try:
        sent = gmail_service.send_email(
            to=to,
            subject=subject,
            body=body,
            thread_id=thread_id
        )

        # Gmail service returned an explicit failure
        if isinstance(sent, dict) and sent.get("success") is False:
            return {
                "success": False,
                "error": sent.get(
                    "error",
                    "Failed to send email."
                )
            }

        return {
            "success": True,
            "sent": sent,
            "message": f"Email successfully sent to {to}."
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# REPLY EMAIL
# ============================================================

def reply_email(
    email_id: str,
    body: str
) -> Dict[str, Any]:
    """
    Send a reply to an existing email thread.
    """

    if not email_id:
        return {
            "success": False,
            "error": "Email ID is required."
        }

    if not body:
        return {
            "success": False,
            "error": "Reply body is required."
        }

    try:
        original = gmail_service.get_email_by_id(email_id)

        if not original:
            return {
                "success": False,
                "error": (
                    f"Email with ID '{email_id}' "
                    "not found."
                )
            }

        recipient = original.get("from")

        if not recipient:
            return {
                "success": False,
                "error": (
                    "Could not determine the original "
                    "sender's email address."
                )
            }

        orig_subject = original.get(
            "subject",
            "(No Subject)"
        )

        subject = (
            orig_subject
            if orig_subject.lower().startswith("re:")
            else f"Re: {orig_subject}"
        )

        thread_id = original.get(
            "thread_id",
            original.get("id")
        )

        sent = gmail_service.send_email(
            to=recipient,
            subject=subject,
            body=body,
            thread_id=thread_id
        )

        if isinstance(sent, dict) and sent.get("success") is False:
            return {
                "success": False,
                "error": sent.get(
                    "error",
                    "Failed to send reply."
                )
            }

        return {
            "success": True,
            "sent": sent,
            "message": (
                f"Reply successfully sent to "
                f"{recipient}."
            )
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# EMAIL TOOL DEFINITIONS
# ============================================================

EMAIL_TOOL_DEFINITIONS = [

    # --------------------------------------------------------
    # SEARCH EMAILS
    # --------------------------------------------------------

    {
        "name": "search_emails",

        "description": (
            "Search the user's Gmail inbox for emails "
            "matching a keyword, sender, subject, or "
            "unread status."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "query": {
                    "type": "string",
                    "description": (
                        "Keyword to search across "
                        "email content and subjects."
                    )
                },

                "sender": {
                    "type": "string",
                    "description": (
                        "Sender name or email address. "
                        "Example: Ahmed or "
                        "ahmed@company.org."
                    )
                },

                "subject": {
                    "type": "string",
                    "description": (
                        "Text to search within "
                        "the email subject."
                    )
                },

                "unread_only": {
                    "type": "boolean",
                    "description": (
                        "Set true to return only "
                        "unread emails."
                    )
                },

                "max_results": {
                    "type": "integer",
                    "description": (
                        "Maximum number of emails "
                        "to return. Default is 10."
                    )
                }
            }
        }
    },

    # --------------------------------------------------------
    # READ EMAIL
    # --------------------------------------------------------

    {
        "name": "read_email",

        "description": (
            "Read the full body, headers, and metadata "
            "of a specific email using its Gmail message ID."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "email_id": {
                    "type": "string",
                    "description": (
                        "Unique Gmail message ID."
                    )
                }
            },

            "required": [
                "email_id"
            ]
        }
    },

    # --------------------------------------------------------
    # GET RECENT EMAILS
    # --------------------------------------------------------

    {
        "name": "get_recent_emails",

        "description": (
            "Retrieve the most recent emails from "
            "the user's Gmail inbox."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "max_results": {
                    "type": "integer",
                    "description": (
                        "Number of recent emails "
                        "to retrieve."
                    )
                },

                "unread_only": {
                    "type": "boolean",
                    "description": (
                        "Whether to retrieve only "
                        "unread emails."
                    )
                }
            }
        }
    },

    # --------------------------------------------------------
    # LIST EMAILS
    # --------------------------------------------------------

    {
        "name": "list_emails",

        "description": (
            "List recent emails from the user's Gmail inbox. "
            "Use this when the user asks to show, list, "
            "check, view, or display their emails or inbox."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "max_results": {
                    "type": "integer",
                    "description": (
                        "Maximum number of emails "
                        "to return. Default is 10."
                    )
                },

                "unread_only": {
                    "type": "boolean",
                    "description": (
                        "Set true to show only "
                        "unread emails."
                    )
                }
            }
        }
    },

    # --------------------------------------------------------
    # CREATE DRAFT
    # --------------------------------------------------------

    {
        "name": "create_draft",

        "description": (
            "Create a draft email in Gmail without "
            "sending it. Use this when the user asks "
            "to draft or write an email."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "to": {
                    "type": "string",
                    "description": (
                        "Recipient email address."
                    )
                },

                "subject": {
                    "type": "string",
                    "description": (
                        "Email subject."
                    )
                },

                "body": {
                    "type": "string",
                    "description": (
                        "Email body."
                    )
                },

                "thread_id": {
                    "type": "string",
                    "description": (
                        "Optional Gmail thread ID."
                    )
                }
            },

            "required": [
                "to",
                "subject",
                "body"
            ]
        }
    },

    # --------------------------------------------------------
    # SEND EMAIL
    # --------------------------------------------------------

    {
        "name": "send_email",

        "description": (
            "Send an email to a recipient using Gmail. "
            "Use this only when the user explicitly asks "
            "to send an email."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "to": {
                    "type": "string",
                    "description": (
                        "Recipient email address."
                    )
                },

                "subject": {
                    "type": "string",
                    "description": (
                        "Email subject."
                    )
                },

                "body": {
                    "type": "string",
                    "description": (
                        "Email message body."
                    )
                },

                "thread_id": {
                    "type": "string",
                    "description": (
                        "Optional Gmail thread ID."
                    )
                }
            },

            "required": [
                "to",
                "subject",
                "body"
            ]
        }
    },

    # --------------------------------------------------------
    # REPLY EMAIL
    # --------------------------------------------------------

    {
        "name": "reply_email",

        "description": (
            "Reply to an existing Gmail email using "
            "its message ID. Use this only when the "
            "user explicitly asks to reply."
        ),

        "parameters": {
            "type": "object",

            "properties": {

                "email_id": {
                    "type": "string",
                    "description": (
                        "Gmail message ID of the "
                        "email being replied to."
                    )
                },

                "body": {
                    "type": "string",
                    "description": (
                        "Reply message body."
                    )
                }
            },

            "required": [
                "email_id",
                "body"
            ]
        }
    }
]