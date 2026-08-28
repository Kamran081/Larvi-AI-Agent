from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from app.tools.calendar_tools import (
    get_events,
    search_events,
    check_availability,
    create_event,
    update_event,
    delete_event,
    CALENDAR_TOOL_DEFINITIONS,
)

from app.core.guardrails import safety_guard
from app.core.state import ConversationContext


class CalendarAgent:
    """
    Specialized agent for Google Calendar operations.

    Handles:
    - Viewing events
    - Searching events
    - Checking availability
    - Creating events
    - Rescheduling events
    - Updating event titles
    - Deleting events
    - Context-aware follow-up commands
    """

    def __init__(self):
        self.name = "CalendarAgent"
        self.tool_definitions = CALENDAR_TOOL_DEFINITIONS

        # Pakistan timezone
        self.local_timezone = ZoneInfo("Asia/Karachi")

    # ============================================================
    # CONTEXT RESOLUTION
    # ============================================================

    def _resolve_context_event(
        self,
        args: Dict[str, Any],
        context: ConversationContext,
    ) -> Dict[str, Any]:
        """
        Resolve the correct calendar event.

        Priority:
        1. Explicit event_id
        2. Last event stored in conversation context
        3. Search using summary/query
        4. Most recent calendar event
        """

        args = dict(args)

        # --------------------------------------------------------
        # 1. Explicit event ID
        # --------------------------------------------------------

        explicit_event_id = args.get("event_id")

        if explicit_event_id:
            return args

        # --------------------------------------------------------
        # 2. Last event from conversation context
        # --------------------------------------------------------

        last_event = None

        try:
            last_event = context.active_entities.get(
                "last_event"
            )
        except Exception as e:
            print(
                f"[CalendarAgent] Could not read context event: {e}"
            )

        if last_event:

            last_event_id = last_event.get("id")

            if last_event_id:

                args["event_id"] = last_event_id

                if not args.get("summary"):
                    args["summary"] = last_event.get(
                        "summary",
                        ""
                    )

                if last_event.get("start"):
                    args["_context_start"] = last_event.get(
                        "start"
                    )

                if last_event.get("end"):
                    args["_context_end"] = last_event.get(
                        "end"
                    )

                print(
                    "[CalendarAgent] Using context event: "
                    f"{last_event_id} | "
                    f"{last_event.get('summary', 'Untitled')} | "
                    f"{last_event.get('start', '')} -> "
                    f"{last_event.get('end', '')}"
                )

                return args

        # --------------------------------------------------------
        # 3. Search using query
        # --------------------------------------------------------

        query = args.get("query")

        if query:

            try:
                found = search_events(query)

                if (
                    found.get("success")
                    and found.get("events")
                ):

                    event = found["events"][0]

                    event_id = event.get("id")

                    if event_id:

                        args["event_id"] = event_id

                        if not args.get("summary"):
                            args["summary"] = event.get(
                                "summary",
                                ""
                            )

                        print(
                            "[CalendarAgent] Event resolved "
                            f"through search: {event_id}"
                        )

                        return args

            except Exception as e:

                print(
                    "[CalendarAgent] Context search failed: "
                    f"{e}"
                )

        # --------------------------------------------------------
        # 4. Fallback to most recent event
        # --------------------------------------------------------

        try:

            recent = get_events(
                max_results=1
            )

            if (
                recent.get("success")
                and recent.get("events")
            ):

                event = recent["events"][0]

                event_id = event.get("id")

                if event_id:

                    args["event_id"] = event_id

                    if not args.get("summary"):
                        args["summary"] = event.get(
                            "summary",
                            ""
                        )

                    print(
                        "[CalendarAgent] Using most recent "
                        f"calendar event: {event_id}"
                    )

        except Exception as e:

            print(
                "[CalendarAgent] Failed to get recent event: "
                f"{e}"
            )

        return args

    # ============================================================
    # RECOVER EVENT ID
    # ============================================================

    def _recover_event_id(
        self,
        args: Dict[str, Any],
        context: ConversationContext,
    ) -> Optional[str]:
        """
        Recover a valid Google Calendar event ID if the
        previously stored ID has become stale.
        """

        summary = (
            args.get("summary")
            or ""
        ).strip()

        # If summary is missing, try context.
        if not summary:

            try:
                last_event = (
                    context.active_entities.get(
                        "last_event"
                    )
                )

                if last_event:
                    summary = (
                        last_event.get(
                            "summary",
                            ""
                        )
                        or ""
                    ).strip()

            except Exception:
                pass

        if not summary:
            return None

        try:

            result = search_events(
                summary
            )

            if (
                result.get("success")
                and result.get("events")
            ):

                events = result["events"]

                # ------------------------------------------------
                # Prefer exact title match
                # ------------------------------------------------

                for event in events:

                    event_summary = (
                        event.get(
                            "summary",
                            ""
                        )
                        or ""
                    ).strip()

                    if (
                        event_summary.lower()
                        == summary.lower()
                    ):

                        event_id = event.get("id")

                        if event_id:

                            print(
                                "[CalendarAgent] Recovered "
                                f"event ID: {event_id}"
                            )

                            return event_id

                # ------------------------------------------------
                # Otherwise use first result
                # ------------------------------------------------

                event_id = events[0].get(
                    "id"
                )

                if event_id:

                    print(
                        "[CalendarAgent] Recovered event "
                        f"through search: {event_id}"
                    )

                    return event_id

        except Exception as e:

            print(
                "[CalendarAgent] Event recovery failed: "
                f"{e}"
            )

        return None

    # ============================================================
    # NORMALIZE EVENT
    # ============================================================

    def _normalize_event(
        self,
        event: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Normalize event data so the frontend and chat receive
        the actual Google Calendar event information.
        """

        if not event:
            return {}

        normalized = dict(event)

        # --------------------------------------------------------
        # Normalize summary
        # --------------------------------------------------------

        normalized["summary"] = (
            normalized.get("summary")
            or "Untitled Meeting"
        )

        # --------------------------------------------------------
        # Normalize ID
        # --------------------------------------------------------

        if normalized.get("id"):

            normalized["id"] = str(
                normalized["id"]
            )

        # --------------------------------------------------------
        # Normalize start
        # --------------------------------------------------------

        start = normalized.get("start")

        if isinstance(start, dict):

            start = (
                start.get("dateTime")
                or start.get("date")
                or ""
            )

        # --------------------------------------------------------
        # Normalize end
        # --------------------------------------------------------

        end = normalized.get("end")

        if isinstance(end, dict):

            end = (
                end.get("dateTime")
                or end.get("date")
                or ""
            )

        normalized["start"] = start or ""
        normalized["end"] = end or ""

        return normalized

    # ============================================================
    # SAVE CONTEXT EVENT
    # ============================================================

    def _save_context_event(
        self,
        context: ConversationContext,
        event: Dict[str, Any],
    ):
        """
        Save the exact event returned by Google Calendar.

        Follow-up commands must use the same real event ID
        and current start/end times.
        """

        if not event:
            return

        normalized = self._normalize_event(
            event
        )

        if not normalized.get("id"):

            print(
                "[CalendarAgent] WARNING: event has no ID. "
                "Context was not updated."
            )

            return

        try:

            context.set_last_event(
                normalized
            )

            print(
                "[CalendarAgent] Context updated: "
                f"ID={normalized.get('id')}, "
                f"title={normalized.get('summary')}, "
                f"start={normalized.get('start')}, "
                f"end={normalized.get('end')}"
            )

        except Exception as e:

            print(
                "[CalendarAgent] Failed to save context: "
                f"{e}"
            )

    # ============================================================
    # TOOL EXECUTION
    # ============================================================

    def execute_tool(
        self,
        tool_name: str,
        args: Dict[str, Any],
        context: ConversationContext,
    ) -> Dict[str, Any]:
        """
        Execute a Calendar tool.

        Handles:
        - Context resolution
        - Safety confirmation
        - Google Calendar operations
        - Event memory
        - Stale event recovery
        """

        args = dict(args)

        # --------------------------------------------------------
        # Resolve context event
        # --------------------------------------------------------

        if (
            args.get("use_context_event")
            or args.get("query")
        ):

            args = self._resolve_context_event(
                args,
                context,
            )

            args.pop(
                "use_context_event",
                None
            )

            args.pop(
                "query",
                None
            )

        # --------------------------------------------------------
        # Remove internal fields
        # --------------------------------------------------------

        args.pop(
            "_context_start",
            None
        )

        args.pop(
            "_context_end",
            None
        )

        # ========================================================
        # UPDATE / DELETE VALIDATION
        # ========================================================

        if tool_name in {
            "update_event",
            "delete_event",
        }:

            if not args.get("event_id"):

                recovered_id = (
                    self._recover_event_id(
                        args,
                        context,
                    )
                )

                if recovered_id:

                    args["event_id"] = recovered_id

                else:

                    return {
                        "success": False,
                        "error": (
                            "I couldn't identify which "
                            "calendar event you want me "
                            "to update."
                        ),
                    }

        # ========================================================
        # SAFETY CONFIRMATION
        # ========================================================

        needs_confirm, action_type, description = (
            safety_guard.requires_confirmation(
                tool_name,
                args,
            )
        )

        if needs_confirm:

            return safety_guard.intercept_and_stage(
                context,
                tool_name,
                args,
                description,
            )

        # ========================================================
        # GET EVENTS
        # ========================================================

        if tool_name == "get_events":

            result = get_events(
                **args
            )

            if (
                result.get("success")
                and result.get("events")
            ):

                events = [
                    self._normalize_event(event)
                    for event in result["events"]
                ]

                result["events"] = events

                # Store first real event
                self._save_context_event(
                    context,
                    events[0],
                )

            return result

        # ========================================================
        # SEARCH EVENTS
        # ========================================================

        elif tool_name == "search_events":

            result = search_events(
                **args
            )

            if (
                result.get("success")
                and result.get("events")
            ):

                events = [
                    self._normalize_event(event)
                    for event in result["events"]
                ]

                result["events"] = events

                self._save_context_event(
                    context,
                    events[0],
                )

            return result

        # ========================================================
        # CHECK AVAILABILITY
        # ========================================================

        elif tool_name == "check_availability":

            result = check_availability(
                **args
            )

            if (
                not result.get("is_free")
                and result.get("requested_start")
            ):

                requested_start = result[
                    "requested_start"
                ]

                req_date = (
                    requested_start.split("T")[0]
                )

                alternatives = (
                    self.find_free_slots_list(
                        target_date=req_date,
                        max_slots=3,
                    )
                )

                result[
                    "suggested_alternatives"
                ] = alternatives

            return result

        # ========================================================
        # CREATE EVENT
        # ========================================================

        elif tool_name == "create_event":

            result = create_event(
                **args
            )

            if (
                result.get("success")
                and result.get("event")
            ):

                actual_event = (
                    self._normalize_event(
                        result["event"]
                    )
                )

                # Save Google's actual event
                self._save_context_event(
                    context,
                    actual_event,
                )

                # Return canonical event
                result["event"] = actual_event

                result["display_start"] = (
                    actual_event.get(
                        "start",
                        ""
                    )
                )

                result["display_end"] = (
                    actual_event.get(
                        "end",
                        ""
                    )
                )

            return result

        # ========================================================
        # UPDATE EVENT
        # ========================================================

        elif tool_name == "update_event":

            result = update_event(
                **args
            )

            # ----------------------------------------------------
            # Successful update
            # ----------------------------------------------------

            if (
                result.get("success")
                and result.get("event")
            ):

                updated_event = (
                    self._normalize_event(
                        result["event"]
                    )
                )

                self._save_context_event(
                    context,
                    updated_event,
                )

                result["event"] = updated_event

                result["display_start"] = (
                    updated_event.get(
                        "start",
                        ""
                    )
                )

                result["display_end"] = (
                    updated_event.get(
                        "end",
                        ""
                    )
                )

                return result

            # ----------------------------------------------------
            # Update failed
            # ----------------------------------------------------

            error_text = str(
                result.get(
                    "error",
                    ""
                )
            ).lower()

            if (
                "could not be updated" in error_text
                or "not found" in error_text
                or "404" in error_text
                or "invalid" in error_text
            ):

                print(
                    "[CalendarAgent] Update failed. "
                    "Attempting event ID recovery."
                )

                recovered_id = (
                    self._recover_event_id(
                        args,
                        context,
                    )
                )

                if (
                    recovered_id
                    and recovered_id
                    != args.get("event_id")
                ):

                    retry_args = dict(
                        args
                    )

                    retry_args[
                        "event_id"
                    ] = recovered_id

                    retry_result = update_event(
                        **retry_args
                    )

                    if (
                        retry_result.get("success")
                        and retry_result.get("event")
                    ):

                        updated_event = (
                            self._normalize_event(
                                retry_result["event"]
                            )
                        )

                        self._save_context_event(
                            context,
                            updated_event,
                        )

                        retry_result[
                            "event"
                        ] = updated_event

                        retry_result[
                            "display_start"
                        ] = updated_event.get(
                            "start",
                            ""
                        )

                        retry_result[
                            "display_end"
                        ] = updated_event.get(
                            "end",
                            ""
                        )

                        retry_result[
                            "recovered_event"
                        ] = True

                        return retry_result

            return result

        # ========================================================
        # DELETE EVENT
        # ========================================================

        elif tool_name == "delete_event":

            result = delete_event(
                **args
            )

            if result.get("success"):

                context.active_entities[
                    "last_event"
                ] = None

            return result

        # ========================================================
        # UNKNOWN TOOL
        # ========================================================

        return {
            "success": False,
            "error": (
                f"Unknown calendar tool "
                f"'{tool_name}'"
            ),
        }

    # ============================================================
    # TIME PARSING
    # ============================================================

    def _parse_calendar_datetime(
        self,
        value: str,
    ) -> datetime:
        """
        Parse Google Calendar datetime and convert it to
        Pakistan Standard Time.

        Important:
        - Z timestamps are UTC.
        - Explicit timezone offsets are respected.
        - Naive timestamps are treated as UTC because Google
          Calendar API timestamps are normally UTC when timezone
          information has been stripped by an intermediate layer.
        """

        value = (
            value
            or ""
        ).strip()

        if not value:
            raise ValueError(
                "Empty calendar timestamp"
            )

        # --------------------------------------------------------
        # Google UTC format:
        #
        # 2026-08-23T11:00:00Z
        # --------------------------------------------------------

        if value.endswith("Z"):

            value = (
                value[:-1]
                + "+00:00"
            )

        dt = datetime.fromisoformat(
            value
        )

        # --------------------------------------------------------
        # IMPORTANT:
        #
        # If timezone was stripped and timestamp is naive,
        # treat it as UTC rather than Pakistan local time.
        #
        # Example:
        #
        # 11:00 UTC
        #      ↓
        # 16:00 Pakistan
        # --------------------------------------------------------

        if dt.tzinfo is None:

            dt = dt.replace(
                tzinfo=timezone.utc
            )

        # --------------------------------------------------------
        # Convert to Pakistan timezone
        # --------------------------------------------------------

        return dt.astimezone(
            self.local_timezone
        )

    # ============================================================
    # TIME FORMATTING
    # ============================================================

    def _format_time_span(
        self,
        start_iso: str,
        end_iso: str,
    ) -> str:
        """
        Convert Google Calendar timestamps into Pakistan
        local 12-hour AM/PM format.

        Example:

        Google:
            2026-08-23T11:00:00Z
            2026-08-23T12:00:00Z

        Chat:
            4:00 PM – 5:00 PM
            (Sun, Aug 23, 2026)
        """

        try:

            start_value = (
                start_iso
                or ""
            ).strip()

            end_value = (
                end_iso
                or ""
            ).strip()

            st = self._parse_calendar_datetime(
                start_value
            )

            et = self._parse_calendar_datetime(
                end_value
            )

            # ----------------------------------------------------
            # Format time
            # ----------------------------------------------------

            st_time = (
                st.strftime("%I:%M %p")
                .lstrip("0")
            )

            et_time = (
                et.strftime("%I:%M %p")
                .lstrip("0")
            )

            date_str = st.strftime(
                "%a, %b %d, %Y"
            )

            return (
                f"{st_time} – {et_time} "
                f"({date_str})"
            )

        except Exception as e:

            print(
                "[CalendarAgent] Time formatting error: "
                f"{e}"
            )

            # Safe fallback
            return (
                f"{start_iso.replace('T', ' ')} "
                f"– "
                f"{end_iso.replace('T', ' ')}"
            )

    # ============================================================
    # FORMAT EVENTS
    # ============================================================

    def format_events_summary(
        self,
        events: List[Dict[str, Any]],
        date_label: Optional[str] = None,
    ) -> str:
        """
        Format calendar events using the actual start/end
        timestamps returned from Google Calendar.
        """

        if not events:

            if date_label:

                return (
                    f"📅 **No meetings scheduled "
                    f"for {date_label}.**\n\n"
                    "Your calendar is completely open!"
                )

            return (
                "📅 **No meetings scheduled "
                "in your upcoming agenda.**\n\n"
                "Your calendar is completely open!"
            )

        # --------------------------------------------------------
        # Header
        # --------------------------------------------------------

        header = (
            "### 📅 Your Agenda "
            f"{f'for {date_label}' if date_label else '(Upcoming)'}\n\n"
        )

        items = []

        # --------------------------------------------------------
        # Process events
        # --------------------------------------------------------

        for idx, raw_event in enumerate(
            events,
            start=1,
        ):

            # Always normalize first
            event = self._normalize_event(
                raw_event
            )

            start = event.get(
                "start",
                ""
            )

            end = event.get(
                "end",
                ""
            )

            # ----------------------------------------------------
            # Format actual event time
            # ----------------------------------------------------

            if start and end:

                time_display = (
                    self._format_time_span(
                        start,
                        end,
                    )
                )

            else:

                time_display = (
                    "Time not available"
                )

            # ----------------------------------------------------
            # Location
            # ----------------------------------------------------

            location = (
                event.get(
                    "location",
                    ""
                )
                or ""
            ).strip()

            # ----------------------------------------------------
            # Description
            # ----------------------------------------------------

            description = (
                event.get(
                    "description",
                    ""
                )
                or ""
            ).strip()

            # ----------------------------------------------------
            # Attendees
            # ----------------------------------------------------

            attendees = event.get(
                "attendees",
                [],
            )

            # ----------------------------------------------------
            # Optional location text
            # ----------------------------------------------------

            location_text = ""

            if location:

                location_text = (
                    f"\n- 📍 **Location:** "
                    f"{location}"
                )

            # ----------------------------------------------------
            # Optional attendees text
            # ----------------------------------------------------

            attendees_text = ""

            if attendees:

                # Handle both:
                # ["Ali", "Sara"]
                #
                # and:
                # [{"email": "..."}]

                attendee_names = []

                for attendee in attendees:

                    if isinstance(
                        attendee,
                        dict
                    ):

                        name = (
                            attendee.get(
                                "displayName"
                            )
                            or attendee.get(
                                "email"
                            )
                            or ""
                        )

                        if name:
                            attendee_names.append(
                                name
                            )

                    else:

                        attendee_names.append(
                            str(attendee)
                        )

                if attendee_names:

                    attendees_text = (
                        f"\n- 👥 **Attendees:** "
                        f"{', '.join(attendee_names)}"
                    )

            # ----------------------------------------------------
            # Optional description
            # ----------------------------------------------------

            description_text = ""

            if description:

                description_text = (
                    f"\n- 📝 **Notes:** "
                    f"{description}"
                )

            # ----------------------------------------------------
            # Final event item
            # ----------------------------------------------------

            item = (
                f"**{idx}. 📌 "
                f"{event.get('summary', 'Untitled Meeting')}**\n"
                f"- ⏰ **Time:** {time_display}"
                f"{location_text}"
                f"{attendees_text}"
                f"{description_text}"
            )

            items.append(
                item
            )

        # --------------------------------------------------------
        # Final agenda
        # --------------------------------------------------------

        return (
            header
            + "\n\n---\n\n".join(items)
        )

    # ============================================================
    # FIND NEXT FREE SLOT
    # ============================================================

    def find_next_free_slot(
        self,
        target_date: str,
        duration_minutes: int = 60,
        preferred_start_hour: int = 14,
    ) -> Optional[Dict[str, str]]:
        """
        Find the next available slot on a given date.
        """

        slots = self.find_free_slots_list(
            target_date=target_date,
            max_slots=1,
            duration_minutes=duration_minutes,
        )

        return (
            slots[0]
            if slots
            else None
        )

    # ============================================================
    # FIND MULTIPLE FREE SLOTS
    # ============================================================

    def find_free_slots_list(
        self,
        target_date: str,
        max_slots: int = 3,
        duration_minutes: int = 60,
    ) -> List[Dict[str, str]]:
        """
        Find available slots between 09:00 and 18:00.
        """

        free_slots = []

        step_minutes = duration_minutes

        start_minutes = 9 * 60
        end_minutes = 18 * 60

        current = start_minutes

        while (
            current + duration_minutes
            <= end_minutes
        ):

            start_hour = current // 60
            start_minute = current % 60

            end_total = (
                current
                + duration_minutes
            )

            end_hour = end_total // 60
            end_minute = end_total % 60

            slot_start = (
                f"{target_date}T"
                f"{start_hour:02d}:"
                f"{start_minute:02d}:00"
            )

            slot_end = (
                f"{target_date}T"
                f"{end_hour:02d}:"
                f"{end_minute:02d}:00"
            )

            availability = check_availability(
                slot_start,
                slot_end,
            )

            if availability.get(
                "is_free"
            ):

                # 12-hour display for suggestions
                start_display = datetime.strptime(
                    f"{start_hour:02d}:{start_minute:02d}",
                    "%H:%M",
                ).strftime(
                    "%I:%M %p"
                ).lstrip("0")

                end_display = datetime.strptime(
                    f"{end_hour:02d}:{end_minute:02d}",
                    "%H:%M",
                ).strftime(
                    "%I:%M %p"
                ).lstrip("0")

                time_label = (
                    f"{start_display} – "
                    f"{end_display}"
                )

                free_slots.append(
                    {
                        "start": slot_start,
                        "end": slot_end,
                        "time_label": time_label,
                    }
                )

                if (
                    len(free_slots)
                    >= max_slots
                ):
                    break

            current += step_minutes

        return free_slots


# ================================================================
# GLOBAL SINGLETON
# ================================================================

calendar_agent = CalendarAgent()