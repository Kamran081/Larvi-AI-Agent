from typing import Dict, Any, Tuple, Optional

from app.core.state import ConversationContext


class SafetyGuard:
    """
    Safety Guardrail Engine.

    Evaluates tool calls before execution and asks for confirmation
    before potentially destructive or externally visible actions.
    """

    CRITICAL_ACTIONS = {
        "send_email": "Sending an external email",
        "reply_email": "Sending an email reply",
        "delete_event": "Cancelling/Deleting a calendar meeting",
        "delete_email": "Deleting an email message",
        "update_event": "Rescheduling/Modifying an existing calendar meeting",
    }

    def __init__(
        self,
        require_confirmation_for_sends: bool = True,
        require_confirmation_for_deletions: bool = True,
    ):
        self.require_confirmation_for_sends = (
            require_confirmation_for_sends
        )

        self.require_confirmation_for_deletions = (
            require_confirmation_for_deletions
        )

    # ============================================================
    # CHECK WHETHER CONFIRMATION IS REQUIRED
    # ============================================================

    def requires_confirmation(
        self,
        tool_name: str,
        tool_args: Dict[str, Any],
    ) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Determine whether a tool call requires user confirmation.

        Returns:
            (
                needs_confirmation,
                action_type,
                description
            )
        """

        # --------------------------------------------------------
        # SEND EMAIL
        # --------------------------------------------------------

        if (
            tool_name == "send_email"
            and self.require_confirmation_for_sends
        ):
            to = tool_args.get(
                "to",
                "Unknown",
            )

            subject = tool_args.get(
                "subject",
                "No subject",
            )

            description = (
                f"Send email to '{to}' "
                f"with subject '{subject}'?"
            )

            return (
                True,
                "send_email",
                description,
            )

        # --------------------------------------------------------
        # REPLY EMAIL
        # --------------------------------------------------------

        if (
            tool_name == "reply_email"
            and self.require_confirmation_for_sends
        ):
            email_id = tool_args.get(
                "email_id",
                "Unknown",
            )

            description = (
                f"Send reply to email ID "
                f"'{email_id}'?"
            )

            return (
                True,
                "reply_email",
                description,
            )

        # --------------------------------------------------------
        # UPDATE / RESCHEDULE EVENT
        # --------------------------------------------------------

        if (
            tool_name == "update_event"
            and self.require_confirmation_for_deletions
        ):
            event_id = tool_args.get(
                "event_id",
                "Unknown",
            )

            summary = tool_args.get(
                "summary",
                "",
            )

            if summary:
                description = (
                    f"Modify calendar event "
                    f"'{summary}' (ID: {event_id})?"
                )
            else:
                description = (
                    f"Modify/reschedule calendar "
                    f"event '{event_id}'?"
                )

            return (
                True,
                "update_event",
                description,
            )

        # --------------------------------------------------------
        # DELETE CALENDAR EVENT
        # --------------------------------------------------------

        if (
            tool_name == "delete_event"
            and self.require_confirmation_for_deletions
        ):
            event_id = tool_args.get(
                "event_id",
                "Unknown",
            )

            description = (
                f"Cancel / delete calendar "
                f"event '{event_id}'?"
            )

            return (
                True,
                "delete_event",
                description,
            )

        # --------------------------------------------------------
        # DELETE EMAIL
        # --------------------------------------------------------

        if (
            tool_name == "delete_email"
            and self.require_confirmation_for_deletions
        ):
            email_id = tool_args.get(
                "email_id",
                "Unknown",
            )

            description = (
                f"Permanently delete email "
                f"ID '{email_id}'?"
            )

            return (
                True,
                "delete_email",
                description,
            )

        # --------------------------------------------------------
        # SAFE ACTION
        # --------------------------------------------------------

        return (
            False,
            None,
            None,
        )

    # ============================================================
    # STAGE ACTION FOR CONFIRMATION
    # ============================================================

    def intercept_and_stage(
        self,
        context: ConversationContext,
        tool_name: str,
        tool_args: Dict[str, Any],
        custom_description: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Stage a potentially destructive action in conversation
        context until the user explicitly approves it.
        """

        action_type = tool_name

        description = (
            custom_description
            or self.CRITICAL_ACTIONS.get(
                tool_name,
                f"Execute {tool_name}",
            )
        )

        confirmation_id = (
            context.set_pending_confirmation(
                action_type=action_type,
                description=description,
                payload=tool_args,
                tool_name=tool_name,
            )
        )

        return {
            "requires_confirmation": True,
            "confirmation_id": confirmation_id,
            "action_type": action_type,
            "description": description,
            "payload": tool_args,
            "message": (
                "⚠️ **Safety Confirmation Required**\n\n"
                f"Are you sure you want to proceed with:\n"
                f"*{description}*"
            ),
        }


# ================================================================
# GLOBAL SINGLETON
# ================================================================

safety_guard = SafetyGuard()