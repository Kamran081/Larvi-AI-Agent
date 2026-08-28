from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional

from app.services.google_auth import google_auth_service
from app.services.sandbox_store import sandbox_store


class CalendarService:
    """
    Google Calendar API service.

    Uses the real Google Calendar API when the user has completed
    Google OAuth. Uses sandbox data only when no live Google account
    is connected.
    """

    TIMEZONE = "Asia/Karachi"

    def __init__(self):
        self.auth = google_auth_service

    # ============================================================
    # GOOGLE API CLIENT
    # ============================================================

    def _get_api_client(self):
        """Build Google Calendar API v3 client."""

        try:
            creds = self.auth.get_credentials()

            if not creds:
                print("[CalendarService] No Google credentials available.")
                return None

            if not creds.valid:
                print("[CalendarService] Google credentials are not valid.")
                return None

            from googleapiclient.discovery import build

            service = build(
                "calendar",
                "v3",
                credentials=creds,
                cache_discovery=False
            )

            return service

        except Exception as e:
            print(
                f"[CalendarService] Failed to build Calendar API client: {e}"
            )
            return None

    # ============================================================
    # DATETIME HELPERS
    # ============================================================

    def _normalize_datetime(self, value: str) -> str:
        """
        Normalize datetime to an ISO datetime with Pakistan timezone.

        Examples:
            2026-08-22T15:00:00
                -> 2026-08-22T15:00:00+05:00

            2026-08-22T15:00:00Z
                -> 2026-08-22T15:00:00+05:00

            2026-08-22T15:00:00+05:00
                -> unchanged
        """

        if not value:
            return value

        value = value.strip()

        # Remove Z because we explicitly use Asia/Karachi
        if value.endswith("Z"):
            value = value[:-1]

        # Check whether a timezone offset already exists.
        # We only inspect the time portion, not the date's "-".
        time_part = value[11:] if len(value) > 10 else ""

        if "+" in time_part:
            return value

        if "-" in time_part:
            return value

        return f"{value}+05:00"

    def _normalize_event_times(
        self,
        start_time: str,
        end_time: str
    ):
        """
        Normalize both event start and end times.
        """

        start_time = self._normalize_datetime(start_time)
        end_time = self._normalize_datetime(end_time)

        return start_time, end_time

    # ============================================================
    # GET EVENTS
    # ============================================================

    def get_calendar_events(
        self,
        date_str: Optional[str] = None,
        max_results: int = 20
    ) -> Dict[str, Any]:

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                return {
                    "success": False,
                    "mode": "live",
                    "events": [],
                    "error": (
                        "Unable to access Google Calendar. "
                        "Please reconnect Google."
                    )
                }

            try:

                if date_str:
                    time_min = f"{date_str}T00:00:00+05:00"
                    time_max = f"{date_str}T23:59:59+05:00"

                else:
                    now = datetime.now(timezone.utc)

                    time_min = now.isoformat()

                    time_max = (
                        now + timedelta(days=14)
                    ).isoformat()

                result = (
                    service.events()
                    .list(
                        calendarId="primary",
                        timeMin=time_min,
                        timeMax=time_max,
                        singleEvents=True,
                        orderBy="startTime",
                        maxResults=max_results
                    )
                    .execute()
                )

                items = result.get("items", [])

                events = [
                    self._parse_google_event(event)
                    for event in items
                ]

                status = self.auth.get_auth_status()

                return {
                    "success": True,
                    "mode": "live",
                    "events": events,
                    "count": len(events),
                    "user_email": status.get("user_email")
                }

            except Exception as e:

                print(
                    f"[CalendarService] Google Calendar get events error: {e}"
                )

                return {
                    "success": False,
                    "mode": "live",
                    "events": [],
                    "error": str(e)
                }

        # ========================================================
        # NEEDS OAUTH
        # ========================================================

        if self.auth.is_authenticated():

            status = self.auth.get_auth_status()

            return {
                "success": False,
                "mode": "needs_oauth",
                "events": [],
                "count": 0,
                "user_email": status.get("user_email"),
                "error": "Google OAuth authorization is incomplete."
            }

        # ========================================================
        # SANDBOX
        # ========================================================

        events = sandbox_store.get_events(
            date_str=date_str
        )[:max_results]

        return {
            "success": True,
            "mode": "sandbox",
            "events": events,
            "count": len(events),
            "user_email": "Sandbox Mode"
        }

    # ============================================================
    # INTERNAL GET EVENTS
    # ============================================================

    def get_events(
        self,
        date_str: Optional[str] = None,
        max_results: int = 20
    ) -> List[Dict[str, Any]]:

        if self.auth.is_live_authenticated():

            result = self.get_calendar_events(
                date_str=date_str,
                max_results=max_results
            )

            return result.get("events", [])

        return sandbox_store.get_events(
            date_str=date_str
        )[:max_results]

    # ============================================================
    # SEARCH EVENTS
    # ============================================================

    def search_events(
        self,
        query: str
    ) -> List[Dict[str, Any]]:

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                return []

            try:

                result = (
                    service.events()
                    .list(
                        calendarId="primary",
                        q=query,
                        singleEvents=True,
                        orderBy="startTime"
                    )
                    .execute()
                )

                return [
                    self._parse_google_event(event)
                    for event in result.get("items", [])
                ]

            except Exception as e:

                print(
                    f"[CalendarService] Search error: {e}"
                )

                return []

        return sandbox_store.search_events(query)

    # ============================================================
    # CHECK AVAILABILITY
    # ============================================================

    def check_availability(
        self,
        start_time: str,
        end_time: str
    ) -> Dict[str, Any]:

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                return {
                    "is_free": False,
                    "conflicts": [
                        "Google Calendar service unavailable."
                    ]
                }

            try:

                time_min = self._normalize_datetime(start_time)
                time_max = self._normalize_datetime(end_time)

                body = {
                    "timeMin": time_min,
                    "timeMax": time_max,
                    "items": [
                        {
                            "id": "primary"
                        }
                    ]
                }

                result = (
                    service.freebusy()
                    .query(body=body)
                    .execute()
                )

                busy = (
                    result
                    .get("calendars", {})
                    .get("primary", {})
                    .get("busy", [])
                )

                return {
                    "is_free": len(busy) == 0,
                    "conflicts": busy,
                    "requested_start": start_time,
                    "requested_end": end_time
                }

            except Exception as e:

                print(
                    f"[CalendarService] Availability error: {e}"
                )

                return {
                    "is_free": False,
                    "conflicts": [str(e)]
                }

        return sandbox_store.check_availability(
            start_time,
            end_time
        )

    # ============================================================
    # CREATE EVENT
    # ============================================================

    def create_event(
        self,
        summary: str,
        start_time: str,
        end_time: str,
        description: str = "",
        location: str = "",
        attendees: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a Google Calendar event.

        All dateTime values explicitly include:
            Asia/Karachi
            +05:00 offset
        """

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                return {
                    "success": False,
                    "error": "Calendar API service unavailable."
                }

            try:

                # Normalize timezone
                start_value = self._normalize_datetime(start_time)
                end_value = self._normalize_datetime(end_time)

                # Handle date-only input
                if len(start_value) == 10:
                    start_value = (
                        f"{start_value}T09:00:00+05:00"
                    )

                if len(end_value) == 10:
                    end_value = (
                        f"{end_value}T10:00:00+05:00"
                    )

                body = {
                    "summary": summary,
                    "description": description,
                    "location": location,
                    "start": {
                        "dateTime": start_value,
                        "timeZone": self.TIMEZONE
                    },
                    "end": {
                        "dateTime": end_value,
                        "timeZone": self.TIMEZONE
                    }
                }

                if attendees:
                    body["attendees"] = [
                        {
                            "email": email
                        }
                        for email in attendees
                    ]

                print(
                    "[CalendarService] Creating LIVE Google Calendar event:"
                )
                print(body)

                created = (
                    service.events()
                    .insert(
                        calendarId="primary",
                        body=body,
                        sendUpdates="all" if attendees else "none"
                    )
                    .execute()
                )

                parsed = self._parse_google_event(created)

                print(
                    "[CalendarService] Event created successfully:"
                )
                print(parsed)

                return {
                    "success": True,
                    "mode": "live",
                    "event": parsed,
                    "message": (
                        f"Successfully created '{summary}' "
                        f"in your Google Calendar."
                    )
                }

            except Exception as e:

                print(
                    f"[CalendarService] Create event error: {e}"
                )

                return {
                    "success": False,
                    "mode": "live",
                    "error": str(e)
                }

        # ========================================================
        # SANDBOX
        # ========================================================

        event = sandbox_store.create_event(
            summary=summary,
            start_time=start_time,
            end_time=end_time,
            description=description,
            location=location,
            attendees=attendees
        )

        return {
            "success": True,
            "mode": "sandbox",
            "event": event,
            "message": (
                f"Successfully created '{summary}' "
                "in Sandbox Calendar."
            )
        }

    # ============================================================
    # UPDATE EVENT
    # ============================================================

    def update_event(
        self,
        event_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Update an existing Google Calendar event.

        IMPORTANT:
        Google Calendar requires timezone information when
        dateTime values are supplied. This method always sends
        Asia/Karachi timezone information.
        """

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                print(
                    "[CalendarService] Calendar API service unavailable."
                )
                return None

            try:

                # ------------------------------------------------
                # Get existing event
                # ------------------------------------------------

                existing = (
                    service.events()
                    .get(
                        calendarId="primary",
                        eventId=event_id
                    )
                    .execute()
                )

                print(
                    f"[CalendarService] Updating event: {event_id}"
                )

                # ------------------------------------------------
                # Basic fields
                # ------------------------------------------------

                if (
                    "summary" in updates
                    and updates["summary"]
                ):
                    existing["summary"] = updates["summary"]

                if "location" in updates:
                    existing["location"] = updates["location"]

                if "description" in updates:
                    existing["description"] = updates["description"]

                # ------------------------------------------------
                # START TIME
                # ------------------------------------------------

                if (
                    "start_time" in updates
                    and updates["start_time"]
                ):

                    start_value = self._normalize_datetime(
                        updates["start_time"]
                    )

                    if len(start_value) == 10:
                        start_value = (
                            f"{start_value}T09:00:00+05:00"
                        )

                    existing["start"] = {
                        "dateTime": start_value,
                        "timeZone": self.TIMEZONE
                    }

                else:

                    # Preserve existing start time but ensure
                    # timezone exists.
                    existing_start = existing.get(
                        "start",
                        {}
                    )

                    if existing_start.get("dateTime"):

                        existing_start["timeZone"] = (
                            existing_start.get(
                                "timeZone",
                                self.TIMEZONE
                            )
                        )

                        existing["start"] = existing_start

                # ------------------------------------------------
                # END TIME
                # ------------------------------------------------

                if (
                    "end_time" in updates
                    and updates["end_time"]
                ):

                    end_value = self._normalize_datetime(
                        updates["end_time"]
                    )

                    if len(end_value) == 10:
                        end_value = (
                            f"{end_value}T10:00:00+05:00"
                        )

                    existing["end"] = {
                        "dateTime": end_value,
                        "timeZone": self.TIMEZONE
                    }

                else:

                    # Preserve existing end time but ensure
                    # timezone exists.
                    existing_end = existing.get(
                        "end",
                        {}
                    )

                    if existing_end.get("dateTime"):

                        existing_end["timeZone"] = (
                            existing_end.get(
                                "timeZone",
                                self.TIMEZONE
                            )
                        )

                        existing["end"] = existing_end

                # ------------------------------------------------
                # Make sure timezone is present
                # ------------------------------------------------

                if (
                    existing.get("start", {}).get("dateTime")
                ):
                    existing["start"]["timeZone"] = (
                        existing["start"].get(
                            "timeZone",
                            self.TIMEZONE
                        )
                    )

                if (
                    existing.get("end", {}).get("dateTime")
                ):
                    existing["end"]["timeZone"] = (
                        existing["end"].get(
                            "timeZone",
                            self.TIMEZONE
                        )
                    )

                print(
                    "[CalendarService] Final update body:"
                )
                print(existing)

                # ------------------------------------------------
                # Update Google Calendar
                # ------------------------------------------------

                updated = (
                    service.events()
                    .update(
                        calendarId="primary",
                        eventId=event_id,
                        body=existing
                    )
                    .execute()
                )

                print(
                    "[CalendarService] Event updated successfully:"
                )
                print(updated.get("id"))

                return self._parse_google_event(updated)

            except Exception as e:

                print(
                    f"[CalendarService] Update event error: {e}"
                )

                return None

        # ========================================================
        # SANDBOX
        # ========================================================

        return sandbox_store.update_event(
            event_id,
            updates
        )

    # ============================================================
    # DELETE EVENT
    # ============================================================

    def delete_event(
        self,
        event_id: str
    ) -> bool:

        if self.auth.is_live_authenticated():

            service = self._get_api_client()

            if not service:
                return False

            try:

                service.events().delete(
                    calendarId="primary",
                    eventId=event_id
                ).execute()

                print(
                    f"[CalendarService] Event deleted: {event_id}"
                )

                return True

            except Exception as e:

                print(
                    f"[CalendarService] Delete event error: {e}"
                )

                return False

        return sandbox_store.delete_event(
            event_id
        )

    # ============================================================
    # PARSE GOOGLE EVENT
    # ============================================================

    def _parse_google_event(
        self,
        event: Dict[str, Any]
    ) -> Dict[str, Any]:

        start_data = event.get(
            "start",
            {}
        )

        end_data = event.get(
            "end",
            {}
        )

        start = (
            start_data.get("dateTime")
            or start_data.get("date")
            or ""
        )

        end = (
            end_data.get("dateTime")
            or end_data.get("date")
            or ""
        )

        attendees = [
            attendee.get("email")
            for attendee in event.get(
                "attendees",
                []
            )
            if attendee.get("email")
        ]

        return {
            "id": event.get("id"),

            "summary": event.get(
                "summary",
                "(Untitled Event)"
            ),

            "description": event.get(
                "description",
                ""
            ),

            "start": start,

            "end": end,

            "location": event.get(
                "location",
                ""
            ),

            "attendees": attendees,

            "status": event.get(
                "status",
                "confirmed"
            ),

            "htmlLink": event.get(
                "htmlLink"
            )
        }


# ================================================================
# GLOBAL SINGLETON
# ================================================================

calendar_service = CalendarService()