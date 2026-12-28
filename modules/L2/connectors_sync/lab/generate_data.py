"""Generate mock data for Lab 2.2: Multi-Source Sync.

This module provides mock data generators that simulate
the APIs for wiki, drive, and tickets sources.
"""

import random
from datetime import datetime, timedelta


def generate_mock_data() -> dict[str, list]:
    """Generate mock data for all sources.

    Returns:
        Dictionary with 'wiki', 'drive', 'tickets' keys.
    """
    random.seed(42)
    base_time = datetime(2024, 1, 1)

    # Generate wiki pages
    wiki_pages = []
    for i in range(50):
        wiki_pages.append({
            "id": f"WIKI-{i:06d}",
            "title": f"NorthPeak Guide: Topic {i}",
            "content": f"This is wiki page {i} about NorthPeak products and services.",
            "created_at": (base_time + timedelta(days=i)).isoformat(),
            "updated_at": (base_time + timedelta(days=i + 10)).isoformat(),
            "permissions": {
                "level": "public" if i % 3 == 0 else "internal",
            },
        })

    # Generate drive files
    drive_files = []
    for i in range(30):
        drive_files.append({
            "id": f"FILE-{i:06d}",
            "name": f"document_{i}.pdf",
            "mime_type": "application/pdf",
            "content": f"File content for document {i}.",
            "created_at": (base_time + timedelta(days=i * 2)).isoformat(),
            "updated_at": (base_time + timedelta(days=i * 2 + 5)).isoformat(),
            "owner": f"user{i % 5}@northpeak.example.com",
            "permissions": ["read"] if i % 2 == 0 else ["read", "write"],
        })

    # Generate tickets
    tickets = []
    statuses = ["open", "in_progress", "resolved", "closed"]
    priorities = ["low", "medium", "high", "urgent"]
    for i in range(40):
        messages = [
            {
                "role": "customer",
                "content": f"Initial inquiry about order {i}.",
                "timestamp": (base_time + timedelta(days=i, hours=10)).isoformat(),
            },
            {
                "role": "agent",
                "content": "Thank you for contacting NorthPeak support.",
                "timestamp": (base_time + timedelta(days=i, hours=11)).isoformat(),
            },
        ]
        tickets.append({
            "id": f"TKT-{i:06d}",
            "subject": f"Support request #{i}",
            "body": f"Customer needs help with product {i % 10}.",
            "status": statuses[i % len(statuses)],
            "priority": priorities[i % len(priorities)],
            "customer_id": f"CUST-{i % 20:04d}",
            "created_at": (base_time + timedelta(days=i)).isoformat(),
            "updated_at": (base_time + timedelta(days=i + 3)).isoformat(),
            "messages": messages,
        })

    return {
        "wiki": wiki_pages,
        "drive": drive_files,
        "tickets": tickets,
    }


if __name__ == "__main__":
    data = generate_mock_data()
    print(f"Generated {len(data['wiki'])} wiki pages")
    print(f"Generated {len(data['drive'])} drive files")
    print(f"Generated {len(data['tickets'])} tickets")
