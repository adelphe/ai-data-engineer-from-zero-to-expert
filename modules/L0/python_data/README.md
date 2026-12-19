# 0.2 — Python for Data Engineering

**Level:** L0 Onboarding | **Type:** Build | **Time:** 4–5 hours | **Prereqs:** 0.1 Workstation
**Competencies:** Python fundamentals, file handling, error handling | **Foundations:** F2 (Data Quality)

---

## Learning Objectives

By the end of this module you will be able to:

1. Write type-annotated Python code with dataclasses and Pydantic models
2. Use generators to process large files without loading everything into memory
3. Handle file encoding issues gracefully using fallback strategies
4. Implement robust error handling that surfaces problems rather than hiding them
5. Write pytest tests that verify your code handles edge cases

---

## The Problem

Your second week at Northpeak Outfitters. The procurement team sends you a CSV file: "Here's our supplier list from the European office. We need it in the new inventory system by Friday."

You open it in Python:

```python
with open("suppliers_eu.csv") as f:
    for line in f:
        print(line)
```

Crash:

```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xf6 in position 42:
invalid start byte
```

The file was created on a German colleague's Windows machine using Latin-1 encoding. You try `encoding="latin-1"` and it works—but now some supplier names look wrong: "Björk Outdoor" became "BjÃ¶rk Outdoor".

This isn't a rare edge case. A 2022 survey of data engineers found that **encoding issues are the #1 cause of failed data imports**, ahead of schema mismatches and network errors. Files from legacy systems, international partners, and Excel exports routinely mix encodings. The data engineer who can handle these issues reliably is worth their weight in gold.

The cost of getting this wrong is high. At Northpeak, a botched supplier import once led to duplicate purchase orders totaling €47,000—because "Müller GmbH" and "MÃ¼ller GmbH" were treated as different companies.

---

## The Concept

Python is the lingua franca of data engineering. Before we dive into Polars, SQL, and AI pipelines, we need solid foundations: types, data structures, file I/O, and error handling. This module focuses on the Python patterns that separate production-ready code from scripts that break in production.

### Type Hints: Documentation That the Computer Checks

Type hints make your code self-documenting and catch bugs before runtime:

```python
# Without types: What does this return? What can quantity be?
def calculate_total(items, quantity):
    return sum(items) * quantity

# With types: Crystal clear
def calculate_total(items: list[float], quantity: int) -> float:
    return sum(items) * quantity
```

Modern Python (3.10+) has clean syntax for common patterns:

```python
from typing import Optional

# Union types
def parse_id(value: str | int) -> int:
    return int(value)

# Optional (same as str | None)
def find_customer(name: str) -> Optional[str]:
    ...
```

### Dataclasses: Structured Data Without Boilerplate

When you need a container for related data, `dataclass` removes the ceremony:

```python
from dataclasses import dataclass
from datetime import date

@dataclass
class Supplier:
    id: str
    name: str
    country: str
    lead_time_days: int
    is_active: bool = True

# Automatic __init__, __repr__, __eq__
supplier = Supplier("SUP-001", "Alpine Gear", "Austria", 14)
print(supplier)  # Supplier(id='SUP-001', name='Alpine Gear', ...)
```

For external data with validation needs, Pydantic adds runtime type checking:

```python
from pydantic import BaseModel, EmailStr, field_validator

class Supplier(BaseModel):
    id: str
    name: str
    contact_email: EmailStr
    lead_time_days: int

    @field_validator('lead_time_days')
    @classmethod
    def validate_lead_time(cls, v):
        if v < 1 or v > 365:
            raise ValueError('Lead time must be 1-365 days')
        return v
```

### Generators: Processing Files Without Memory Explosions

Loading a 10GB file into memory crashes your laptop. Generators process one item at a time:

```python
def read_large_file(path):
    """Yield lines one at a time, never loading the whole file."""
    with open(path) as f:
        for line in f:
            yield line.strip()

# Memory usage stays constant regardless of file size
for line in read_large_file("huge_file.csv"):
    process(line)
```

