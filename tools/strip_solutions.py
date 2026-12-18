"""Strip solutions from the repository for learner template.

Creates a clean version of the repository without:
- solutions/ directory
- checkpoint packages with actual code
- hidden tests (if encrypted)

Usage:
    python -m tools.strip_solutions --output learner-template/
"""

import shutil
from pathlib import Path

import typer
from rich.console import Console

app = typer.Typer(help="Create learner template without solutions")
console = Console()

# Directories to exclude from learner template
EXCLUDE_DIRS = [
    "solutions",
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "site",
    "grades",
]

# Files to exclude
EXCLUDE_FILES = [
    ".secrets.baseline",
    "*.pyc",
    ".DS_Store",
]

# Files to include but sanitize
SANITIZE_FILES = [
    "checkpoints",  # Remove solution code, keep structure
]


def should_exclude(path: Path) -> bool:
    """Check if a path should be excluded."""
    for exclude in EXCLUDE_DIRS:
        if exclude in path.parts:
            return True
    for pattern in EXCLUDE_FILES:
        if path.match(pattern):
            return True
    return False


def copy_tree(src: Path, dst: Path) -> None:
    """Copy directory tree, excluding solutions."""
    dst.mkdir(parents=True, exist_ok=True)

    for item in src.iterdir():
        if should_exclude(item):
            console.print(f"  [dim]Skipping: {item}[/dim]")
            continue

        dst_item = dst / item.name

        if item.is_dir():
            copy_tree(item, dst_item)
        else:
            shutil.copy2(item, dst_item)


@app.command()
def strip(
    output: Path = typer.Option(
        Path("learner-template"),
        "--output", "-o",
        help="Output directory for learner template",
    ),
    force: bool = typer.Option(
        False,
        "--force", "-f",
        help="Overwrite existing output directory",
    ),
) -> None:
    """Create learner template without solutions."""
    source = Path(".")

    if output.exists():
        if force:
            console.print(f"[yellow]Removing existing {output}[/yellow]")
            shutil.rmtree(output)
        else:
            console.print(f"[red]Output directory exists: {output}[/red]")
            console.print("Use --force to overwrite")
            raise typer.Exit(1)

    console.print(f"[blue]Creating learner template in {output}[/blue]")

    copy_tree(source, output)

    # Create placeholder for solutions
    solutions_placeholder = output / "solutions" / "README.md"
    solutions_placeholder.parent.mkdir(parents=True, exist_ok=True)
    solutions_placeholder.write_text(
        "# Solutions\n\n"
        "Solutions are not included in the learner template.\n"
        "Complete the labs to earn access to reference solutions.\n"
    )

    # Update README to indicate this is a learner template
    readme = output / "README.md"
    if readme.exists():
        content = readme.read_text()
        content = content.replace(
            "# AI Data Engineer",
            "# AI Data Engineer (Learner Template)",
        )
        readme.write_text(content)

    console.print(f"[green]Learner template created: {output}[/green]")


if __name__ == "__main__":
    app()
