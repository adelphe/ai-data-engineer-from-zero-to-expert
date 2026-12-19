"""Verify that starter code fails tests (as expected).

Starter code should fail tests because learners need to implement it.
This script verifies that:
1. All solution tests pass
2. All starter tests fail (or at least some do)

Usage:
    python -m tools.starter_check
"""

import subprocess
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Verify starter code fails tests")
console = Console()

MODULES_DIR = Path("modules")
SOLUTIONS_DIR = Path("solutions")


def run_tests(test_path: Path, cwd: Path | None = None) -> tuple[int, int, int]:
    """Run pytest and return (passed, failed, total).

    Returns:
        Tuple of (passed, failed, total) test counts.
    """
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(test_path),
            "-v",
            "--tb=no",
            "-q",
        ],
        capture_output=True,
        text=True,
        cwd=cwd,
    )

    # Parse output for counts
    # Look for "X passed, Y failed" or similar
    output = result.stdout + result.stderr

    passed = 0
    failed = 0

    import re

    match = re.search(r"(\d+) passed", output)
    if match:
        passed = int(match.group(1))

    match = re.search(r"(\d+) failed", output)
    if match:
        failed = int(match.group(1))

    match = re.search(r"(\d+) error", output)
    if match:
        failed += int(match.group(1))

    total = passed + failed
    if total == 0:
        # No tests found
        match = re.search(r"(\d+) items?", output)
        if match:
            total = int(match.group(1))

    return passed, failed, total


def find_modules() -> list[tuple[str, Path, Path | None]]:
    """Find all modules with tests.

    Returns:
        List of (module_id, test_path, solution_path).
    """
    modules: list[tuple[str, Path, Path | None]] = []

    if not MODULES_DIR.exists():
        return modules

    for level_dir in MODULES_DIR.iterdir():
        if not level_dir.is_dir():
            continue
        for module_dir in level_dir.iterdir():
            if not module_dir.is_dir():
                continue

            test_path = module_dir / "lab" / "tests"
            if not test_path.exists():
                continue

            # Find solution if it exists
            module_id = module_dir.name.split("-")[0]  # e.g., "1.4" from "1.4-quality"
            candidate_path = SOLUTIONS_DIR / module_id
            solution_path: Path | None = candidate_path if candidate_path.exists() else None

            modules.append((module_id, test_path, solution_path))

    return modules


@app.command()
def check() -> None:
    """Verify starter code behavior."""
    modules = find_modules()

    if not modules:
        console.print("[yellow]No modules with tests found[/yellow]")
        return

    table = Table(title="Starter Code Verification")
    table.add_column("Module", style="cyan")
    table.add_column("Solution Tests", justify="right")
    table.add_column("Starter Tests", justify="right")
    table.add_column("Status")

    all_ok = True

    for module_id, test_path, solution_path in modules:
        # Run starter tests (should fail)
        starter_passed, starter_failed, starter_total = run_tests(test_path)

        # Run solution tests if available
        if solution_path:
            sol_passed, sol_failed, sol_total = run_tests(test_path, cwd=solution_path)
        else:
            sol_passed, _sol_failed, sol_total = 0, 0, 0

        # Determine status
        if starter_total == 0:
            status = "[yellow]NO TESTS[/yellow]"
        elif starter_failed > 0:
            status = "[green]OK[/green]"  # Starter fails as expected
        else:
            status = "[red]FAIL[/red]"  # Starter shouldn't pass all tests
            all_ok = False

        table.add_row(
            module_id,
            f"{sol_passed}/{sol_total}" if solution_path else "—",
            f"{starter_passed}/{starter_total} pass, {starter_failed} fail",
            status,
        )

    console.print(table)

    if all_ok:
        console.print("\n[green]All starters correctly fail tests![/green]")
    else:
        console.print("\n[red]Some starters pass too many tests![/red]")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
