"""Generate messy export data for the G0 Data Detective lab.

This script creates a Parquet file with intentionally injected defects
for learners to discover during the lab exercise.
"""

import random
from datetime import timedelta
from pathlib import Path

import polars as pl
from faker import Faker

# Seed for reproducibility
SEED = 42
random.seed(SEED)
Faker.seed(SEED)
fake = Faker()


def generate_messy_export(
    n_rows: int = 2000,
    output_path: Path | None = None,
    defect_rate: float = 0.05,
) -> pl.DataFrame:
    """Generate a messy data export with intentional defects.

    Defects injected:
    - Duplicate IDs (~2%)
    - Null values in various columns (~5% in some columns)
    - Encoding issues in text fields (~2%)
    - Negative prices (~1%)
    - Excessive discounts > 40% (~1%)
    - Delivery before order (~1%)
    - Invalid emails (~1%)
    - Statistical outliers in totals (~2%)

    Args:
        n_rows: Number of rows to generate.
        output_path: Optional path to save the Parquet file.
        defect_rate: Base rate for defect injection.

    Returns:
        DataFrame with the messy export.
    """
    records = []
    rng = random.Random(SEED)

    # Track IDs for duplicate injection
    all_ids = []
    duplicate_ids = set()

    # Generate n_rows - some duplicates
    base_rows = int(n_rows * 0.98)

    regions = ["US", "EU", "UK", "APAC"]
    statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    tiers = ["bronze", "silver", "gold", "platinum"]
    categories = ["hiking", "camping", "climbing", "cycling", "skiing"]

    for i in range(base_rows):
        order_id = f"ORD-{i + 1:010d}"
        all_ids.append(order_id)

        # Random dates
        order_date = fake.date_time_between(start_date="-2y", end_date="now")
        delivery_date = order_date + timedelta(days=rng.randint(2, 14))

        # Base record
        record = {
            "id": order_id,
            "customer_id": f"CUST-{rng.randint(1, 500):08d}",
            "customer_name": fake.name(),
            "customer_email": fake.email(),
            "customer_region": rng.choice(regions),
            "customer_tier": rng.choice(tiers),
            "product_id": f"PROD-{rng.randint(1, 200):06d}",
            "product_name": f"{fake.company()} {rng.choice(categories).title()} Gear",
            "product_category": rng.choice(categories),
            "price": round(rng.uniform(20, 500), 2),
            "quantity": rng.randint(1, 5),
            "discount": round(rng.uniform(0, 0.3), 4),
            "total": 0,  # Calculated below
            "status": rng.choice(statuses),
            "created_at": order_date.isoformat(),
            "delivered_at": None,  # Set below based on status
        }

        # Calculate total
        record["total"] = round(record["price"] * record["quantity"] * (1 - record["discount"]), 2)

        # Only set delivered_at for delivered orders
        if record["status"] == "delivered":
            record["delivered_at"] = delivery_date.isoformat()
        else:
            record["delivered_at"] = None

        # Inject defects
        if rng.random() < defect_rate:
            defect_type = rng.choice(
                [
                    "null_email",
                    "null_delivery",
                    "encoding",
                    "negative_price",
                    "high_discount",
                    "bad_date",
                    "bad_email",
                    "outlier",
                ]
            )

            if defect_type == "null_email":
                record["customer_email"] = None
            elif defect_type == "null_delivery" and record["status"] == "delivered":
                record["delivered_at"] = None
            elif defect_type == "encoding":
                # Inject mojibake
                bad_names = [
                    "M\u00c3\u00bcller Outdoor GmbH",  # Müller with mojibake
                    "Caf\u00c3\u00a9 Equipment Co",  # Café with mojibake
                    "Stra\u00c3\u009fe Sports Ltd",  # Straße with mojibake
                    "Fjäll\ufffdven Nordic",  # With replacement char
                    "Sport\x00Tech Inc",  # With null char
                ]
                record["product_name"] = rng.choice(bad_names)
            elif defect_type == "negative_price":
                record["price"] = -abs(record["price"])
                record["total"] = round(
                    record["price"] * record["quantity"] * (1 - record["discount"]), 2
                )
            elif defect_type == "high_discount":
                record["discount"] = round(rng.uniform(0.45, 0.6), 4)
                record["total"] = round(
                    record["price"] * record["quantity"] * (1 - record["discount"]), 2
                )
            elif defect_type == "bad_date" and record["delivered_at"]:
                # Delivery before order
                bad_date = order_date - timedelta(days=rng.randint(1, 10))
                record["delivered_at"] = bad_date.isoformat()
            elif defect_type == "bad_email":
                bad_emails = ["notanemail", "missing@domain", "no.at.sign.com", ""]
                record["customer_email"] = rng.choice(bad_emails)
            elif defect_type == "outlier":
                # Extreme total (10x normal)
                record["total"] = round(record["total"] * rng.uniform(10, 20), 2)

        records.append(record)

    # Add duplicate rows (~2%)
    n_duplicates = int(n_rows * 0.02)
    for _ in range(n_duplicates):
        # Pick a random existing ID to duplicate
        dup_id = rng.choice(all_ids[:100])  # From first 100 IDs
        duplicate_ids.add(dup_id)

        # Find original record
        original = next((r for r in records if r["id"] == dup_id), None)
        if original:
            # Create near-duplicate (same ID, slightly different data)
            dup_record = original.copy()
            dup_record["quantity"] = rng.randint(1, 5)  # Slightly different
            records.append(dup_record)

    # Create DataFrame
    df = pl.DataFrame(records)

    # Add some nulls in specific columns
    df = df.with_columns(
        pl.when(pl.lit(True).map_elements(lambda _: rng.random() < 0.05, return_dtype=pl.Boolean))
        .then(None)
        .otherwise(pl.col("customer_tier"))
        .alias("customer_tier")
    )

    # Shuffle rows so duplicates aren't at the end
    df = df.sample(fraction=1.0, seed=SEED, shuffle=True)

    # Save if path provided
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.write_parquet(output_path)

    return df


def get_test_data_path() -> Path:
    """Return the path to the test data file."""
    return Path(__file__).parent / "data" / "messy_export.parquet"


if __name__ == "__main__":
    output = get_test_data_path()
    df = generate_messy_export(output_path=output)
    print(f"Generated messy export with {df.height} rows")
    print(f"Saved to: {output}")

    # Print summary of injected defects
    print("\nInjected defects:")
    print(f"  - Null emails: {df['customer_email'].null_count()}")
    print(f"  - Duplicate IDs: {df.filter(pl.col('id').is_duplicated()).height}")
    print(f"  - Negative prices: {df.filter(pl.col('price') < 0).height}")
    print(f"  - High discounts: {df.filter(pl.col('discount') > 0.4).height}")
