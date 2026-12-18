"""Link checker for course documentation and lessons.

Verifies that all links in Markdown files are valid:
- Internal links point to existing files
- External URLs return 200 status codes
- Anchors exist in target documents

Usage:
    python -m tools.check_links [--external] [--fix]
"""

import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlparse

import typer
from rich.console import Console
from rich.progress import Progress, TaskID
from rich.table import Table

app = typer.Typer(help="Check links in course documentation")
console = Console()

# Directories to scan
SCAN_DIRS = ["docs", "modules", "projects", "README.md", "CONTRIBUTING.md"]

# File extensions to check
MARKDOWN_EXTENSIONS = {".md", ".markdown"}

# Link patterns
MARKDOWN_LINK_PATTERN = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
HTML_LINK_PATTERN = re.compile(r'href=["\']([^"\']+)["\']')


class LinkResult(NamedTuple):
    """Result of checking a single link."""

    source_file: str
    link_text: str
    target: str
    status: str  # "ok", "broken", "external", "skipped"
    details: str


def extract_links(file_path: Path) -> list[tuple[str, str]]:
    """Extract all links from a Markdown file.

    Returns:
        List of (link_text, target) tuples.
    """
    content = file_path.read_text(encoding="utf-8", errors="replace")
    links = []

    # Markdown links: [text](url)
    for match in MARKDOWN_LINK_PATTERN.finditer(content):
        links.append((match.group(1), match.group(2)))

    # HTML links: href="url"
    for match in HTML_LINK_PATTERN.finditer(content):
        links.append(("html-link", match.group(1)))

    return links


def check_internal_link(source_file: Path, target: str) -> LinkResult:
    """Check if an internal link is valid."""
    # Remove anchor
    target_path = target.split("#")[0]
    anchor = target.split("#")[1] if "#" in target else None

    if not target_path:
        # Anchor-only link
        if anchor:
            return LinkResult(
                str(source_file), "", target, "ok", "Anchor-only link"
            )
        return LinkResult(
            str(source_file), "", target, "broken", "Empty link"
        )

    # Resolve relative path
    if target_path.startswith("/"):
        # Absolute from repo root
        resolved = Path(target_path[1:])
    else:
        # Relative to source file
        resolved = source_file.parent / target_path

    # Normalize
    try:
        resolved = resolved.resolve()
    except OSError:
        return LinkResult(
            str(source_file), "", target, "broken", "Invalid path"
        )

    # Check if file exists
    if not resolved.exists():
        return LinkResult(
            str(source_file), "", target, "broken", f"File not found: {resolved}"
        )

    # Check anchor if present
    if anchor and resolved.suffix in MARKDOWN_EXTENSIONS:
        content = resolved.read_text(encoding="utf-8", errors="replace")
        # Convert anchor to heading pattern
        heading_pattern = re.compile(
            r'^#+\s+' + re.escape(anchor.replace("-", " ")),
            re.IGNORECASE | re.MULTILINE
        )
        if not heading_pattern.search(content):
            # Also check for explicit anchors
            anchor_pattern = re.compile(r'<a\s+[^>]*name=["\']' + re.escape(anchor) + r'["\']')
            if not anchor_pattern.search(content):
                return LinkResult(
                    str(source_file), "", target, "broken", f"Anchor not found: {anchor}"
                )

    return LinkResult(
        str(source_file), "", target, "ok", ""
    )


def check_external_link(source_file: Path, target: str) -> LinkResult:
    """Check if an external URL is accessible."""
    try:
        import httpx

        response = httpx.head(target, timeout=10, follow_redirects=True)
        if response.status_code < 400:
            return LinkResult(
                str(source_file), "", target, "ok", f"HTTP {response.status_code}"
            )
        else:
            return LinkResult(
                str(source_file), "", target, "broken", f"HTTP {response.status_code}"
            )
    except ImportError:
        return LinkResult(
            str(source_file), "", target, "skipped", "httpx not available"
        )
    except Exception as e:
        return LinkResult(
            str(source_file), "", target, "broken", str(e)
        )


def is_external_url(target: str) -> bool:
    """Check if a target is an external URL."""
    return target.startswith(("http://", "https://", "mailto:", "ftp://"))


def collect_markdown_files(paths: list[str]) -> list[Path]:
    """Collect all Markdown files from the given paths."""
    files = []
    for path_str in paths:
        path = Path(path_str)
        if path.is_file() and path.suffix in MARKDOWN_EXTENSIONS:
            files.append(path)
        elif path.is_dir():
            for ext in MARKDOWN_EXTENSIONS:
                files.extend(path.rglob(f"*{ext}"))
    return files


@app.command()
def check(
    external: bool = typer.Option(False, "--external", "-e", help="Check external URLs too"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show all results"),
    paths: list[str] = typer.Argument(None, help="Paths to check (default: docs, modules)"),
) -> None:
    """Check all links in Markdown files."""
    scan_paths = paths if paths else SCAN_DIRS

    # Collect files
    console.print("[blue]Collecting Markdown files...[/blue]")
    files = collect_markdown_files(scan_paths)
    console.print(f"Found {len(files)} files to check")

    results: list[LinkResult] = []
    broken_count = 0

    with Progress(console=console) as progress:
        task = progress.add_task("Checking links...", total=len(files))

        for file_path in files:
            links = extract_links(file_path)

            for link_text, target in links:
                # Skip special links
                if target.startswith("#"):
                    # Anchor in same file - skip for now
                    continue

                if is_external_url(target):
                    if external:
                        result = check_external_link(file_path, target)
                    else:
                        result = LinkResult(
                            str(file_path), link_text, target, "skipped", "External URL"
                        )
                else:
                    result = check_internal_link(file_path, target)

                results.append(result)
                if result.status == "broken":
                    broken_count += 1

            progress.advance(task)

    # Display results
    if broken_count > 0 or verbose:
        table = Table(title="Link Check Results")
        table.add_column("File", style="cyan", max_width=40)
        table.add_column("Target", max_width=50)
        table.add_column("Status")
        table.add_column("Details", style="dim")

        for result in results:
            if result.status == "broken" or verbose:
                status_style = {
                    "ok": "[green]OK[/green]",
                    "broken": "[red]BROKEN[/red]",
                    "external": "[yellow]EXTERNAL[/yellow]",
                    "skipped": "[dim]SKIPPED[/dim]",
                }.get(result.status, result.status)

                table.add_row(
                    result.source_file,
                    result.target[:50],
                    status_style,
                    result.details[:40] if result.details else "",
                )

        console.print(table)

    # Summary
    ok_count = sum(1 for r in results if r.status == "ok")
    skipped_count = sum(1 for r in results if r.status == "skipped")

    console.print(f"\n[bold]Summary:[/bold]")
    console.print(f"  Total links: {len(results)}")
    console.print(f"  [green]OK: {ok_count}[/green]")
    console.print(f"  [red]Broken: {broken_count}[/red]")
    console.print(f"  Skipped: {skipped_count}")

    if broken_count > 0:
        console.print("\n[red]Link check failed![/red]")
        raise typer.Exit(1)
    else:
        console.print("\n[green]All links OK![/green]")


if __name__ == "__main__":
    app()
