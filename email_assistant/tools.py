from langchain_core.tools import tool

from langmem import (
    create_manage_memory_tool,
    create_search_memory_tool
)


@tool
def write_email(
    to: str,
    subject: str,
    content: str
) -> str:
    """Write and send an email."""

    return (
        f"Email sent to {to} "
        f"with subject '{subject}'"
    )


@tool
def schedule_meeting(
    attendees: list[str],
    subject: str,
    duration_minutes: int,
    preferred_day: str
) -> str:
    """Schedule a calendar meeting."""

    return (
        f"Meeting '{subject}' scheduled for "
        f"{preferred_day} with {len(attendees)} attendees"
    )


@tool
def check_calendar_availability(day: str) -> str:
    """Check calendar availability for a given day."""

    return f"Available times on {day}: 9:00 AM, 2:00 PM, 4:00 PM"


# Semantic memory tools
manage_memory_tool = create_manage_memory_tool(
    namespace=(
        "email_assistant",
        "{langgraph_user_id}",
        "collection"
    )
)


search_memory_tool = create_search_memory_tool(
    namespace=(
        "email_assistant",
        "{langgraph_user_id}",
        "collection"
    )
)


tools = [
    write_email,
    schedule_meeting,
    check_calendar_availability,
    manage_memory_tool,
    search_memory_tool
]