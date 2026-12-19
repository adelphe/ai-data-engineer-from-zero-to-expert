"""Entity generators for Northpeak Outfitters.

This module contains generators for all business entities:
- Products, stores, suppliers
- Customers, orders, returns, shipments
- Support tickets and chat messages
- Articles, wiki pages, drive files, emails
- Metrics and semantic layer definitions
"""

import contextlib
import uuid
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from .base import BaseGenerator
from .config import (
    BASE_COUNTS,
    CATEGORIES,
    CUSTOMER_TIERS,
    REGIONS,
    TICKET_LABELS,
    GeneratorConfig,
)


class ProductGenerator(BaseGenerator):
    """Generate product catalog data."""

    @property
    def entity_name(self) -> str:
        return "products"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate product records."""
        count = self.config.get_count(BASE_COUNTS["products"])

        brands = [
            "NorthPeak",
            "Summit Gear",
            "TrailMaster",
            "Alpine Pro",
            "Wilderness Co",
            "OutdoorX",
            "Peak Performance",
            "Mountain Elite",
        ]

        for i in range(count):
            product_id = f"PROD-{i + 1:06d}"
            category = self.random_choice(CATEGORIES)
            brand = self.random_choice(brands)

            # Base price with some variance
            base_price = self.random_float(10.0, 500.0)
            cost = base_price * self.random_float(0.3, 0.6)

            record = {
                "id": product_id,
                "name": f"{brand} {self.faker.word().title()} {category.split()[0]}",
                "category": category,
                "brand": brand,
                "price": round(base_price, 2),
                "cost": round(cost, 2),
                "weight_kg": round(self.random_float(0.1, 20.0), 2),
                "stock_quantity": self.random_int(0, 500),
                "created_at": self.random_date(
                    date(2020, 1, 1), self.config.start_date
                ).isoformat(),
                "is_active": self.random.random() > 0.1,
            }

            # Inject defects
            if self.should_inject_defect():
                defect_type = self.random_choice(
                    ["duplicate_id", "encoding_error", "invalid_price", "schema_drift"]
                )
                if defect_type == "encoding_error":
                    record["name"] = (
                        record["name"].encode("latin-1").decode("utf-8", errors="replace")
                    )
                elif defect_type == "invalid_price":
                    record["price"] = -abs(record["price"])  # Negative price
                elif defect_type == "schema_drift":
                    record["new_field"] = "unexpected"  # Schema drift

            yield record


class CustomerGenerator(BaseGenerator):
    """Generate customer data."""

    @property
    def entity_name(self) -> str:
        return "customers"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate customer records."""
        count = self.config.get_count(BASE_COUNTS["customers"])

        for i in range(count):
            customer_id = f"CUST-{i + 1:08d}"
            created_at = self.random_date(date(2020, 1, 1), self.config.start_date)

            record = {
                "id": customer_id,
                "name": self.faker.name(),
                "email": self.faker.email(),
                "region": self.random_choice(REGIONS),
                "tier": self.random_choice(CUSTOMER_TIERS),
                "created_at": created_at.isoformat(),
                "is_active": self.random.random() > 0.05,
            }

            # Inject defects - PII-like strings
            if self.should_inject_defect():
                defect_type = self.random_choice(["pii_ssn", "pii_credit_card"])
                if defect_type == "pii_ssn":
                    record["notes"] = f"SSN: {self.faker.ssn()}"
                elif defect_type == "pii_credit_card":
                    record["notes"] = f"CC: {self.faker.credit_card_number()}"

            yield record