```mermaid
flowchart LR
    subgraph List["list (eager)"]
        L1[Line 1] --> L2[Line 2] --> L3[Line 3] --> LN[Line N]
        note1["All N lines in memory"]
    end

    subgraph Gen["generator (lazy)"]
        G1[Line 1] --> Process1[Process]
        G2[Line 2] --> Process2[Process]
        note2["Only 1 line in memory at a time"]
    end

    style note1 fill:#ffcccc
    style note2 fill:#ccffcc
```

### File Encodings: The Hidden Complexity

Text files are bytes. Encodings define how bytes map to characters:

| Encoding | Bytes for "ö" | Common Source |
|----------|---------------|---------------|
| UTF-8 | `0xC3 0xB6` | Modern systems, web |
| Latin-1 | `0xF6` | Western European legacy |
| CP1252 | `0xF6` | Windows (Western) |
| UTF-16 | `0xFF 0xFE 0xF6 0x00` | Windows Unicode |

The problem: files rarely declare their encoding. You must detect or guess.

**The robust strategy**: Try encodings in order of likelihood. If UTF-8 fails, try Latin-1. If that produces garbage, try CP1252. Log what you tried so debugging is possible.

### Error Handling: Fail Closed, Not Silent

The most dangerous bugs are silent. Consider these two approaches:

```python
# BAD: Silent failure - data disappears without trace
def read_suppliers_bad(path):
    suppliers = []
    for line in open(path):
        try:
            suppliers.append(parse_line(line))
        except:
            pass  # Silently skip bad lines
    return suppliers

# GOOD: Explicit handling - problems are visible
def read_suppliers_good(path):
    suppliers = []
    warnings = []
    for line_num, line in enumerate(open(path), 1):
        try:
            suppliers.append(parse_line(line))
        except ParseError as e:
            warnings.append(f"Line {line_num}: {e}")
    return suppliers, warnings
```

This is the **fail-closed principle** that runs through the entire course. When something goes wrong with data, we surface it—never hide it. An AI system that silently drops 5% of its training data produces unpredictable results. An AI system that reports "5% of records failed validation" can be debugged.

---

## Build It

Let's build a robust file reader that handles encoding issues and bad lines gracefully.

### Step 1: Understand the Problem

First, let's see what we're dealing with. Create a test file with encoding issues:

```python
# Create a test file with mixed encodings
test_content = b'id,name,country\n'
test_content += b'1,Alpine Gear,Austria\n'
test_content += b'2,M\xf6ller GmbH,Germany\n'  # Latin-1 encoded ö
test_content += b'3,Fjord Equipment,Norway\n'

with open('test_suppliers.csv', 'wb') as f:
    f.write(test_content)
```

If you try to read this with default UTF-8:

```python
with open('test_suppliers.csv', encoding='utf-8') as f:
    print(f.read())  # UnicodeDecodeError!
```

### Step 2: Create the RobustReader Class

We'll build a class that:
1. Tries multiple encodings until one works
2. Handles bad lines without crashing
3. Reports warnings for each problematic line

```python
# aide/io/reader.py
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator
import logging

logger = logging.getLogger(__name__)

DEFAULT_ENCODING_FALLBACKS = [
    "utf-8",
    "utf-8-sig",  # UTF-8 with BOM
    "latin-1",    # ISO-8859-1
    "cp1252",     # Windows-1252
]

class RobustReader:
    """Read files with encoding fallback and graceful error handling."""

    def __init__(
        self,
        encoding_fallbacks: list[str] | None = None,
        skip_blank_lines: bool = False,
    ) -> None:
        self.encoding_fallbacks = encoding_fallbacks or DEFAULT_ENCODING_FALLBACKS
        self.skip_blank_lines = skip_blank_lines

    def detect_encoding(self, path: Path) -> tuple[str, list[str]]:
        """Try encodings until one works."""
        warnings = []
        for encoding in self.encoding_fallbacks:
            try:
                with open(path, encoding=encoding, errors="strict") as f:
                    f.read()  # Try reading entire file
                return encoding, warnings
            except UnicodeDecodeError:
                warnings.append(f"Encoding {encoding} failed")

        # Fallback: use first encoding with replacement characters
        warnings.append(f"No clean encoding; using {self.encoding_fallbacks[0]} with replacements")
        return self.encoding_fallbacks[0], warnings

    def read_lines(self, path: Path) -> Iterator[tuple[int, str, list[str]]]:
        """Yield (line_num, content, warnings) for each line."""
        encoding, _ = self.detect_encoding(path)

        with open(path, encoding=encoding, errors="replace") as f:
            for line_num, raw_line in enumerate(f, start=1):
                content = raw_line.rstrip("\n\r")
                line_warnings = []

                # Check for replacement characters (encoding issues)
                if "\ufffd" in content:
                    line_warnings.append("Contains replacement characters")

                # Check for null bytes
                if "\x00" in content:
                    line_warnings.append("Contains null bytes")
                    content = content.replace("\x00", "")

                if self.skip_blank_lines and not content.strip():
                    continue

                yield line_num, content, line_warnings
```

