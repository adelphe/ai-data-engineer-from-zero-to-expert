"""Generate training data for Lab 2.1.

This script generates:
- 500 tickets with timestamps over 6 months
- 1000 customer feature snapshots
- Labels from 3 raters
- Resolution data for DPO pairs
"""

from datetime import date, datetime, timedelta
import random
from typing import Any

import polars as pl


def generate_all_data(seed: int = 42) -> dict[str, pl.DataFrame]:
    """Generate all data needed for the lab.

    Args:
        seed: Random seed for reproducibility.

    Returns:
        Dictionary with 'tickets', 'features', 'labels', 'resolutions' DataFrames.
    """
    rng = random.Random(seed)

    # Generate customers
    n_customers = 100
    customer_ids = [f"CUST-{i:04d}" for i in range(1, n_customers + 1)]

    # Generate tickets
    tickets = _generate_tickets(rng, customer_ids, n_tickets=500)

    # Generate customer features
    features = _generate_features(rng, customer_ids, n_snapshots=1000)

    # Generate labels
    labels = _generate_labels(rng, tickets)

    # Generate resolutions for DPO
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
    """Generate support tickets."""
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 6, 30)

    subjects = [
        "Order not received",
        "Request for refund",
        "Size exchange needed",
        "Product defect reported",
        "Shipping delay inquiry",
        "Payment issue",
        "Account access problem",
        "Warranty claim",
        "Price match request",
        "Discount code not working",
    ]

    bodies = [
        "I placed an order last week and haven't received it yet.",
        "I would like to request a full refund for my recent purchase.",
        "The item doesn't fit. Can I exchange it for a different size?",
        "The product arrived damaged. Please advise on next steps.",
        "My order shows as shipped but hasn't arrived. What's the status?",
        "My payment was declined but money was taken from my account.",
        "I can't log into my account. The password reset isn't working.",
        "My product stopped working within the warranty period.",
        "I found this item cheaper elsewhere. Can you match the price?",
        "The discount code SAVE20 isn't applying to my cart.",
    ]

    tickets = []
    for i in range(n_tickets):
        created = start_date + timedelta(
            days=rng.randint(0, (end_date - start_date).days),
            hours=rng.randint(0, 23),
            minutes=rng.randint(0, 59),
        )
        idx = rng.randint(0, len(subjects) - 1)

        tickets.append({
            "ticket_id": f"TKT-{i + 1:06d}",
            "customer_id": rng.choice(customer_ids),
            "created_at": created,
            "subject": subjects[idx],
            "body": bodies[idx],
        })

    return pl.DataFrame(tickets).sort("created_at")


def _generate_features(
    rng: random.Random,
    customer_ids: list[str],
    n_snapshots: int,
) -> pl.DataFrame:
    """Generate customer feature snapshots over time."""
    start_date = datetime(2023, 10, 1)  # Before ticket period
    end_date = datetime(2024, 7, 1)  # After ticket period

    features = []
    for _ in range(n_snapshots):
        computed_at = start_date + timedelta(
            days=rng.randint(0, (end_date - start_date).days),
            hours=rng.randint(0, 23),
        )

        features.append({
            "customer_id": rng.choice(customer_ids),
            "computed_at": computed_at,
            "avg_resolution_hours": round(rng.uniform(4, 72), 1),
            "ticket_count": rng.randint(0, 50),
            "satisfaction_score": round(rng.uniform(1, 5), 1),
            "lifetime_value": round(rng.uniform(50, 5000), 2),
        })

    return pl.DataFrame(features).sort("computed_at")


def _generate_labels(
    rng: random.Random,
    tickets: pl.DataFrame,
) -> pl.DataFrame:
    """Generate labels from 3 raters."""
    categories = ["shipping", "billing", "returns", "product", "account", "other"]

    # Assign "true" categories based on subject
    subject_to_category = {
        "Order not received": "shipping",
        "Request for refund": "returns",
        "Size exchange needed": "returns",
        "Product defect reported": "product",
        "Shipping delay inquiry": "shipping",
        "Payment issue": "billing",
        "Account access problem": "account",
        "Warranty claim": "product",
        "Price match request": "billing",
        "Discount code not working": "billing",
    }

    labels = []
    for row in tickets.iter_rows(named=True):
        true_category = subject_to_category.get(row["subject"], "other")

        # Raters agree ~70% of the time, with some variation
        rater_labels = []
        for _ in range(3):
            if rng.random() < 0.70:
                rater_labels.append(true_category)
            else:
                # Sometimes disagree
                rater_labels.append(rng.choice(categories))

        labels.append({
            "ticket_id": row["ticket_id"],
            "rater_a": rater_labels[0],
            "rater_b": rater_labels[1],
            "rater_c": rater_labels[2],
        })

    return pl.DataFrame(labels)


def _generate_resolutions(
    rng: random.Random,
    tickets: pl.DataFrame,
) -> pl.DataFrame:
    """Generate resolution responses for DPO training."""
    good_templates = [
        "I understand your concern about {topic}. Let me help you with that. {details}",
        "Thank you for reaching out about {topic}. Here's what we can do: {details}",
        "I'm sorry to hear about {topic}. I'll personally ensure this gets resolved. {details}",
    ]

    bad_templates = [
        "See our FAQ about {topic}.",
        "This is covered in our policy.",
        "Contact support for help with {topic}.",
    ]

    topics = {
        "Order not received": ("your missing order", "I'll check the tracking and expedite shipping if needed."),
        "Request for refund": ("your refund request", "I'll process this within 3-5 business days."),
        "Size exchange needed": ("the size exchange", "I'll send a prepaid return label right away."),
        "Product defect reported": ("the defective product", "We'll send a replacement immediately."),
        "Shipping delay inquiry": ("the shipping delay", "I'll contact our carrier for an update."),
    }

    resolutions = []
    for row in tickets.iter_rows(named=True):
        topic_info = topics.get(row["subject"], ("your issue", "We'll look into this promptly."))

        good_template = rng.choice(good_templates)
        good_response = good_template.format(topic=topic_info[0], details=topic_info[1])

        bad_template = rng.choice(bad_templates)
        bad_response = bad_template.format(topic=topic_info[0])

        resolutions.append({
            "ticket_id": row["ticket_id"],
            "query": f"{row['subject']}: {row['body']}",
            "good_response": good_response,
            "bad_response": bad_response,
        })

    return pl.DataFrame(resolutions)


if __name__ == "__main__":
    data = generate_all_data(seed=42)
    print(f"Generated {len(data['tickets'])} tickets")
    print(f"Generated {len(data['features'])} feature snapshots")
    print(f"Generated {len(data['labels'])} label sets")
    print(f"Generated {len(data['resolutions'])} resolution pairs")
