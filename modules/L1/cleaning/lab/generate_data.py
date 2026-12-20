"""Generate test data for Lab 1.3.

Creates tickets with:
- Duplicate records
- PII in text fields
- Whitespace issues
"""

import json
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

fake = Faker()
Faker.seed(42)


def generate_cleaning_data(output_dir: Path, num_tickets: int = 100) -> Path:
    """Generate ticket data with cleaning challenges."""
    output_dir.mkdir(parents=True, exist_ok=True)

    tickets = []

    for i in range(num_tickets):
        ticket_id = f"TKT-{i:06d}"

        # Create base ticket
        base_body = fake.paragraph(nb_sentences=3)

        # Inject PII into some tickets
        if i % 10 == 0:  # 10% with email
            base_body += f" Contact me at {fake.email()}"
        if i % 15 == 0:  # ~7% with phone
            base_body += f" Call {fake.phone_number()}"
        if i % 25 == 0:  # 4% with fake SSN
            base_body += f" SSN: {fake.ssn()}"
        if i % 50 == 0:  # 2% with fake CC
            base_body += f" Card: {fake.credit_card_number()}"

        # Add whitespace issues
        if i % 7 == 0:
            base_body = "  " + base_body + "   "
        if i % 11 == 0:
            base_body = base_body.replace(" ", "  ")

        created_at = datetime(2024, 1, 1) + timedelta(hours=i)

        ticket = {
            "id": ticket_id,
            "customer_id": f"CUST-{(i % 20):04d}",
            "subject": fake.sentence(),
            "body": base_body,
            "status": "open",
            "priority": "medium",
            "created_at": created_at.isoformat(),
            "updated_at": (created_at + timedelta(hours=1)).isoformat(),
        }
        tickets.append(ticket)

        # Create duplicates for some tickets
        if i % 8 == 0:
            # Exact duplicate
            tickets.append(ticket.copy())
        if i % 12 == 0:
            # Same ID, different timestamp (conflict)
            conflict = ticket.copy()
            conflict["updated_at"] = (created_at + timedelta(hours=5)).isoformat()
            conflict["status"] = "resolved"
            tickets.append(conflict)

    # Save
    output_path = output_dir / "tickets_dirty.jsonl"
    with open(output_path, "w") as f:
        for ticket in tickets:
            f.write(json.dumps(ticket) + "\n")

    print(f"Generated {len(tickets)} tickets (including duplicates)")
    print(f"Saved to: {output_path}")

    return output_path


if __name__ == "__main__":
    data_dir = Path(__file__).parent.parent.parent.parent.parent / "data"
    generate_cleaning_data(data_dir)
