"""Generate test data for Lab 1.1.

This script generates support ticket data for the leakage-free dataset lab.
"""

import json
from pathlib import Path

from datasets.generators.config import GeneratorConfig
from datasets.generators.entities import SupportTicketGenerator


def generate_ticket_data(output_dir: Path, num_customers: int = 100) -> Path:
    """Generate support ticket data for the lab.

    Args:
        output_dir: Directory to save the data.
        num_customers: Number of unique customers.

    Returns:
        Path to the generated JSONL file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Create customer IDs
    customer_ids = [f"CUST-{i:08d}" for i in range(1, num_customers + 1)]

    # Configure generator
    config = GeneratorConfig(
        scale="small",
        seed=42,
        inject_defects=False,  # Clean data for this lab
    )

    # Generate tickets
    generator = SupportTicketGenerator(config, customer_ids)
    tickets = list(generator.generate())

    # Save to JSONL
    output_path = output_dir / "tickets.jsonl"
    with open(output_path, "w") as f:
        for ticket in tickets:
            f.write(json.dumps(ticket) + "\n")

    print(f"Generated {len(tickets)} tickets for {num_customers} customers")
    print(f"Saved to: {output_path}")

    return output_path


if __name__ == "__main__":
    # Default output location
    data_dir = Path(__file__).parent.parent.parent.parent.parent / "data"
    generate_ticket_data(data_dir)
