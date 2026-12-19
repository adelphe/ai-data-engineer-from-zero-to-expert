"""Checksum verification for generator determinism.

This module verifies that generators produce identical output for a given seed.
Run in CI to ensure reproducibility across environments.

Usage:
    python -m datasets.generators.checksum --verify
    python -m datasets.generators.checksum --update
"""

import json
from pathlib import Path

import typer
from rich.console import Console

from .cli import generate
from .config import Scale

app = typer.Typer(help="Verify generator determinism")
console = Console()

# Expected checksums for small scale with seed=42
# These are updated when generators change intentionally
EXPECTED_CHECKSUMS_PATH = Path("datasets/checksums.sha256")

DEFAULT_CHECKSUMS = {
    "scale": "small",
    "seed": 42,
    "checksums": {
        # Will be populated on first run with --update
    },
}


def load_expected_checksums() -> dict:
    """Load expected checksums from file."""
    if not EXPECTED_CHECKSUMS_PATH.exists():
        return DEFAULT_CHECKSUMS
    with open(EXPECTED_CHECKSUMS_PATH) as f:
        return json.load(f)


def save_expected_checksums(checksums: dict) -> None:
    """Save expected checksums to file."""
    EXPECTED_CHECKSUMS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(EXPECTED_CHECKSUMS_PATH, "w") as f:
        json.dump(checksums, f, indent=2)


@app.command()
def verify(
    output_dir: Path = typer.Option(Path("datasets/generated"), help="Output directory to check"),
) -> None:
    """Verify generator output matches expected checksums."""
    expected = load_expected_checksums()

    if not expected.get("checksums"):
        console.print("[yellow]No expected checksums found. Run with --update first.[/yellow]")
        raise typer.Exit(1)

    # Generate fresh data
    console.print("[blue]Generating data for verification...[/blue]")
    generate(
        scale=Scale(expected["scale"]),
        seed=expected["seed"],
        output_dir=output_dir,
        inject_defects=True,
    )

    # Load actual checksums
    actual_path = output_dir / "checksums.json"
    if not actual_path.exists():
        console.print(f"[red]Checksums file not found: {actual_path}[/red]")
        raise typer.Exit(1)

    with open(actual_path) as f:
        actual = json.load(f)

    # Compare
    mismatches = []
    for entity, expected_hash in expected["checksums"].items():
        actual_hash = actual["checksums"].get(entity)
        if actual_hash != expected_hash:
            mismatches.append(
                {
                    "entity": entity,
                    "expected": expected_hash,
                    "actual": actual_hash,
                }
            )

    if mismatches:
        console.print("\n[red]Checksum verification FAILED[/red]")
        for m in mismatches:
            console.print(f"  {m['entity']}:")
            console.print(f"    Expected: {m['expected']}")
            console.print(f"    Actual:   {m['actual']}")
        console.print("\nGenerators are not deterministic or have changed.")
        console.print("If intentional, run: python -m datasets.generators.checksum --update")
        raise typer.Exit(1)
    else:
        console.print("\n[green]Checksum verification PASSED[/green]")
        console.print("All generators are deterministic.")


@app.command()
def update(
    output_dir: Path = typer.Option(Path("datasets/generated"), help="Output directory"),
) -> None:
    """Update expected checksums after intentional generator changes."""
    console.print("[blue]Generating data and updating checksums...[/blue]")

    generate(
        scale=Scale.SMALL,
        seed=42,
        output_dir=output_dir,
        inject_defects=True,
    )

    # Load generated checksums
    actual_path = output_dir / "checksums.json"
    with open(actual_path) as f:
        actual = json.load(f)

    # Save as expected
    save_expected_checksums(actual)
    console.print(f"\n[green]Updated expected checksums in {EXPECTED_CHECKSUMS_PATH}[/green]")
    console.print("Don't forget to commit this file!")


if __name__ == "__main__":
    app()
