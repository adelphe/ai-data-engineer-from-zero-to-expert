"""Generate messy ticket data for the G1 Clean Training Set lab.

This script creates a JSONL file with intentionally injected defects
for learners to clean and transform during the lab exercise.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

# Seed for reproducibility
SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker()


def generate_messy_tickets(
    n_tickets: int = 1500,
    n_customers: int = 200,
    output_path: Path | None = None,
    defect_rate: float = 0.05,  # noqa: ARG001 - Reserved for future use
) -> list[dict]:
    """Generate messy ticket data with intentional defects.

    Defects injected:
    - ~3% duplicate tickets (same ID, different timestamps)
    - ~5% contain PII (email addresses, phone numbers in body)
    - ~2% have invalid priority values
    - ~1% have empty subjects
    - ~2% have encoding issues in text
    - ~1% have missing customer_id

    Args:
        n_tickets: Number of tickets to generate.
        output_path: Optional path to save the JSONL file.
        n_customers: Number of unique customers.
        defect_rate: Base rate for defect injection.

    Returns:
        List of ticket dictionaries.
    """
    rng = random.Random(SEED)

    # Create customer IDs
    customer_ids = [f"CUST-{i:08d}" for i in range(1, n_customers + 1)]

    # Ticket categories and priorities
    categories = ["shipping", "returns", "product_care", "account", "sizing", "warranty"]
    priorities = ["low", "medium", "high", "urgent"]
    statuses = ["open", "in_progress", "resolved", "closed"]

    # Subject templates by category
    subject_templates = {
        "shipping": [
            "Where is my order?",
            "Shipping delay",
            "Package not delivered",
            "Wrong address on shipment",
            "Need to change delivery address",
        ],
        "returns": [
            "Return request",
            "How to return an item",
            "Refund not processed",
            "Exchange for different size",
            "Return shipping label issue",
        ],
        "product_care": [
            "How to wash my jacket?",
            "Cleaning hiking boots",
            "Waterproofing maintenance",
            "Repair request",
            "Care instructions unclear",
        ],
        "account": [
            "Password reset not working",
            "Cannot access my account",
            "Update payment method",
            "Delete my account",
            "Loyalty points missing",
        ],
        "sizing": [
            "Size chart question",
            "Item doesn't fit",
            "What size should I order?",
            "Size exchange needed",
            "Measurements for tent",
        ],
        "warranty": [
            "Warranty claim",
            "Product defect",
            "Zipper broke after 2 months",
            "Seam coming apart",
            "Manufacturing defect",
        ],
    }

    # Generate base tickets
    tickets = []
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 6, 30)

    for i in range(n_tickets):
        ticket_id = f"TKT-{i + 1:08d}"
        customer_id = rng.choice(customer_ids)
        category = rng.choice(categories)
        priority = rng.choice(priorities)
        status = rng.choice(statuses)

        created_at = start_date + timedelta(
            seconds=rng.randint(0, int((end_date - start_date).total_seconds()))
        )
        updated_at = created_at + timedelta(hours=rng.randint(1, 168))

        subject = rng.choice(subject_templates[category])
        body = fake.paragraph(nb_sentences=3)

        ticket = {
            "id": ticket_id,
            "customer_id": customer_id,
            "subject": subject,
            "body": body,
            "labels": [category],
            "priority": priority,
            "status": status,
            "created_at": created_at.isoformat(),
            "updated_at": updated_at.isoformat(),
        }

        tickets.append(ticket)

    # Inject defects
    defect_counts = {
        "duplicates": 0,
        "pii_email": 0,
        "pii_phone": 0,
        "invalid_priority": 0,
        "empty_subject": 0,
        "encoding_issues": 0,
        "missing_customer": 0,
    }

    # Add duplicate tickets (~3%)
    n_duplicates = int(n_tickets * 0.03)
    for _ in range(n_duplicates):
        # Pick a random ticket to duplicate
        original = rng.choice(tickets[:n_tickets // 2])
        duplicate = original.copy()
        # Same ID, different timestamp
        new_time = datetime.fromisoformat(original["created_at"]) + timedelta(hours=rng.randint(1, 24))
        duplicate["updated_at"] = new_time.isoformat()
        tickets.append(duplicate)
        defect_counts["duplicates"] += 1

    # Inject PII into some tickets (~5%)
    for ticket in rng.sample(tickets, int(len(tickets) * 0.05)):
        if rng.random() < 0.6:
            # Add email address to body
            email = fake.email()
            ticket["body"] = f"{ticket['body']} Contact me at {email}"
            defect_counts["pii_email"] += 1
        else:
            # Add phone number to body
            phone = f"{rng.randint(200, 999)}-{rng.randint(200, 999)}-{rng.randint(1000, 9999)}"
            ticket["body"] = f"{ticket['body']} My phone is {phone}"
            defect_counts["pii_phone"] += 1

    # Inject invalid priorities (~2%)
    for ticket in rng.sample(tickets, int(len(tickets) * 0.02)):
        ticket["priority"] = rng.choice(["URGENT", "critical", "P1", "asap"])
        defect_counts["invalid_priority"] += 1

    # Inject empty subjects (~1%)
    for ticket in rng.sample(tickets, int(len(tickets) * 0.01)):
        ticket["subject"] = ""
        defect_counts["empty_subject"] += 1

    # Inject encoding issues (~2%)
    encoding_issues = [
        "Müller",  # UTF-8 that might get mangled
        "café",
        "naïve",
        "M\u00c3\u00bcller",  # Mojibake
        "caf\u00c3\u00a9",  # Mojibake
    ]
    for ticket in rng.sample(tickets, int(len(tickets) * 0.02)):
        bad_text = rng.choice(encoding_issues)
        ticket["body"] = f"{ticket['body']} Customer name: {bad_text}"
        defect_counts["encoding_issues"] += 1

    # Inject missing customer_id (~1%)
    for ticket in rng.sample(tickets, int(len(tickets) * 0.01)):
        ticket["customer_id"] = None
        defect_counts["missing_customer"] += 1

    # Shuffle tickets
    rng.shuffle(tickets)

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            for ticket in tickets:
                f.write(json.dumps(ticket) + "\n")

    print(f"Generated {len(tickets)} tickets for {n_customers} customers")
    print("\nInjected defects:")
    for defect, count in defect_counts.items():
        print(f"  - {defect}: {count}")

    return tickets


def get_test_data_path() -> Path:
    """Return the path to the test data file."""
    return Path(__file__).parent / "data" / "tickets_messy.jsonl"


def get_output_dir() -> Path:
    """Return the path to the output directory."""
    return Path(__file__).parent / "data"


if __name__ == "__main__":
    output = get_test_data_path()
    tickets = generate_messy_tickets(output_path=output)
    print(f"\nSaved to: {output}")

    # Print sample
    print("\nSample ticket:")
    print(json.dumps(tickets[0], indent=2))
