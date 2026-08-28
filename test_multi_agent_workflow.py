from typing import Dict, Any, Optional
from app.workflows.workflow_definitions import MultiAgentWorkflows
from app.core.state import ConversationContext

class WorkflowOrchestrator:
    """
    Orchestrates complex multi-agent collaborative workflows.
    """

    def __init__(self):
        self.workflows = {
            "email_to_calendar_meeting": MultiAgentWorkflows.run_email_to_calendar,
            "availability_reply_draft": MultiAgentWorkflows.run_availability_reply_draft,
            "daily_briefing": MultiAgentWorkflows.run_daily_briefing
        }

    def execute_workflow(self, workflow_name: str, params: Dict[str, Any], context: ConversationContext) -> Dict[str, Any]:
        handler = self.workflows.get(workflow_name)
        if not handler:
            return {
                "success": False,
                "message": f"Unknown workflow '{workflow_name}'",
                "traces": []
            }
        context.active_entities["last_workflow"] = workflow_name
        return handler(params, context)

# Global singleton
workflow_orchestrator = WorkflowOrchestrator()
