import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.core.state import session_manager, ConversationContext
from app.core.llm import llm_client
from app.agents.email_agent import email_agent
from app.agents.calendar_agent import calendar_agent
from app.workflows.orchestrator import workflow_orchestrator

class MasterAgent:
    """
    Larvi Master Agent — Central controller for natural language intent routing,
    multi-agent coordination, contextual memory, and response synthesis.
    """

    def __init__(self):
        self.name = "LarviMasterAgent"

    def process_message(self, user_message: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process incoming natural language message from the user.
        """
        context = session_manager.get_or_create(session_id)
        traces: List[Dict[str, Any]] = []

        # Step 1: Analyze context & resolve references
        context_hints = context.resolve_context_references(user_message)
        context_summary = context.get_summary_context()

        traces.append({
            "agent": "MasterAgent",
            "phase": "context_resolution",
            "thought": f"Analyzing user intent with active memory: {context_summary}",
            "context_hints": context_hints
        })

        # Step 2: Plan and extract intent / tools
        plan = llm_client.plan_and_extract(user_message, context_summary)
        intent = plan.get("intent", "general")
        target_agent = plan.get("agent", "MasterAgent")

        traces.append({
            "agent": "MasterAgent",
            "phase": "intent_planning",
            "thought": plan.get("thought", f"Routed request to {target_agent} (Intent: {intent})"),
            "plan": plan
        })

        # Step 3: Route to Multi-Agent Workflow Orchestrator
        if intent == "multi_agent_workflow" or target_agent == "MultiAgentWorkflow":
            workflow_name = plan.get("workflow_name", "email_to_calendar_meeting")
            params = plan.get("parameters", {})
            workflow_result = workflow_orchestrator.execute_workflow(workflow_name, params, context)
            
            # Combine traces
            if workflow_result.get("traces"):
                traces.extend(workflow_result["traces"])

            final_response = workflow_result.get("message", "Workflow completed.")
            context.add_turn("user", user_message)
            context.add_turn("assistant", final_response, traces=traces)

            intent_label = {
                "email_to_calendar_meeting": "Email-to-Calendar Meeting Scheduler",
                "availability_reply_draft": "Smart Availability Check & Reply Drafter",
                "daily_briefing": "Executive Daily Briefing"
            }.get(workflow_name, "Multi-Agent Autonomous Workflow")

            return {
                "session_id": context.session_id,
                "response": final_response,
                "traces": traces,
                "intent": intent,
                "intent_label": intent_label,
                "target_agent": "MultiAgentWorkflow",
                "confidence": 0.98,
                "timestamp": datetime.now().isoformat(),
                "active_context": context.active_entities,
                "requires_confirmation": False
            }

        # Step 4: Route to Specialized Email Agent
        elif intent == "email" or target_agent == "EmailAgent":
            tool_calls = plan.get("tool_calls", [])
            execution_results = []

            for tc in tool_calls:
                t_name = tc.get("tool_name")
                t_args = tc.get("args", {})

                traces.append({
                    "agent": "EmailAgent",
                    "action": t_name,
                    "input": t_args,
                    "output": "Executing..."
                })

                result = email_agent.execute_tool(t_name, t_args, context)

                # Check if confirmation is required
                if result.get("requires_confirmation"):
                    traces.append({
                        "agent": "SafetyGuard",
                        "phase": "safety_intercept",
                        "action": t_name,
                        "output": "Action staged. Awaiting user approval."
                    })
                    context.add_turn("user", user_message)
                    context.add_turn("assistant", result.get("message"), traces=traces)
                    return {
                        "session_id": context.session_id,
                        "response": result.get("message"),
                        "traces": traces,
                        "intent": intent,
                        "intent_label": "Email Safety Verification",
                        "target_agent": "SafetyGuard",
                        "confidence": 0.96,
                        "timestamp": datetime.now().isoformat(),
                        "requires_confirmation": True,
                        "confirmation_id": result.get("confirmation_id"),
                        "action_type": result.get("action_type"),
                        "action_description": result.get("description"),
                        "payload": result.get("payload")
                    }

                execution_results.append(result)
                traces[-1]["output"] = result

            # Synthesize response
            final_response = self._synthesize_email_response(user_message, execution_results)
            context.add_turn("user", user_message)
            context.add_turn("assistant", final_response, traces=traces)

            return {
                "session_id": context.session_id,
                "response": final_response,
                "traces": traces,
                "intent": intent,
                "intent_label": "Mailbox & Email Management",
                "target_agent": "EmailAgent",
                "confidence": 0.95,
                "timestamp": datetime.now().isoformat(),
                "active_context": context.active_entities,
                "requires_confirmation": False
            }

        # Step 5: Route to Specialized Calendar Agent
        elif intent == "calendar" or target_agent == "CalendarAgent":
            tool_calls = plan.get("tool_calls", [])
            execution_results = []

            for tc in tool_calls:
                t_name = tc.get("tool_name")
                t_args = tc.get("args", {})

                traces.append({
                    "agent": "CalendarAgent",
                    "action": t_name,
                    "input": t_args,
                    "output": "Executing..."
                })

                result = calendar_agent.execute_tool(t_name, t_args, context)

                # Check if confirmation is required
                if result.get("requires_confirmation"):
                    traces.append({
                        "agent": "SafetyGuard",
                        "phase": "safety_intercept",
                        "action": t_name,
                        "output": "Action staged. Awaiting user approval."
                    })
                    context.add_turn("user", user_message)
                    context.add_turn("assistant", result.get("message"), traces=traces)
                    return {
                        "session_id": context.session_id,
                        "response": result.get("message"),
                        "traces": traces,
                        "intent": intent,
                        "intent_label": "Calendar Safety Verification",
                        "target_agent": "SafetyGuard",
                        "confidence": 0.96,
                        "timestamp": datetime.now().isoformat(),
                        "requires_confirmation": True,
                        "confirmation_id": result.get("confirmation_id"),
                        "action_type": result.get("action_type"),
                        "action_description": result.get("description"),
                        "payload": result.get("payload")
                    }

                execution_results.append(result)
                traces[-1]["output"] = result

            # Synthesize response
            final_response = self._synthesize_calendar_response(user_message, execution_results)
            context.add_turn("user", user_message)
            context.add_turn("assistant", final_response, traces=traces)

            return {
                "session_id": context.session_id,
                "response": final_response,
                "traces": traces,
                "intent": intent,
                "intent_label": "Calendar & Agenda Orchestration",
                "target_agent": "CalendarAgent",
                "confidence": 0.95,
                "timestamp": datetime.now().isoformat(),
                "active_context": context.active_entities,
                "requires_confirmation": False
            }

        # General / Help / Chit-chat
        else:
            final_response = (
                "👋 **I am Larvi, your Autonomous Email & Calendar AI Assistant.**\n\n"
                "Here are some things I can do for you:\n\n"
                "- 📬 **Email Operations:** *\"Show me my latest emails\"*, *\"Summarize unread emails\"*, *\"Find email from Ahmed\"*, *\"Draft a reply to Ali\"*\n"
                "- 📅 **Calendar Operations:** *\"What meetings do I have tomorrow?\"*, *\"Am I free tomorrow at 4 PM?\"*, *\"Schedule a meeting tomorrow at 3 PM\"*, *\"Move it to 5 PM\"*\n"
                "- ⚡ **Multi-Agent Workflows:** *\"Find the email from Ahmed about the project meeting and add it to my calendar\"*\n"
                "- 🛡️ **Safety Guardrails:** Sensitive actions like sending external emails or cancelling meetings will always request your explicit approval."
            )
            context.add_turn("user", user_message)
            context.add_turn("assistant", final_response, traces=traces)

            return {
                "session_id": context.session_id,
                "response": final_response,
                "traces": traces,
                "intent": "general",
                "intent_label": "General Assistant & Guidance",
                "target_agent": "MasterAgent",
                "confidence": 0.90,
                "timestamp": datetime.now().isoformat(),
                "active_context": context.active_entities,
                "requires_confirmation": False
            }

    def handle_confirmation(self, session_id: str, confirmation_id: str, approved: bool) -> Dict[str, Any]:
        """
        Handle user's explicit approval or rejection of a staged safety action.
        """
        context = session_manager.get_or_create(session_id)
        staged = context.pending_confirmation

        if not staged or staged.get("id") != confirmation_id:
            return {
                "success": False,
                "message": "No matching pending confirmation found or it has already expired."
            }

        tool_name = staged.get("tool_name")
        payload = staged.get("payload", {})
        context.clear_pending_confirmation()

        if not approved:
            msg = f"❌ **Action Cancelled**: You rejected the request to {staged.get('description')}."
            context.add_turn("assistant", msg)
            return {"success": True, "approved": False, "message": msg}

        # Execute confirmed tool
        traces = [{
            "agent": "SafetyGuard",
            "phase": "confirmation_approved",
            "thought": f"User confirmed action: {staged.get('description')}. Executing tool '{tool_name}'."
        }]

        # Direct execution bypassing guardrail
        if tool_name == "send_email":
            from app.tools.email_tools import send_email
            res = send_email(to=payload.get("to"), subject=payload.get("subject"), body=payload.get("body"), thread_id=payload.get("thread_id"))
        elif tool_name == "create_draft":
            from app.tools.email_tools import create_draft
            res = create_draft(to=payload.get("to"), subject=payload.get("subject"), body=payload.get("body"), thread_id=payload.get("thread_id"))
        elif tool_name == "reply_email":
            from app.tools.email_tools import reply_email
            res = reply_email(email_id=payload.get("email_id"), body=payload.get("body"))
        elif tool_name == "delete_event":
            from app.tools.calendar_tools import delete_event
            res = delete_event(event_id=payload.get("event_id"))
        elif tool_name == "update_event":
            from app.tools.calendar_tools import update_event
            res = update_event(
                event_id=payload.get("event_id"),
                summary=payload.get("summary"),
                start_time=payload.get("start_time"),
                end_time=payload.get("end_time"),
                location=payload.get("location"),
                description=payload.get("description")
            )
        elif tool_name == "create_event":
            from app.tools.calendar_tools import create_event
            res = create_event(
                summary=payload.get("summary"),
                start_time=payload.get("start_time"),
                end_time=payload.get("end_time"),
                description=payload.get("description", ""),
                location=payload.get("location", ""),
                attendees=payload.get("attendees")
            )
        else:
            res = {"success": False, "error": f"Unknown confirmation tool '{tool_name}'"}

        traces.append({
            "agent": "MasterAgent",
            "action": tool_name,
            "output": res
        })

        if res.get("success"):
            msg = f"✅ **Confirmed & Executed**: {res.get('message', 'Action completed successfully.')}"
        else:
            msg = f"⚠️ Execution error: {res.get('error', 'Operation failed.')}"

        context.add_turn("assistant", msg, traces=traces)
        return {
            "success": res.get("success", False),
            "approved": True,
            "message": msg,
            "traces": traces,
            "active_context": context.active_entities
        }

    def _synthesize_email_response(self, query: str, results: List[Dict[str, Any]]) -> str:
        for r in results:
            if not r.get("success"):
                return f"⚠️ Error: {r.get('error', 'Email operation failed')}"
            if "emails" in r:
                return email_agent.summarize_emails(r["emails"])
            if "email" in r:
                e = r["email"]
                return f"📧 **Email Details:**\n• **From:** {e.get('from_name')} ({e.get('from')})\n• **Subject:** {e.get('subject')}\n• **Date:** {e.get('date')}\n\n**Body:**\n{e.get('body')}"
            if "draft" in r:
                d = r["draft"]
                return f"📝 Draft created for **{d.get('to')}** with subject *'{d.get('subject')}'*."
            if "sent" in r:
                s = r["sent"]
                return f"🚀 Email successfully sent to **{s.get('to')}** with subject *'{s.get('subject')}'*."
        return "Email operation completed successfully."

    def _synthesize_calendar_response(self, query: str, results: List[Dict[str, Any]]) -> str:
        for r in results:
            if not r.get("success"):
                return f"⚠️ Error: {r.get('error', 'Calendar operation failed')}"
            if "events" in r:
                return calendar_agent.format_events_summary(r["events"], r.get("filter_date"))
            if "is_free" in r:
                if r["is_free"]:
                    return f"✅ **You are FREE!** No scheduling conflicts found for {r.get('requested_start')}."
                else:
                    conflicts = r.get("conflicts", [])
                    c_summaries = [c.get("summary", "Busy slot") for c in conflicts]
                    alt_slots = r.get("suggested_alternatives", [])
                    alt_text = ""
                    if alt_slots:
                        alt_labels = [f"• {s['time_label']}" for s in alt_slots]
                        alt_text = f"\n\n💡 **Recommended Alternative Open Slots:**\n" + "\n".join(alt_labels)
                    return f"⚠️ **Conflict Detected**: You are busy with: {', '.join(c_summaries)} during {r.get('requested_start')}.{alt_text}"
            if "event" in r:
                evt = r["event"]
                time_span = calendar_agent._format_time_span(evt.get("start", ""), evt.get("end", ""))
                loc = f"\n- 📍 **Location:** {evt.get('location')}" if evt.get('location') else ""
                return (
                    f"✅ **Calendar Updated!**\n\n"
                    f"- 📌 **Title:** {evt.get('summary')}\n"
                    f"- ⏰ **Time:** {time_span}"
                    f"{loc}\n"
                    f"- 🟢 **Status:** Confirmed in your Google Calendar."
                )
            if "message" in r:
                return f"📅 {r.get('message')}"
        return "Calendar operation completed successfully."

# Global singleton
master_agent = MasterAgent()
