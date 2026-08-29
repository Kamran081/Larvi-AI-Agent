from typing import Dict, Any, List, Optional

from app.services.calendar_service import calendar_service


# ============================================================
# GET EVENTS
# ============================================================

def get_events(
    date_str: Optional[str] = None,
    max_results: int = 15
) -> Dict[str, Any]:

    try:

        result = calendar_service.get_calendar_events(
            date_str=date_str,
            max_results=max_results
        )

        return result

    except Exception as e:

        return {
            "success": False,
            "error": str(e),
            "events": []
        }


# ============================================================
# SEARCH EVENTS
# ============================================================

def search_events(
    query: str
) -> Dict[str, Any]:

    try:

        events = calendar_service.search_events(query)

        return {
            "success": True,
            "count": len(events),
            "events": events,
            "query": query
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e),
            "events": []
        }


# ============================================================
# CHECK AVAILABILITY
# ============================================================

def check_availability(
    start_time: str,
    end_time: str
) -> Dict[str, Any]:

    try:

        result = calendar_service.check_availability(
            start_time,
            end_time
        )

        return {
            "success": True,
            "is_free": result.get(
                "is_free",
                False
            ),
            "conflicts": result.get(
                "conflicts",
                []
            ),
            "requested_start": start_time,
            "requested_end": end_time
        }

    except Exception as e:

        return {
            "success": False,
            "is_free": False,
            "conflicts": [],
            "error": str(e)
        }


# ============================================================
# CREATE EVENT
# ============================================================

def create_event(
    summary: str,
    start_time: str,
    end_time: str,
    description: str = "",
    location: str = "",
    attendees: Optional[List[str]] = None
) -> Dict[str, Any]:

    if not summary:
        return {
            "success": False,
            "error": "Event title is required."
        }

    if not start_time:
        return {
            "success": False,
            "error": "Start time is required."
        }

    if not end_time:
        return {
            "success": False,
            "error": "End time is required."
        }

    try:

        result = calendar_service.create_event(
            summary=summary,
            start_time=start_time,
            end_time=end_time,
            description=description,
            location=location,
            attendees=attendees
        )

        # IMPORTANT:
        # Preserve actual Google API success/failure.

        if not result.get("success"):

            return {
                "success": False,
                "error": result.get(
                    "error",
                    "Google Calendar event creation failed."
                )
            }

        return {
            "success": True,
            "event": result.get("event"),
            "message": result.get(
                "message",
                f"Successfully scheduled '{summary}'."
            ),
            "mode": result.get(
                "mode",
                "live"
            )
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# UPDATE EVENT
# ============================================================

def update_event(
    event_id: str,
    summary: Optional[str] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    location: Optional[str] = None,
    description: Optional[str] = None
) -> Dict[str, Any]:

    if not event_id:

        return {
            "success": False,
            "error": "Event ID is required."
        }

    updates = {}

    if summary:
        updates["summary"] = summary

    if start_time:
        updates["start_time"] = start_time

    if end_time:
        updates["end_time"] = end_time

    if location:
        updates["location"] = location

    if description:
        updates["description"] = description

    try:

        updated = calendar_service.update_event(
            event_id,
            updates
        )

        if updated:

            return {
                "success": True,
                "event": updated,
                "message": (
                    f"Successfully updated event "
                    f"'{updated.get('summary')}'."
                )
            }

        return {
            "success": False,
            "error": (
                f"Event with ID '{event_id}' "
                "could not be updated."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# DELETE EVENT
# ============================================================

def delete_event(
    event_id: str
) -> Dict[str, Any]:

    if not event_id:

        return {
            "success": False,
            "error": "Event ID is required."
        }

    try:

        success = calendar_service.delete_event(
            event_id
        )

        if success:

            return {
                "success": True,
                "message": (
                    f"Event '{event_id}' "
                    "deleted successfully."
                )
            }

        return {
            "success": False,
            "error": (
                f"Event '{event_id}' "
                "could not be deleted."
            )
        }

    except Exception as e:

        return {
            "success": False,
            "error": str(e)
        }


# ============================================================
# TOOL DEFINITIONS
# ============================================================

CALENDAR_TOOL_DEFINITIONS = [

    {
        "name": "get_events",
        "description": (
            "Retrieve the user's real Google Calendar events. "
            "Use this when the user asks about meetings, events, "
            "schedule, agenda, or calendar."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "date_str": {
                    "type": "string",
                    "description": (
                        "Optional date in YYYY-MM-DD format."
                    )
                },
                "max_results": {
                    "type": "integer",
                    "description": (
                        "Maximum number of events to retrieve."
                    )
                }
            }
        }
    },

    {
        "name": "search_events",
        "description": (
            "Search the user's real Google Calendar "
            "for events by title, attendee, description, "
            "or location."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string"
                }
            },
            "required": ["query"]
        }
    },

    {
        "name": "check_availability",
        "description": (
            "Check whether the user's real Google Calendar "
            "has conflicts during a requested time."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "start_time": {
                    "type": "string"
                },
                "end_time": {
                    "type": "string"
                }
            },
            "required": [
                "start_time",
                "end_time"
            ]
        }
    },

    {
        "name": "create_event",
        "description": (
            "Create a real event in the user's Google Calendar. "
            "Use this when the user explicitly asks to schedule, "
            "add, create, book, or put a meeting/event on the calendar."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string"
                },
                "start_time": {
                    "type": "string"
                },
                "end_time": {
                    "type": "string"
                },
                "description": {
                    "type": "string"
                },
                "location": {
                    "type": "string"
                },
                "attendees": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                }
            },
            "required": [
                "summary",
                "start_time",
                "end_time"
            ]
        }
    },

    {
        "name": "update_event",
        "description": (
            "Update or reschedule an existing Google Calendar event."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "event_id": {
                    "type": "string"
                },
                "summary": {
                    "type": "string"
                },
                "start_time": {
                    "type": "string"
                },
                "end_time": {
                    "type": "string"
                },
                "location": {
                    "type": "string"
                },
                "description": {
                    "type": "string"
                }
            },
            "required": [
                "event_id"
            ]
        }
    },

    {
        "name": "delete_event",
        "description": (
            "Delete an existing Google Calendar event."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "event_id": {
                    "type": "string"
                }
            },
            "required": [
                "event_id"
            ]
        }
    }
]