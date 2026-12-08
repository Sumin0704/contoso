# src/functions.py — fake helpdesk actions (no real systems touched)
import random

from azure.ai.projects.models import FunctionTool

SERVICE_STATUS = {"email": "operational", "vpn": "degraded", "wifi": "operational", "teams": "operational"}


def check_service_status(service: str) -> dict:
    return {"service": service, "status": SERVICE_STATUS.get(service.lower(), "unknown")}


def create_ticket(title: str, description: str, priority: str) -> dict:
    ticket_id = f"INC-{random.randint(10000, 99999)}"
    return {"ticket_id": ticket_id, "title": title, "priority": priority, "status": "open"}


def reset_password(username: str, confirmed: bool) -> dict:
    # Safety net in code: even if the model skips the question, nothing happens without confirmation
    if not confirmed:
        return {"status": "blocked", "reason": "Ask the user to confirm before resetting."}
    return {"status": "success", "message": f"Temporary password emailed to {username}."}


FUNCTIONS = {
    "check_service_status": check_service_status,
    "create_ticket": create_ticket,
    "reset_password": reset_password,
}

FUNCTION_TOOLS = [
    FunctionTool(
        name="check_service_status",
        description="Check whether an IT service (email, vpn, wifi, teams) is working.",
        parameters={
            "type": "object",
            "properties": {"service": {"type": "string", "description": "Service name, e.g. vpn"}},
            "required": ["service"],
            "additionalProperties": False,
        },
        strict=True,
    ),
    FunctionTool(
        name="create_ticket",
        description="Create an IT support ticket when a problem can't be solved from the documents.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short summary of the problem"},
                "description": {"type": "string", "description": "Details from the user"},
                "priority": {"type": "string", "enum": ["P1", "P2", "P3", "P4"]},
            },
            "required": ["title", "description", "priority"],
            "additionalProperties": False,
        },
        strict=True,
    ),
    FunctionTool(
        name="reset_password",
        description="Reset a user's password. Only set confirmed=true after the user explicitly said yes.",
        parameters={
            "type": "object",
            "properties": {
                "username": {"type": "string"},
                "confirmed": {"type": "boolean", "description": "True only if the user confirmed"},
            },
            "required": ["username", "confirmed"],
            "additionalProperties": False,
        },
        strict=True,
    ),
]