### Step 3: Use the Reader

```python
from aide.io import RobustReader
from pathlib import Path

reader = RobustReader()

# Process the file, logging any issues
for line_num, content, warnings in reader.read_lines(Path("suppliers.csv")):
    if warnings:
        print(f"Warning on line {line_num}: {warnings}")

    # Parse the line (skip header)
    if line_num == 1:
        continue

    fields = content.split(",")
    print(f"Supplier: {fields[1]} from {fields[2]}")
```

### Step 4: Handle CSV Parsing Robustly

Real CSV files have quoted fields, embedded commas, and other complexity. Let's combine our reader with proper CSV parsing:

```python
import csv
from io import StringIO

def read_suppliers(path: Path) -> tuple[list[dict], list[str]]:
    """Read supplier CSV with robust encoding handling."""
    reader = RobustReader()
    suppliers = []
    errors = []

    # Collect all lines first (for CSV parser)
    lines = []
    for line_num, content, warnings in reader.read_lines(path):
        if warnings:
            errors.append(f"Line {line_num}: {', '.join(warnings)}")
        lines.append(content)

    # Parse as CSV
    csv_reader = csv.DictReader(StringIO("\n".join(lines)))
    for row in csv_reader:
        suppliers.append(dict(row))

    return suppliers, errors
```

---

## Use It

Let's test with real Northpeak supplier data.

```bash
# Generate test data with encoding defects
python -c "
from datasets.generators.entities import SupplierGenerator
from datasets.generators.config import GeneratorConfig
from pathlib import Path

config = GeneratorConfig(inject_defects=True)
gen = SupplierGenerator(config)
gen.generate_csv_file(Path('datasets/generated/suppliers.csv'))
print('Generated suppliers.csv with defects')
"
```

Now read it:

```bash
python -c "
from aide.io import RobustReader
from pathlib import Path

reader = RobustReader()
issue_counts = reader.count_issues(Path('datasets/generated/suppliers.csv'))
print('Issues found:', issue_counts)
"
```

Expected output:

```
Issues found: {'Line contains replacement characters': 3, 'Line contains null bytes': 1}
```

---

## Ship It

This module adds `aide/io/` to the toolkit:

```
aide/
├── io/
│   ├── __init__.py
│   └── reader.py      # RobustReader class
└── ...
```

**What we built:**
- `RobustReader`: Handles encoding fallbacks, yields (line_num, content, warnings)
- `detect_encoding()`: Tries encodings in order
- `read_lines()`: Generator that never loads full file into memory
- `count_issues()`: Quick quality check for files

**Used by later modules:**
- Module 1.2 (Ingestion) extends this for different file formats
- Module 2.3 (Document Processing) uses it for HTML/Markdown parsing
- Module 1.4 (Data Quality) integrates it with quality gates

---

## Failure Modes & Debugging

### "UnicodeDecodeError: can't decode byte"

**Symptom:** Python raises UnicodeDecodeError when opening a file.

**Cause:** The file uses an encoding different from what Python expects (default UTF-8).

**Fix:** Use RobustReader with encoding fallbacks, or specify the correct encoding:
```python
with open("file.csv", encoding="latin-1") as f:
    ...
```

**Foundation broken:** F2 (Data Quality) — We can't trust data we can't read correctly.

### "Silent data corruption (Ã¶ instead of ö)"

