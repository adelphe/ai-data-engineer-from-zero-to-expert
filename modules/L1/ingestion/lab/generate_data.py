"""Generate test data for Lab 1.2.

This script generates a JSONL file of tickets for ingestion testing.
"""

import json
from pathlib import Path

from datasets.generators.config import GeneratorConfig
from datasets.generators.entities import SupportTicketGenerator


def generate_ingestion_data(output_dir: Path, num_customers: int = 50) -> Path:
    """Generate ticket data for the ingestion lab.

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
        inject_defects=False,
    )

    # Generate tickets
    generator = SupportTicketGenerator(config, customer_ids)
    tickets = list(generator.generate())

    # Save to JSONL
    output_path = output_dir / "tickets_ingestion.jsonl"
    with open(output_path, "w") as f:
        for ticket in tickets:
            f.write(json.dumps(ticket) + "\n")

    print(f"Generated {len(tickets)} tickets")
    print(f"Saved to: {output_path}")

    return output_path


if __name__ == "__main__":
    data_dir = Path(__file__).parent.parent.parent.parent.parent / "data"
    generate_ingestion_data(data_dir)
