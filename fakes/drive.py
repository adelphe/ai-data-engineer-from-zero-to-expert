"""Fake Drive API server.

Simulates a file storage system with files, permissions, and change tracking.
Port: 9003
"""

from typing import Any

from fastapi import HTTPException, Query, Request

from .base import (
    PaginatedResponse,
    create_base_app,
    decode_cursor,
    encode_cursor,
)

app = create_base_app("Drive")

# In-memory data store
FILES: dict[str, dict[str, Any]] = {}
CHANGES: list[dict[str, Any]] = []  # Change log for sync


def load_data(files: list[dict[str, Any]]) -> None:
    """Load files from generator output."""
    for f in files:
        FILES[f["id"]] = f
        CHANGES.append(
            {
                "type": "created",
                "file_id": f["id"],
                "timestamp": f["created_at"],
            }
        )


def check_permission(user: dict, file: dict) -> bool:
    """Check if user can access the file."""
    if user["role"] == "admin":
        return True
    if user["role"] == "service":
        return True  # Service can read all
    # User role - simplified check
    return "read" in file.get("permissions", [])


@app.get("/files", response_model=PaginatedResponse)
async def list_files(
    request: Request,
    cursor: str | None = Query(None),
    limit: int = Query(100, le=500),
    path_prefix: str | None = Query(None),
    _recursive: bool = Query(True),
) -> PaginatedResponse:
    """List files with pagination."""
    user = request.state.user

    # Filter files user can access
    accessible = [f for f in FILES.values() if check_permission(user, f)]

    # Filter by path prefix
    if path_prefix:
        accessible = [f for f in accessible if f["path"].startswith(path_prefix)]

    # Sort by updated_at
    accessible.sort(key=lambda f: f["updated_at"], reverse=True)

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


@app.get("/files/{file_id}")
async def get_file(request: Request, file_id: str) -> dict[str, Any]:
    """Get file metadata."""
    user = request.state.user

    if file_id not in FILES:
        raise HTTPException(404, "File not found")

    file = FILES[file_id]
    if not check_permission(user, file):
        raise HTTPException(403, "Access denied")

    return file


@app.get("/files/{file_id}/content")
async def get_file_content(request: Request, file_id: str) -> dict[str, Any]:
    """Download file content (simulated)."""
    user = request.state.user

    if file_id not in FILES:
        raise HTTPException(404, "File not found")

    file = FILES[file_id]
    if not check_permission(user, file):
        raise HTTPException(403, "Access denied")

    # Return simulated content
    return {
        "file_id": file_id,
        "name": file["name"],
        "content": f"Simulated content for {file['name']}",
        "mime_type": file["mime_type"],
    }


@app.get("/files/{file_id}/permissions")
async def get_file_permissions(request: Request, file_id: str) -> dict[str, Any]:
    """Get file permissions."""
    user = request.state.user

    if file_id not in FILES:
        raise HTTPException(404, "File not found")

    file = FILES[file_id]
    if not check_permission(user, file):
        raise HTTPException(403, "Access denied")

    return {
        "file_id": file_id,
        "owner": file["owner"],
        "permissions": file["permissions"],
    }


@app.get("/changes", response_model=PaginatedResponse)
async def get_changes(
    _request: Request,
    cursor: str | None = Query(None),
    limit: int = Query(100, le=500),
) -> PaginatedResponse:
    """Get change log for sync."""
    # Changes are accessible to all authenticated users

    # Pagination
    offset = decode_cursor(cursor) if cursor else 0
    page_data = CHANGES[offset : offset + limit]
    has_more = offset + limit < len(CHANGES)
    next_cursor = encode_cursor(offset + limit) if has_more else None

    return PaginatedResponse(
        data=page_data,
        next_cursor=next_cursor,
        has_more=has_more,
        total=len(CHANGES),
    )