class StoreGenerator(BaseGenerator):
    """Generate store data."""

    @property
    def entity_name(self) -> str:
        return "stores"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate store records."""
        count = BASE_COUNTS["stores"]  # Fixed number of stores

        store_types = ["flagship", "outlet", "standard", "warehouse"]

        for i in range(count):
            store_id = f"STORE-{i + 1:03d}"
            region = self.random_choice(REGIONS)

            yield {
                "id": store_id,
                "name": f"NorthPeak {self.faker.city()}",
                "region": region,
                "type": self.random_choice(store_types),
                "address": self.faker.address(),
                "opened_date": self.random_date(date(2015, 1, 1), date(2023, 1, 1)).isoformat(),
                "is_active": True,
            }


class OrderGenerator(BaseGenerator):
    """Generate order data."""

    def __init__(
        self,
        config: GeneratorConfig,
        customer_ids: list[str],
        product_ids: list[str],
        store_ids: list[str],
    ) -> None:
        super().__init__(config)
        self.customer_ids = customer_ids
        self.product_ids = product_ids
        self.store_ids = store_ids

    @property
    def entity_name(self) -> str:
        return "orders"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate order records with line items."""
        count = self.config.get_count(BASE_COUNTS["orders"])
        end_date = self.config.start_date + timedelta(days=self.config.months * 30)

        statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled", "returned"]

        for i in range(count):
            order_id = f"ORD-{i + 1:010d}"
            order_date = self.random_datetime(
                datetime.combine(self.config.start_date, datetime.min.time()),
                datetime.combine(end_date, datetime.min.time()),
            )

            # Generate 1-5 items per order
            num_items = self.random_int(1, 5)
            items = []
            total = 0.0

            for _j in range(num_items):
                product_id = self.random_choice(self.product_ids)
                quantity = self.random_int(1, 3)
                unit_price = self.random_float(10.0, 300.0)
                discount = self.random_float(0, 0.2) if self.random.random() > 0.7 else 0

                # Inject defect: excessive discount
                if self.should_inject_defect() and discount > 0:
                    discount = 0.5  # 50% discount violates business rule

                line_total = quantity * unit_price * (1 - discount)
                total += line_total

                items.append(
                    {
                        "product_id": product_id,
                        "quantity": quantity,
                        "unit_price": round(unit_price, 2),
                        "discount": round(discount, 4),
                        "line_total": round(line_total, 2),
                    }
                )

            status = self.random_choice(statuses)

            record = {
                "id": order_id,
                "customer_id": self.random_choice(self.customer_ids),
                "store_id": self.random_choice(self.store_ids),
                "items": items,
                "total": round(total, 2),
                "status": status,
                "created_at": order_date.isoformat(),
                "updated_at": (order_date + timedelta(hours=self.random_int(1, 72))).isoformat(),
            }

            # Inject defect: delivery before order
            if self.should_inject_defect() and status == "delivered":
                record["delivered_at"] = (order_date - timedelta(days=1)).isoformat()

            yield record


