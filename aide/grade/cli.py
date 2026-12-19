"""Grader CLI implementation.

Usage:
    aide-grade test [MODULE]        # run tests, output grades/*.json
    aide-grade hint --module=M --tier=N  # show hint tier 1, 2, or 3
    aide-grade checkpoint MODULE    # install reference code for module
    aide-grade progress             # generate PROGRESS_REPORT.md
    aide-grade placement            # run placement test
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="AI Data Engineer course grader")
console = Console()

GRADES_DIR = Path("grades")
MODULES_DIR = Path("modules")
CHECKPOINTS_DIR = Path("checkpoints")
HINTS_DIR = Path("hints")


def find_module_path(module_id: str) -> Path | None:
    """Find the path to a module by ID."""
    # Search in modules directory
    for level_dir in MODULES_DIR.iterdir():
        if not level_dir.is_dir():
            continue
        for module_dir in level_dir.iterdir():
            if module_dir.is_dir() and module_dir.name.startswith(module_id):
                return module_dir
    return None


def run_pytest(test_path: Path) -> dict[str, Any]:
    """Run pytest and return results."""
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(test_path),
            "--tb=short",
            "-v",
            "--json-report",
            "--json-report-file=-",
        ],
        capture_output=True,
        text=True,
    )

    # Parse JSON report if available
    try:
        # Try to find JSON in output
        for line in result.stdout.split("\n"):
            if line.startswith("{") and "tests" in line:
                return cast(dict[str, Any], json.loads(line))
    except (json.JSONDecodeError, ValueError):
        pass

    # Fallback: parse text output
    return {
        "summary": {
            "passed": result.returncode == 0,
        },
        "returncode": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }


@app.command()
def test(
    module: str | None = typer.Argument(None, help="Module ID (e.g., 1.4)"),
) -> None:
    """Run tests and generate grade report."""
    GRADES_DIR.mkdir(exist_ok=True)

    if module:
        # Test specific module
        module_path = find_module_path(module)
        if not module_path:
            console.print(f"[red]Module {module} not found[/red]")
            raise typer.Exit(1)

        test_path = module_path / "lab" / "tests"
        if not test_path.exists():
            console.print(f"[yellow]No tests found for module {module}[/yellow]")
            raise typer.Exit(1)

        console.print(f"[blue]Running tests for module {module}...[/blue]")
        result = run_pytest(test_path)

        # Save grade
        grade = {
            "module": module,
            "timestamp": datetime.now().isoformat(),
            "passed": result.get("summary", {}).get("passed", False),
            "results": result,
        }
        grade_file = GRADES_DIR / f"{module.replace('.', '_')}.json"
        with open(grade_file, "w") as f:
            json.dump(grade, f, indent=2)

        if grade["passed"]:
            console.print(f"[green]Module {module}: PASSED[/green]")
        else:
            console.print(f"[red]Module {module}: FAILED[/red]")
            console.print("Run `make hint M={module} N=1` for hints")

    else:
        # Test all modules
        console.print("[blue]Running all tests...[/blue]")
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "-v"],
        )
        if proc.returncode == 0:
            console.print("[green]All tests passed![/green]")
        else:
            console.print("[red]Some tests failed[/red]")


@app.command()
def hint(
    module: str = typer.Option(..., "--module", "-m", help="Module ID"),
    tier: int = typer.Option(1, "--tier", "-n", help="Hint tier (1, 2, or 3)"),
) -> None:
    """Show hint for a module."""
    if tier not in [1, 2, 3]:
        console.print("[red]Tier must be 1, 2, or 3[/red]")
        raise typer.Exit(1)

    module_path = find_module_path(module)
    if not module_path:
        console.print(f"[red]Module {module} not found[/red]")
        raise typer.Exit(1)

    hint_file = module_path / "hints" / f"{tier}.md"
    if not hint_file.exists():
        console.print(f"[yellow]No tier {tier} hint available for module {module}[/yellow]")
        raise typer.Exit(1)

    # Record hint usage
    grade_file = GRADES_DIR / f"{module.replace('.', '_')}.json"
    if grade_file.exists():
        with open(grade_file) as f:
            grade = json.load(f)
        hints_used = grade.get("hints_used", [])
        if tier not in hints_used:
            hints_used.append(tier)
            grade["hints_used"] = hints_used
            with open(grade_file, "w") as f:
                json.dump(grade, f, indent=2)

    # Display hint
    console.print(f"\n[bold]Hint {tier} for module {module}[/bold]\n")
    console.print(hint_file.read_text())


@app.command()
def checkpoint(
    module: str = typer.Argument(..., help="Module ID to install checkpoint for"),
) -> None:
    """Install checkpoint code for a module."""
    # Check if learner has attempted the module
    grade_file = GRADES_DIR / f"{module.replace('.', '_')}.json"
    if not grade_file.exists():
        console.print("[yellow]You must attempt the module before using checkpoints[/yellow]")
        console.print(f"Run `make lab M={module}` first")
        raise typer.Exit(1)

    checkpoint_path = CHECKPOINTS_DIR / module.replace(".", "_")
    if not checkpoint_path.exists():
        console.print(f"[red]No checkpoint available for module {module}[/red]")
        raise typer.Exit(1)

    # Install checkpoint
    console.print(f"[blue]Installing checkpoint for module {module}...[/blue]")

    # Copy checkpoint files to aide/
    import shutil

    for file in checkpoint_path.iterdir():
        if file.is_file():
            dest = Path("aide") / file.name
            shutil.copy(file, dest)
            console.print(f"  Installed: {dest}")

    # Record checkpoint usage
    with open(grade_file) as f:
        grade = json.load(f)
    grade["checkpoint_used"] = True
    with open(grade_file, "w") as f:
        json.dump(grade, f, indent=2)

    console.print(f"[green]Checkpoint installed for module {module}[/green]")


@app.command()
def progress() -> None:
    """Generate progress report."""
    console.print("[blue]Generating progress report...[/blue]")

    # Collect all grades
    grades = []
    if GRADES_DIR.exists():
        for grade_file in GRADES_DIR.glob("*.json"):
            with open(grade_file) as f:
                grades.append(json.load(f))

    if not grades:
        console.print("[yellow]No grades found. Complete some modules first.[/yellow]")
        return

    # Create table
    table = Table(title="Progress Report")
    table.add_column("Module", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Hints", justify="right")
    table.add_column("Checkpoint", justify="center")
    table.add_column("Date")

    for grade in sorted(grades, key=lambda g: g.get("module", "")):
        status = "[green]PASS[/green]" if grade.get("passed") else "[red]FAIL[/red]"
        hints = str(len(grade.get("hints_used", [])))
        checkpoint = "[yellow]Yes[/yellow]" if grade.get("checkpoint_used") else "No"
        date = grade.get("timestamp", "")[:10]
        table.add_row(grade.get("module", "?"), status, hints, checkpoint, date)

    console.print(table)

    # Write report file
    report_path = Path("PROGRESS_REPORT.md")
    with open(report_path, "w") as f:
        f.write("# Progress Report\n\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n\n")
        f.write("## Modules\n\n")
        f.write("| Module | Status | Hints | Checkpoint | Date |\n")
        f.write("|--------|--------|-------|------------|------|\n")
        for grade in sorted(grades, key=lambda g: g.get("module", "")):
            status = "PASS" if grade.get("passed") else "FAIL"
            hints = str(len(grade.get("hints_used", [])))
            checkpoint = "Yes" if grade.get("checkpoint_used") else "No"
            date = grade.get("timestamp", "")[:10]
            f.write(
                f"| {grade.get('module', '?')} | {status} | {hints} | {checkpoint} | {date} |\n"
            )

    console.print(f"\nReport saved to {report_path}")


@app.command()
def placement() -> None:
    """Run placement test to recommend starting level."""
    console.print("[blue]Placement test not yet implemented[/blue]")
    console.print("This will assess your skills and recommend a starting level.")


if __name__ == "__main__":
    app()
