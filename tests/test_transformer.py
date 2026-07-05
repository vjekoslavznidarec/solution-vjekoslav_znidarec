from app.services.transformer import calculate_priority, transform_todo_to_ticket


def test_calculate_priority() -> None:
    assert calculate_priority(1) == "medium"
    assert calculate_priority(2) == "high"
    assert calculate_priority(3) == "low"


def test_transform_todo_to_ticket() -> None:
    todo = {
        "id": 30,
        "todo": "Go to the gym",
        "completed": True,
        "userId": 142,
    }

    ticket = transform_todo_to_ticket(
        todo=todo,
        assignee="ariam",
    )

    assert ticket["id"] == 30
    assert ticket["title"] == "Go to the gym"
    assert ticket["description"] == "Go to the gym"
    assert ticket["status"] == "closed"
    assert ticket["priority"] == "low"
    assert ticket["assignee"] == "ariam"
    assert ticket["source_json"] == todo