class SupportTicketGenerator(BaseGenerator):
    """Generate support ticket data."""

    def __init__(self, config: GeneratorConfig, customer_ids: list[str]) -> None:
        super().__init__(config)
        self.customer_ids = customer_ids

    @property
    def entity_name(self) -> str:
        return "tickets"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate support ticket records."""
        count = self.config.get_count(BASE_COUNTS["tickets"])
        end_date = self.config.start_date + timedelta(days=self.config.months * 30)

        statuses = ["open", "in_progress", "resolved", "closed"]
        priorities = ["low", "medium", "high", "urgent"]

        subjects = [
            "Where is my order?",
            "Return request",
            "Product defect",
            "Shipping delay",
            "Wrong item received",
            "Refund not processed",
            "Account access issue",
            "Size exchange",
            "Warranty claim",
            "Price match request",
        ]

        for i in range(count):
            ticket_id = f"TKT-{i + 1:08d}"
            created_at = self.random_datetime(
                datetime.combine(self.config.start_date, datetime.min.time()),
                datetime.combine(end_date, datetime.min.time()),
            )

            labels = self.random_sample(TICKET_LABELS, self.random_int(1, 3))

            record = {
                "id": ticket_id,
                "customer_id": self.random_choice(self.customer_ids),
                "subject": self.random_choice(subjects),
                "body": self.faker.paragraph(nb_sentences=3),
                "labels": labels,
                "status": self.random_choice(statuses),
                "priority": self.random_choice(priorities),
                "created_at": created_at.isoformat(),
                "updated_at": (created_at + timedelta(hours=self.random_int(1, 168))).isoformat(),
            }

            yield record


class ArticleGenerator(BaseGenerator):
    """Generate help center article data."""

    @property
    def entity_name(self) -> str:
        return "articles"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate article records."""
        count = self.config.get_count(BASE_COUNTS["articles"])

        formats = ["html", "pdf", "md", "docx"]
        categories = [
            "Getting Started",
            "Orders & Shipping",
            "Returns & Refunds",
            "Product Guides",
            "Account Help",
            "Warranty & Repairs",
        ]

        for i in range(count):
            article_id = f"ART-{i + 1:05d}"
            fmt = self.random_choice(formats)
            updated_at = self.random_date(
                self.config.start_date,
                self.config.start_date + timedelta(days=self.config.months * 30),
            )

            content = self.faker.paragraphs(nb=5)

            # Inject defect: empty content (week 9 incident)
            if self.should_inject_defect():
                defect_type = self.random_choice(["empty_content", "broken_html", "stale"])
                if defect_type == "empty_content":
                    content = []
                elif defect_type == "broken_html" and fmt == "html":
                    content = ["<div><p>Unclosed tag"]
                elif defect_type == "stale":
                    updated_at = date(2020, 1, 1)  # Very old

            record = {
                "id": article_id,
                "title": f"How to {self.faker.bs()}",
                "category": self.random_choice(categories),
                "content": "\n\n".join(content) if isinstance(content, list) else content,
                "format": fmt,
                "author": self.faker.name(),
                "updated_at": updated_at.isoformat(),
                "is_published": self.random.random() > 0.1,
            }

            yield record


class WikiPageGenerator(BaseGenerator):
    """Generate internal wiki page data."""

    @property
    def entity_name(self) -> str:
        return "wiki_pages"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate wiki page records."""
        count = self.config.get_count(BASE_COUNTS["wiki_pages"])

        spaces = ["Engineering", "Product", "Marketing", "Sales", "HR", "Finance", "Legal"]
        permission_levels = ["public", "internal", "restricted", "confidential"]

        for i in range(count):
            page_id = f"WIKI-{i + 1:06d}"
            space = self.random_choice(spaces)
            created_at = self.random_date(date(2021, 1, 1), self.config.start_date)

            permissions = {
                "level": self.random_choice(permission_levels),
                "groups": [space.lower()],
            }

            # Week 22 incident: permission change for HR
            if self.should_inject_defect() and space == "HR":
                permissions["level"] = "public"  # Wrong permission
                permissions["changed_at"] = (
                    self.config.start_date + timedelta(weeks=22)
                ).isoformat()

            record = {
                "id": page_id,
                "title": f"{space} - {self.faker.catch_phrase()}",
                "space": space,
                "content": self.faker.paragraphs(nb=3),
                "author": self.faker.name(),
                "permissions": permissions,
                "created_at": created_at.isoformat(),
                "updated_at": self.random_date(created_at, date.today()).isoformat(),
            }

            yield record


class DriveFileGenerator(BaseGenerator):
    """Generate drive file metadata."""

    @property
    def entity_name(self) -> str:
        return "drive_files"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate drive file records."""
        count = self.config.get_count(BASE_COUNTS["drive_files"])

        folders = ["/shared", "/marketing", "/sales", "/hr", "/finance", "/legal", "/product"]
        file_types = ["pdf", "docx", "xlsx", "pptx", "txt", "csv"]

        for _i in range(count):
            file_id = f"FILE-{uuid.uuid4().hex[:12].upper()}"
            folder = self.random_choice(folders)
            file_type = self.random_choice(file_types)
            created_at = self.random_date(date(2021, 1, 1), self.config.start_date)

            record = {
                "id": file_id,
                "name": f"{self.faker.word()}_{self.faker.word()}.{file_type}",
                "path": f"{folder}/{self.faker.word()}",
                "size_bytes": self.random_int(1000, 10_000_000),
                "mime_type": f"application/{file_type}",
                "owner": self.faker.email(),
                "permissions": self.random_sample(
                    ["read", "write", "admin"], self.random_int(1, 3)
                ),
                "created_at": created_at.isoformat(),
                "updated_at": self.random_date(created_at, date.today()).isoformat(),
            }

            yield record


