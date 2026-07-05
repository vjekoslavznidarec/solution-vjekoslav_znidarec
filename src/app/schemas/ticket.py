from typing import Any, Literal

from pydantic import BaseModel, Field

TicketStatus = Literal["open", "closed"]
TicketPriority = Literal["low", "medium", "high"]


class TicketListItem(BaseModel):
    id: int
    title: str
    status: TicketStatus
    priority: TicketPriority
    description: str = Field(max_length=100)


class TicketPage(BaseModel):
    items: list[TicketListItem]
    total: int
    limit: int
    offset: int


class TicketDetail(BaseModel):
    id: int
    title: str
    description: str | None
    status: TicketStatus
    priority: TicketPriority
    assignee: str | None
    source_json: dict[str, Any] | None

    model_config = {
        "from_attributes": True
    }

class TicketCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=500)
    status: TicketStatus = "open"
    priority: TicketPriority = "medium"
    assignee: str | None = Field(default=None, max_length=100)


class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=500)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee: str | None = Field(default=None, max_length=100)