**Symptom:** Accented characters display as garbage (Ã¶, â€", etc.).

**Cause:** File was read with the wrong encoding. UTF-8 bytes interpreted as Latin-1 or vice versa.

**Fix:** Detect encoding before reading. Look for the Unicode replacement character (U+FFFD) as a warning sign:
```python
if "\ufffd" in content:
    logger.warning("Encoding issue detected")
```

**Foundation broken:** F2 (Data Quality) — Corrupted text leads to duplicate records, failed lookups.

### "Memory error on large file"

**Symptom:** Python runs out of memory when processing a file.

**Cause:** Loading entire file with `f.read()` or `list(f)`.

**Fix:** Use generators to process line by line:
```python
# BAD
data = f.read()  # Loads entire file

# GOOD
for line in f:   # Processes one line at a time
    yield line
```

**Foundation broken:** F5 (Auditability) — Can't process data we can't load.

### "Missing rows without explanation"

**Symptom:** Output has fewer rows than input, but no errors reported.

**Cause:** Silent exception handling with bare `except: pass`.

**Fix:** Always log or report skipped records. Use the warnings pattern:
```python
for line_num, content, warnings in reader.read_lines(path):
    if warnings:
        logger.warning(f"Line {line_num}: {warnings}")
```

**Foundation broken:** F2 (Data Quality), F5 (Auditability) — Can't trust results when errors are hidden.

---

## Going Deeper

### Encoding Detection Libraries

For complex cases, libraries like `chardet` or `charset-normalizer` can guess encodings:

```python
import charset_normalizer

result = charset_normalizer.from_path("file.csv")
print(result.best().encoding)  # e.g., "utf-8" or "iso-8859-1"
```

These use statistical analysis of byte patterns. Useful for truly unknown files, but slower than trying known encodings.

### The BOM (Byte Order Mark)

Some files start with a BOM—special bytes that identify the encoding:
- UTF-8 BOM: `EF BB BF`
- UTF-16 LE: `FF FE`
- UTF-16 BE: `FE FF`

Python's `utf-8-sig` codec handles UTF-8 BOM automatically.

### Binary vs Text Mode

In Python:
- `open("file.txt", "r")` — Text mode, decodes bytes to str
- `open("file.txt", "rb")` — Binary mode, returns bytes

For unknown files, read as binary first, then decode:

```python
with open(path, "rb") as f:
    raw_bytes = f.read()
    # Now try different decodings
    text = raw_bytes.decode("utf-8", errors="replace")
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands**:
- `make lab M=0.2` — Run lab tests
- `make grade M=0.2` — Grade your solution
- `make hint M=0.2 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.2` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **Encoding** | "Character set", "charset" | A mapping between bytes and characters. UTF-8 and Latin-1 are encodings. |
| **Generator** | "Iterator", "lazy evaluation" | A function that yields values one at a time, maintaining state between calls. Uses `yield` keyword. |
| **Dataclass** | "Data container", "struct" | A Python decorator that automatically generates `__init__`, `__repr__`, and `__eq__` for a class with typed fields. |
| **Type hint** | "Type annotation", "typing" | Syntax for declaring expected types of variables, parameters, and return values. Checked by tools like mypy, not at runtime. |
| **Fail closed** | "Fail safe", "explicit error handling" | Design principle: when something goes wrong, report it explicitly rather than silently continuing with potentially bad data. |

---

## Further Reading

1. [Python Unicode HOWTO](https://docs.python.org/3/howto/unicode.html) — Official guide to Unicode in Python
2. [The Absolute Minimum Every Developer Must Know About Unicode](https://www.joelonsoftware.com/2003/10/08/the-absolute-minimum-every-software-developer-absolutely-positively-must-know-about-unicode-and-character-sets-no-excuses/) — Joel Spolsky's classic article
3. [PEP 484 – Type Hints](https://peps.python.org/pep-0484/) — The PEP that introduced type hints
4. [Real Python: Generators](https://realpython.com/introduction-to-python-generators/) — Comprehensive generator tutorial
5. [Pydantic Documentation](https://docs.pydantic.dev/) — Data validation library used throughout the course
