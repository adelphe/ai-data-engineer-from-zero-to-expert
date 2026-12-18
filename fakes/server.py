"""Main server that runs all fake APIs.

Usage:
    python -m fakes.server

Starts all fake API servers on their respective ports:
    - Wiki API: 9001
    - Chat API: 9002
    - Drive API: 9003
    - Email API: 9004
    - Tickets API: 9005
"""

import asyncio
import json
import os
import signal
import sys
from pathlib import Path

import uvicorn

# Port assignments
PORTS = {
    "wiki": 9001,
    "chat": 9002,
    "drive": 9003,
    "email": 9004,
    "tickets": 9005,
}


def load_generated_data() -> dict:
    """Load generated data for all APIs."""
    data_dir = Path("datasets/generated")

    data = {}

    # Load wiki pages
    wiki_path = data_dir / "wiki_pages.jsonl"
    if wiki_path.exists():
        with open(wiki_path) as f:
            data["wiki"] = [json.loads(line) for line in f]

    # Load drive files
    drive_path = data_dir / "drive_files.jsonl"
    if drive_path.exists():
        with open(drive_path) as f:
            data["drive"] = [json.loads(line) for line in f]

    # Load tickets
    tickets_path = data_dir / "tickets.jsonl"
    if tickets_path.exists():
        with open(tickets_path) as f:
            data["tickets"] = [json.loads(line) for line in f]

    return data


async def run_server(app_module: str, port: int, data: list | None = None) -> None:
    """Run a single API server."""
    # Import the app
    module_name, app_name = app_module.rsplit(".", 1)
    module = __import__(module_name, fromlist=[app_name])
    app = getattr(module, app_name)

    # Load data if provided
    if data is not None and hasattr(module, "load_data"):
        module.load_data(data)

    config = uvicorn.Config(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
    )
    server = uvicorn.Server(config)
    await server.serve()


async def main() -> None:
    """Start all fake API servers."""
    print("Loading generated data...")
    data = load_generated_data()

    print("Starting fake API servers...")

    tasks = []

    # Wiki API
    if data.get("wiki"):
        print(f"  Wiki API: http://localhost:{PORTS['wiki']}")
        tasks.append(run_server("fakes.wiki:app", PORTS["wiki"], data["wiki"]))
    else:
        print("  Wiki API: No data, skipping")

    # Drive API
    if data.get("drive"):
        print(f"  Drive API: http://localhost:{PORTS['drive']}")
        tasks.append(run_server("fakes.drive:app", PORTS["drive"], data["drive"]))
    else:
        print("  Drive API: No data, skipping")

    # Tickets API
    if data.get("tickets"):
        print(f"  Tickets API: http://localhost:{PORTS['tickets']}")
        tasks.append(run_server("fakes.tickets:app", PORTS["tickets"], data["tickets"]))
    else:
        print("  Tickets API: No data, skipping")

    if not tasks:
        print("\nNo data found. Run 'make generate' first.")
        return

    print("\nPress Ctrl+C to stop all servers.\n")

    # Run all servers concurrently
    await asyncio.gather(*tasks)


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    print("\nShutting down servers...")
    sys.exit(0)


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    asyncio.run(main())