class SupplierGenerator(BaseGenerator):
    """Generate supplier data with intentional encoding defects.

    This generator creates supplier records for the 0.2 lab on robust file reading.
    It intentionally injects:
    - UTF-8/Latin-1 encoding mix (accented characters)
    - Bad lines (truncated, extra fields, empty lines)
    - Various CSV edge cases (quoted fields with commas, newlines in fields)
    """

    @property
    def entity_name(self) -> str:
        return "suppliers"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate supplier records."""
        count = self.config.get_count(BASE_COUNTS.get("suppliers", 50))

        countries_with_accents = [
            ("Österreich", "Austria"),
            ("België", "Belgium"),
            ("Česká republika", "Czech Republic"),
            ("Danmark", "Denmark"),
            ("España", "Spain"),
            ("Suomi", "Finland"),
            ("France", "France"),
            ("Deutschland", "Germany"),
            ("Ελλάδα", "Greece"),
            ("Magyarország", "Hungary"),
            ("Italia", "Italy"),
            ("日本", "Japan"),
            ("México", "Mexico"),
            ("Norge", "Norway"),
            ("Polska", "Poland"),
            ("Portugal", "Portugal"),
            ("România", "Romania"),
            ("Sverige", "Sweden"),
            ("Türkiye", "Turkey"),
            ("中国", "China"),
        ]

        contact_domains = [
            "supplier.com",
            "outdoor-mfg.eu",
            "textiles.de",
            "equipment.co.uk",
            "imports.fr",
        ]

        for i in range(count):
            supplier_id = f"SUP-{i + 1:04d}"
            country_local, country_english = self.random_choice(countries_with_accents)

            # Build base record
            contact_name = self.faker.name()
            company_name = f"{self.faker.company()} {self.random_choice(['GmbH', 'Ltd', 'SRL', 'SA', 'Inc', 'Co'])}"

            record = {
                "id": supplier_id,
                "company_name": company_name,
                "country": country_local,
                "country_code": country_english[:2].upper(),
                "contact_name": contact_name,
                "contact_email": f"{contact_name.lower().replace(' ', '.')}@{self.random_choice(contact_domains)}",
                "lead_time_days": self.random_int(7, 90),
                "min_order_value": self.random_int(500, 10000),
                "rating": round(self.random_float(2.5, 5.0), 1),
                "is_active": self.random.random() > 0.1,
                "notes": self.faker.sentence(),
            }

            # Inject encoding defects
            if self.should_inject_defect():
                defect_type = self.random_choice(
                    [
                        "latin1_encoding",
                        "mixed_encoding",
                        "control_chars",
                    ]
                )
                if defect_type == "latin1_encoding":
                    # Simulate Latin-1 encoded text read as UTF-8
                    with contextlib.suppress(UnicodeDecodeError, UnicodeEncodeError):
                        record["company_name"] = (
                            record["company_name"].encode("utf-8").decode("latin-1")
                        )
                elif defect_type == "mixed_encoding":
                    # Add characters that look garbled
                    record["notes"] = "Lieferung nach Mönchengladbach".encode("latin-1").decode(
                        "utf-8", errors="replace"
                    )
                elif defect_type == "control_chars":
                    # Add problematic control characters
                    record["notes"] = "Note\x00with\x1fnull\x7fchars"

            yield record

    def generate_csv_file(self, path: Path, inject_line_errors: bool = True) -> int:
        """Generate a CSV file with optional line-level errors.

        Args:
            path: Output file path
            inject_line_errors: Whether to inject bad lines for testing

        Returns:
            Number of records written
        """

        records = list(self.generate())

        # Inject line-level errors for the lab
        bad_lines: list[tuple[int, str]] = []
        if inject_line_errors and self.config.inject_defects:
            # Add some bad lines at specific positions
            bad_lines = [
                (5, "SUP-BAD1,Missing fields"),  # Missing fields
                (
                    12,
                    "SUP-BAD2,Company Name,Country,Code,Name,Email,30,1000,4.5,true,Note,ExtraField",
                ),  # Extra field
                (20, ""),  # Empty line
                (25, 'SUP-BAD3,Company with "unescaped quotes,Country'),  # Malformed quotes
                (30, "SUP-BAD4,Truncated li"),  # Truncated line
            ]

        with open(path, "w", encoding="utf-8", newline="") as f:
            # Write header
            f.write(
                "id,company_name,country,country_code,contact_name,contact_email,lead_time_days,min_order_value,rating,is_active,notes\n"
            )

            line_num = 1
            bad_line_dict = dict(bad_lines)

            for i, record in enumerate(records):
                # Check if we should inject a bad line before this record
                if i in bad_line_dict:
                    f.write(bad_line_dict[i] + "\n")
                    line_num += 1

                # Write the actual record
                values = [
                    str(record["id"]),
                    f'"{record["company_name"]}"'
                    if "," in record["company_name"]
                    else record["company_name"],
                    f'"{record["country"]}"',
                    record["country_code"],
                    f'"{record["contact_name"]}"',
                    record["contact_email"],
                    str(record["lead_time_days"]),
                    str(record["min_order_value"]),
                    str(record["rating"]),
                    str(record["is_active"]).lower(),
                    f'"{record["notes"]}"' if record["notes"] else "",
                ]
                f.write(",".join(values) + "\n")
                line_num += 1

        return len(records)


class MetricGenerator(BaseGenerator):
    """Generate semantic layer metric definitions."""

    @property
    def entity_name(self) -> str:
        return "metrics"

    def generate(self) -> Iterator[dict[str, Any]]:
        """Generate metric definition records with deliberate conflicts."""
        # These are fixed definitions, not scaled
        metrics = [
            # Revenue - two conflicting definitions
            {
                "name": "revenue",
                "definition": "Sum of all order totals",
                "formula": "SUM(orders.total)",
                "owner": "finance",
                "authoritative_table": "orders",
                "version": 1,
            },
            {
                "name": "revenue",
                "definition": "Sum of delivered order totals only",
                "formula": "SUM(orders.total) WHERE status = 'delivered'",
                "owner": "sales",
                "authoritative_table": "orders_delivered",
                "version": 2,
            },
            # Active customer - three conflicting definitions
            {
                "name": "active_customer",
                "definition": "Customer with order in last 30 days",
                "formula": "COUNT(DISTINCT customer_id) WHERE order_date > NOW() - 30d",
                "owner": "marketing",
                "authoritative_table": "customers",
                "version": 1,
            },
            {
                "name": "active_customer",
                "definition": "Customer with order in last 90 days",
                "formula": "COUNT(DISTINCT customer_id) WHERE order_date > NOW() - 90d",
                "owner": "sales",
                "authoritative_table": "customers_90d",
                "version": 2,
            },
            {
                "name": "active_customer",
                "definition": "Customer with login in last 30 days",
                "formula": "COUNT(DISTINCT customer_id) WHERE last_login > NOW() - 30d",
                "owner": "product",
                "authoritative_table": "user_sessions",
                "version": 3,
            },
            # Net margin - definition change (week 17 incident)
            {
                "name": "net_margin",
                "definition": "Revenue minus cost divided by revenue",
                "formula": "(SUM(total) - SUM(cost)) / SUM(total)",
                "owner": "finance",
                "authoritative_table": "orders",
                "version": 1,
                "deprecated_at": (self.config.start_date + timedelta(weeks=17)).isoformat(),
            },
            {
                "name": "net_margin",
                "definition": "Revenue minus all costs (including shipping) divided by revenue",
                "formula": "(SUM(total) - SUM(cost) - SUM(shipping_cost)) / SUM(total)",
                "owner": "finance",
                "authoritative_table": "orders_v2",
                "version": 2,
                "effective_from": (self.config.start_date + timedelta(weeks=17)).isoformat(),
            },
        ]

        yield from metrics
