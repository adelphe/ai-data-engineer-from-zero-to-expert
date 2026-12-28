"""Generate training data for Lab 2.1.

TODO(test_data_generation): Implement the generate_all_data function.

This script should generate:
- 500 tickets with timestamps over 6 months
- 1000 customer feature snapshots (computed at different times)
- Labels from 3 raters for each ticket
- Resolution responses (good and bad versions) for DPO
"""

from datetime import datetime
import random

import polars as pl


def generate_all_data(seed: int = 42) -> dict[str, pl.DataFrame]:
    """Generate all data needed for the lab.

    Args:
        seed: Random seed for reproducibility.

    Returns:
        Dictionary with 'tickets', 'features', 'labels', 'resolutions' DataFrames.

    TODO: Implement this function to generate:
    - 500 tickets with ticket_id, customer_id, created_at, subject, body
    - 1000 customer feature snapshots with customer_id, computed_at, avg_resolution_hours, etc.
    - Labels from 3 raters (rater_a, rater_b, rater_c) for each ticket
    - Resolution pairs with query, good_response, bad_response
    """
    rng = random.Random(seed)

    # TODO: Generate 100 customer IDs
    n_customers = 100
    customer_ids = ...  # List of "CUST-0001", "CUST-0002", etc.

    # TODO: Generate tickets
    tickets = _generate_tickets(rng, customer_ids, n_tickets=500)

    # TODO: Generate customer features
    features = _generate_features(rng, customer_ids, n_snapshots=1000)

    # TODO: Generate labels from 3 raters
    labels = _generate_labels(rng, tickets)

    # TODO: Generate resolution pairs for DPO
    resolutions = _generate_resolutions(rng, tickets.head(100))

    return {
        "tickets": tickets,
        "features": features,
        "labels": labels,
        "resolutions": resolutions,
    }


def _generate_tickets(
    rng: random.Random,
    customer_ids: list[str],
    n_tickets: int,
) -> pl.DataFrame:
    """Generate support tickets.

    TODO: Create tickets with:
    - ticket_id: "TKT-000001" format
    - customer_id: random from customer_ids
    - created_at: datetime between Jan 1, 2024 and Jun 30, 2024
    - subject: one of the common support topics
    - body: description of the issue
    """
    raise NotImplementedError("Implement _generate_tickets")


def _generate_features(
    rng: random.Random,
    customer_ids: list[str],
    n_snapshots: int,
) -> pl.DataFrame:
    """Generate customer feature snapshots over time.

    TODO: Create feature snapshots with:
    - customer_id: random from customer_ids
    - computed_at: datetime (can be before, during, or after ticket period)
    - avg_resolution_hours: float
    - ticket_count: int
    - satisfaction_score: float 1-5
    - lifetime_value: float
    """
    raise NotImplementedError("Implement _generate_features")


def _generate_labels(
    rng: random.Random,
    tickets: pl.DataFrame,
) -> pl.DataFrame:
    """Generate labels from 3 raters.

    TODO: Create labels with:
    - ticket_id: from tickets
    - rater_a, rater_b, rater_c: category labels
    - Raters should agree ~70% of the time for realistic inter-rater agreement
    """
    raise NotImplementedError("Implement _generate_labels")


def _generate_resolutions(
    rng: random.Random,
    tickets: pl.DataFrame,
) -> pl.DataFrame:
    """Generate resolution responses for DPO training.

    TODO: Create resolution pairs with:
    - ticket_id: from tickets
    - query: the ticket subject + body
    - good_response: helpful, detailed response
    - bad_response: unhelpful, terse response
    """
    raise NotImplementedError("Implement _generate_resolutions")


if __name__ == "__main__":
    data = generate_all_data(seed=42)
    print(f"Generated {len(data['tickets'])} tickets")
    print(f"Generated {len(data['features'])} feature snapshots")
    print(f"Generated {len(data['labels'])} label sets")
    print(f"Generated {len(data['resolutions'])} resolution pairs")
