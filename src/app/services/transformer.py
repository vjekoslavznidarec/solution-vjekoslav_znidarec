from typing import Any


def calculate_priority(ticket_id: int) -> str:
    remainder = ticket_id % 3

    if remainder == 0:
        return "low"
    if remainder == 1:
        return "medium"

    return "high"


def transform_todo_to_ticket(
    todo: dict[str, Any],
    assignee: str | None,
) -> dict[str, Any]:
    title = todo["todo"]

    return {
        "id": todo["id"],
        "title": title,
        "description": title,
        "status": "closed" if todo["completed"] else "open",
        "priority": calculate_priority(todo["id"]),
        "assignee": assignee,
        "source_json": todo,
    }
