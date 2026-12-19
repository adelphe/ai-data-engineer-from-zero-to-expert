"""CLI for Northpeak data generation.

Usage:
    aide-generate --scale=small
    aide-generate --scale=medium --no-defects
    aide-generate --scale=large --seed=123
"""

import json
import time
from pathlib import Path

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .base import GeneratorResult, compute_records_checksum
from .config import GeneratorConfig, Scale
from .entities import (
    ArticleGenerator,
    CustomerGenerator,
    DriveFileGenerator,
    MetricGenerator,
    OrderGenerator,
    ProductGenerator,
    StoreGenerator,
    SupportTicketGenerator,
    WikiPageGenerator,
)

app = typer.Typer(help="Generate Northpeak Outfitters data")
console = Console()


def save_jsonl(records: list[dict], path: Path) -> None:
    """Save records to JSONL format."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        for record in records:
            f.write(json.dumps(record, default=str) + "\n")


def save_json(records: list[dict], path: Path) -> None:
    """Save records to JSON format."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(records, f, indent=2, default=str)


@app.command()
def generate(
    scale: Scale = typer.Option(Scale.SMALL, help="Data scale: small, medium, or large"),
    seed: int = typer.Option(42, help="Random seed for reproducibility"),
    output_dir: Path = typer.Option(Path("datasets/generated"), help="Output directory"),
    inject_defects: bool = typer.Option(True, "--defects/--no-defects", help="Inject defects"),
) -> None:
    """Generate Northpeak Outfitters data."""
    config = GeneratorConfig(
        scale=scale,
        seed=seed,
        output_dir=output_dir,
        inject_defects=inject_defects,
    )

    console.print("\n[bold blue]Generating Northpeak data[/bold blue]")
    console.print(f"  Scale: {scale.value}")
    console.print(f"  Seed: {seed}")
    console.print(f"  Defects: {'enabled' if inject_defects else 'disabled'}")
    console.print(f"  Output: {output_dir}\n")

    results: list[GeneratorResult] = []
    checksums: dict[str, str] = {}

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        # Generate independent entities first
        task = progress.add_task("Generating products...", total=None)
        start = time.time()
        products = list(ProductGenerator(config).generate())
        save_jsonl(products, output_dir / "products.jsonl")
        checksums["products"] = compute_records_checksum(products)
        results.append(
            GeneratorResult(
                entity="products",
                record_count=len(products),
                output_path=output_dir / "products.jsonl",
                checksum=checksums["products"],
                generation_time=time.time() - start,
            )
        )
        product_ids = [p["id"] for p in products]
        progress.update(task, description=f"Generated {len(products)} products")

        progress.update(task, description="Generating stores...")
        start = time.time()
        stores = list(StoreGenerator(config).generate())
        save_jsonl(stores, output_dir / "stores.jsonl")
        checksums["stores"] = compute_records_checksum(stores)
        results.append(
            GeneratorResult(
                entity="stores",
                record_count=len(stores),
                output_path=output_dir / "stores.jsonl",
                checksum=checksums["stores"],
                generation_time=time.time() - start,
            )
        )
        store_ids = [s["id"] for s in stores]

        progress.update(task, description="Generating customers...")
        start = time.time()
        customers = list(CustomerGenerator(config).generate())
        save_jsonl(customers, output_dir / "customers.jsonl")
        checksums["customers"] = compute_records_checksum(customers)
        results.append(
            GeneratorResult(
                entity="customers",
                record_count=len(customers),
                output_path=output_dir / "customers.jsonl",
                checksum=checksums["customers"],
                generation_time=time.time() - start,
            )
        )
        customer_ids = [c["id"] for c in customers]

        # Generate dependent entities
        progress.update(task, description="Generating orders...")
        start = time.time()
        order_gen = OrderGenerator(config, customer_ids, product_ids, store_ids)
        orders = list(order_gen.generate())
        save_jsonl(orders, output_dir / "orders.jsonl")
        checksums["orders"] = compute_records_checksum(orders)
        results.append(
            GeneratorResult(
                entity="orders",
                record_count=len(orders),
                output_path=output_dir / "orders.jsonl",
                checksum=checksums["orders"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="Generating support tickets...")
        start = time.time()
        ticket_gen = SupportTicketGenerator(config, customer_ids)
        tickets = list(ticket_gen.generate())
        save_jsonl(tickets, output_dir / "tickets.jsonl")
        checksums["tickets"] = compute_records_checksum(tickets)
        results.append(
            GeneratorResult(
                entity="tickets",
                record_count=len(tickets),
                output_path=output_dir / "tickets.jsonl",
                checksum=checksums["tickets"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="Generating articles...")
        start = time.time()
        articles = list(ArticleGenerator(config).generate())
        save_jsonl(articles, output_dir / "articles.jsonl")
        checksums["articles"] = compute_records_checksum(articles)
        results.append(
            GeneratorResult(
                entity="articles",
                record_count=len(articles),
                output_path=output_dir / "articles.jsonl",
                checksum=checksums["articles"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="Generating wiki pages...")
        start = time.time()
        wiki_pages = list(WikiPageGenerator(config).generate())
        save_jsonl(wiki_pages, output_dir / "wiki_pages.jsonl")
        checksums["wiki_pages"] = compute_records_checksum(wiki_pages)
        results.append(
            GeneratorResult(
                entity="wiki_pages",
                record_count=len(wiki_pages),
                output_path=output_dir / "wiki_pages.jsonl",
                checksum=checksums["wiki_pages"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="Generating drive files...")
        start = time.time()
        drive_files = list(DriveFileGenerator(config).generate())
        save_jsonl(drive_files, output_dir / "drive_files.jsonl")
        checksums["drive_files"] = compute_records_checksum(drive_files)
        results.append(
            GeneratorResult(
                entity="drive_files",
                record_count=len(drive_files),
                output_path=output_dir / "drive_files.jsonl",
                checksum=checksums["drive_files"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="Generating metrics...")
        start = time.time()
        metrics = list(MetricGenerator(config).generate())
        save_json(metrics, output_dir / "semantic_layer.json")
        checksums["metrics"] = compute_records_checksum(metrics)
        results.append(
            GeneratorResult(
                entity="metrics",
                record_count=len(metrics),
                output_path=output_dir / "semantic_layer.json",
                checksum=checksums["metrics"],
                generation_time=time.time() - start,
            )
        )

        progress.update(task, description="[green]Generation complete!")

    # Save checksums
    checksum_path = output_dir / "checksums.json"
    with open(checksum_path, "w") as f:
        json.dump(
            {
                "scale": scale.value,
                "seed": seed,
                "checksums": checksums,
            },
            f,
            indent=2,
        )

    # Print summary
    table = Table(title="Generation Summary")
    table.add_column("Entity", style="cyan")
    table.add_column("Records", justify="right")
    table.add_column("Time (s)", justify="right")
    table.add_column("Checksum", style="dim")

    total_records = 0
    total_time = 0.0
    for result in results:
        table.add_row(
            result.entity,
            str(result.record_count),
            f"{result.generation_time:.2f}",
            result.checksum[:12] + "...",
        )
        total_records += result.record_count
        total_time += result.generation_time

    table.add_section()
    table.add_row("TOTAL", str(total_records), f"{total_time:.2f}", "")

    console.print(table)
    console.print(f"\nChecksums saved to {checksum_path}")


if __name__ == "__main__":
    app()
