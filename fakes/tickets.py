"""Fake Tickets API server.

Simulates a support ticket system with tickets and conversation history.
Port: 9005
"""

from datetime import datetime
from typing import Any

from fastapi import HTTPException, Query, Request

from .base import (
    PaginatedResponse,
    create_base_app,
    decode_cursor,
    encode_cursor,
)

app = create_base_app("Tickets")

# In-memory data store
TICKETS: dict[str, dict[str, Any]] = {}
MESSAGES: dict[str, list[dict[str, Any]]] = {}  # ticket_id -> messages


def load_data(tickets: list[dict[str, Any]]) -> None:
    """Load tickets from generator output."""
    for ticket in tickets:
        TICKETS[ticket["id"]] = ticket
        # Generate some fake messages for each ticket
        MESSAGES[ticket["id"]] = [
            {
                "id": f"{ticket['id']}-MSG-1",
                "role": "customer",
                "content": ticket["body"],
                "timestamp": ticket["created_at"],
            }
        ]


@app.get("/tickets", response_model=PaginatedResponse)
async def list_tickets(
    _request: Request,
    cursor: str | None = Query(None),
    limit: int = Query(100, le=500),
    status: str | None = Query(None),
    updated_since: str | None = Query(None),
) -> PaginatedResponse:
    """List tickets with pagination."""
    tickets = list(TICKETS.values())

    # Filter by status
    if status:
        tickets = [t for t in tickets if t["status"] == status]

    # Filter by updated_since
    if updated_since:
        try:
            since = datetime.fromisoformat(updated_since.replace("Z", "+00:00"))
            tickets = [
                t for t in tickets
                if datetime.fromisoformat(t["updated_at"]) >= since
            ]
        except ValueError as err:
            raise HTTPException(400, "Invalid updated_since format") from err

    # Sort by updated_at
    tickets.sort(key=lambda t: t["updated_at"], reverse=True)

    # Pagination
    offset = decode_cursor(cursor) if cursor else 0
    page_data = tickets[offset : offset + limit]
    has_more = offset + limit < len(tickets)
    next_cursor = encode_cursor(offset + limit) if has_more else None

    return PaginatedResponse(
        data=page_data,
        next_cursor=next_cursor,
        has_more=has_more,
        total=len(tickets),
    )


@app.get("/tickets/{ticket_id}")
async def get_ticket(_request: Request, ticket_id: str) -> dict[str, Any]:
    """Get a single ticket with messages."""
    if ticket_id not in TICKETS:
        raise HTTPException(404, "Ticket not found")

    ticket = TICKETS[ticket_id].copy()
    ticket["messages"] = MESSAGES.get(ticket_id, [])
    return ticket


@app.get("/tickets/{ticket_id}/messages")
async def get_ticket_messages(
    _request: Request,
    ticket_id: str,
    cursor: str | None = Query(None),
    limit: int = Query(100, le=500),
) -> PaginatedResponse:
    """Get conversation history for a ticket."""
    if ticket_id not in TICKETS:
        raise HTTPException(404, "Ticket not found")

    messages = MESSAGES.get(ticket_id, [])

    # Pagination
    offset = decode_cursor(cursor) if cursor else 0
    page_data = messages[offset : offset + limit]
    has_more = offset + limit < len(messages)
    next_cursor = encode_cursor(offset + limit) if has_more else None

    return PaginatedResponse(
        data=page_data,
        next_cursor=next_cursor,
        has_more=has_more,
        total=len(messages),
    )
