"""Fake Wiki API server.

Simulates an internal wiki with pages, permissions, and version history.
Port: 9001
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

app = create_base_app("Wiki")

# In-memory data store (populated from generators)
PAGES: dict[str, dict[str, Any]] = {}
PAGE_HISTORY: dict[str, list[dict[str, Any]]] = {}


def load_data(pages: list[dict[str, Any]]) -> None:
    """Load pages from generator output."""
    for page in pages:
        PAGES[page["id"]] = page
        PAGE_HISTORY[page["id"]] = [
            {
                "version": 1,
                "content": page["content"],
                "author": page["author"],
                "updated_at": page["updated_at"],
            }
        ]


def check_permission(user: dict, page: dict) -> bool:
    """Check if user can access the page."""
    if user["role"] == "admin":
        return True
    if user["role"] == "service":
        return page["permissions"]["level"] != "confidential"

    # User role - check group membership
    level = page["permissions"]["level"]
    if level == "public":
        return True
    if level == "internal":
        return True
    # For restricted/confidential, check groups
    return False  # Simplified


@app.get("/pages", response_model=PaginatedResponse)
async def list_pages(
    request: Request,
    cursor: str | None = Query(None),
    limit: int = Query(100, le=500),
    updated_since: str | None = Query(None),
) -> PaginatedResponse:
    """List wiki pages with pagination."""
    user = request.state.user

    # Filter pages user can access
    accessible = [p for p in PAGES.values() if check_permission(user, p)]

    # Filter by updated_since if provided
    if updated_since:
        try:
            since = datetime.fromisoformat(updated_since.replace("Z", "+00:00"))
            accessible = [
                p for p in accessible
                if datetime.fromisoformat(p["updated_at"]) >= since
            ]
        except ValueError:
            raise HTTPException(400, "Invalid updated_since format")

    # Sort by updated_at
    accessible.sort(key=lambda p: p["updated_at"], reverse=True)

    # Pagination
    offset = decode_cursor(cursor) if cursor else 0
    page_data = accessible[offset : offset + limit]
    has_more = offset + limit < len(accessible)
    next_cursor = encode_cursor(offset + limit) if has_more else None

    return PaginatedResponse(
        data=page_data,
        next_cursor=next_cursor,
        has_more=has_more,
        total=len(accessible),
    )


@app.get("/pages/{page_id}")
async def get_page(request: Request, page_id: str) -> dict[str, Any]:
    """Get a single page by ID."""
    user = request.state.user

    if page_id not in PAGES:
        raise HTTPException(404, "Page not found")

    page = PAGES[page_id]
    if not check_permission(user, page):
        raise HTTPException(403, "Access denied")

    return page


@app.get("/pages/{page_id}/history")
async def get_page_history(request: Request, page_id: str) -> list[dict[str, Any]]:
    """Get version history for a page."""
    user = request.state.user

    if page_id not in PAGES:
        raise HTTPException(404, "Page not found")

    page = PAGES[page_id]
    if not check_permission(user, page):
        raise HTTPException(403, "Access denied")

    return PAGE_HISTORY.get(page_id, [])


@app.get("/pages/{page_id}/permissions")
async def get_page_permissions(request: Request, page_id: str) -> dict[str, Any]:
    """Get permissions for a page."""
    user = request.state.user

    if page_id not in PAGES:
        raise HTTPException(404, "Page not found")

    page = PAGES[page_id]
    if not check_permission(user, page):
        raise HTTPException(403, "Access denied")

    return page["permissions"]


@app.post("/pages")
async def create_page(request: Request) -> dict[str, Any]:
    """Create a new page (for sync tests)."""
    user = request.state.user

    if user["role"] not in ["admin", "service"]:
        raise HTTPException(403, "Only admin/service can create pages")

    body = await request.json()
    page_id = f"WIKI-{len(PAGES) + 1:06d}"

    page = {
        "id": page_id,
        "title": body.get("title", "Untitled"),
        "space": body.get("space", "General"),
        "content": body.get("content", ""),
        "author": user["user_id"],
        "permissions": body.get("permissions", {"level": "internal", "groups": []}),
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }

    PAGES[page_id] = page
    PAGE_HISTORY[page_id] = [{
        "version": 1,
        "content": page["content"],
        "author": page["author"],
        "updated_at": page["updated_at"],
    }]

    return page


@app.put("/pages/{page_id}")
async def update_page(request: Request, page_id: str) -> dict[str, Any]:
    """Update an existing page."""
    user = request.state.user

    if page_id not in PAGES:
        raise HTTPException(404, "Page not found")

    page = PAGES[page_id]
    if not check_permission(user, page):
        raise HTTPException(403, "Access denied")

    body = await request.json()

    # Update page
    for key in ["title", "content", "permissions"]:
        if key in body:
            page[key] = body[key]

    page["updated_at"] = datetime.now().isoformat()
    PAGES[page_id] = page

    # Add to history
    history = PAGE_HISTORY.get(page_id, [])
    history.append({
        "version": len(history) + 1,
        "content": page["content"],
        "author": user["user_id"],
        "updated_at": page["updated_at"],
    })
    PAGE_HISTORY[page_id] = history

    return page


@app.delete("/pages/{page_id}")
async def delete_page(request: Request, page_id: str) -> dict[str, str]:
    """Delete a page."""
    user = request.state.user

    if user["role"] != "admin":
        raise HTTPException(403, "Only admin can delete pages")

    if page_id not in PAGES:
        raise HTTPException(404, "Page not found")

    del PAGES[page_id]
    if page_id in PAGE_HISTORY:
        del PAGE_HISTORY[page_id]

    return {"status": "deleted"}
