# Exercises 0.2 — Python for Data Engineering

## Exercise 1: Dataclass for Supplier

Create a dataclass representing a supplier with the following fields:
- `id`: string
- `name`: string
- `country`: string
- `lead_time_days`: integer
- `is_active`: boolean (default True)

Then create a list of 3 suppliers and print them.

<details>
<summary>Hint</summary>

Use the `@dataclass` decorator from `dataclasses`:

```python
from dataclasses import dataclass


@dataclass
class Supplier:
    # fields go here
    pass
```

</details>

<details>
<summary>Solution</summary>

```python
from dataclasses import dataclass


@dataclass
class Supplier:
    id: str
    name: str
    country: str
    lead_time_days: int
    is_active: bool = True


suppliers = [
    Supplier("SUP-001", "Alpine Gear", "Austria", 14),
    Supplier("SUP-002", "Nordic Equipment", "Norway", 21),
    Supplier("SUP-003", "Mediterranean Sports", "Spain", 7, is_active=False),
]

for s in suppliers:
    print(s)
```

</details>

---

## Exercise 2: Generator for Filtered Lines

Write a generator function `filter_active_lines(lines)` that:
1. Takes an iterable of lines
2. Skips lines starting with `#` (comments)
3. Skips blank lines
4. Yields the remaining lines stripped of whitespace

Test with:
```python
test_input = [
    "# This is a comment",
    "SUP-001,Alpine Gear",
    "",
    "  SUP-002,Nordic Equipment  ",
    "# Another comment",
]
```

<details>
<summary>Hint</summary>

Use `yield` to create a generator. Check `line.strip().startswith('#')` for comments.

</details>

<details>
<summary>Solution</summary>

```python
def filter_active_lines(lines):
    """Yield non-comment, non-blank lines."""
    for line in lines:
        stripped = line.strip()
        if not stripped:  # Skip blank
            continue
        if stripped.startswith("#"):  # Skip comments
            continue
        yield stripped


# Test
test_input = [
    "# This is a comment",
    "SUP-001,Alpine Gear",
    "",
    "  SUP-002,Nordic Equipment  ",
    "# Another comment",
]

for line in filter_active_lines(test_input):
    print(repr(line))

# Output:
# 'SUP-001,Alpine Gear'
# 'SUP-002,Nordic Equipment'
```

</details>

---

## Exercise 3: Pydantic Model with Validation

Create a Pydantic model for a supplier that validates:
1. `id` must start with "SUP-"
2. `lead_time_days` must be between 1 and 365
3. `email` must be a valid email address

Then try to create valid and invalid suppliers to see the validation errors.

<details>
<summary>Hint</summary>

Use `@field_validator` for custom validation and `EmailStr` for email:

```python
from pydantic import BaseModel, EmailStr, field_validator
```

</details>

<details>
<summary>Solution</summary>

```python
from pydantic import BaseModel, EmailStr, field_validator, ValidationError


class Supplier(BaseModel):
    id: str
    name: str
    email: EmailStr
    lead_time_days: int

    @field_validator("id")
    @classmethod
    def id_must_start_with_sup(cls, v):
        if not v.startswith("SUP-"):
            raise ValueError("ID must start with SUP-")
        return v

    @field_validator("lead_time_days")
    @classmethod
    def lead_time_in_range(cls, v):
        if not 1 <= v <= 365:
            raise ValueError("Lead time must be 1-365 days")
        return v


# Valid
s1 = Supplier(id="SUP-001", name="Alpine Gear", email="contact@alpine.com", lead_time_days=14)
print(s1)

# Invalid ID
try:
    s2 = Supplier(id="INVALID", name="Test", email="a@b.com", lead_time_days=10)
except ValidationError as e:
    print("Validation error:", e)

# Invalid lead time
try:
    s3 = Supplier(id="SUP-002", name="Test", email="a@b.com", lead_time_days=500)
except ValidationError as e:
    print("Validation error:", e)

# Invalid email
try:
    s4 = Supplier(id="SUP-003", name="Test", email="not-an-email", lead_time_days=10)
except ValidationError as e:
    print("Validation error:", e)
```

</details>

---

## Exercise 4: Error-Tolerant File Processor

Write a function `process_supplier_file(path)` that:
1. Uses `RobustReader` to read the file
2. Parses each line as CSV (id, name, country)
3. Returns a tuple of `(suppliers, errors)` where:
   - `suppliers` is a list of parsed supplier dicts
   - `errors` is a list of error messages with line numbers

Handle these error cases:
- Lines with wrong number of fields
- Lines with encoding warnings from RobustReader
- Empty values in required fields

Test with a file that has some bad lines.

<details>
<summary>Hint</summary>

```python
def process_supplier_file(path):
    reader = RobustReader()
    suppliers = []
    errors = []

    for line_num, content, warnings in reader.read_lines(path):
        # Add warnings to errors
        # Try to parse line
        # Handle parsing errors
        pass

    return suppliers, errors
```

</details>

<details>
<summary>Solution</summary>

```python
from aide.io import RobustReader
from pathlib import Path


def process_supplier_file(path: Path) -> tuple[list[dict], list[str]]:
    """Process a supplier CSV file with error handling."""
    reader = RobustReader(skip_blank_lines=True)
    suppliers = []
    errors = []

    for line_num, content, warnings in reader.read_lines(path):
        # Record any encoding warnings
        for w in warnings:
            errors.append(f"Line {line_num}: {w}")

        # Skip header
        if line_num == 1:
            continue

        # Try to parse
        fields = content.split(",")

        if len(fields) != 3:
            errors.append(f"Line {line_num}: Expected 3 fields, got {len(fields)}")
            continue

        id_, name, country = fields

        # Validate required fields
        if not id_.strip():
            errors.append(f"Line {line_num}: Empty ID")
            continue
        if not name.strip():
            errors.append(f"Line {line_num}: Empty name")
            continue

        suppliers.append(
            {
                "id": id_.strip(),
                "name": name.strip(),
                "country": country.strip(),
            }
        )

    return suppliers, errors


# Test
# Create test file first:
# echo -e "id,name,country\nSUP-001,Alpine,Austria\nSUP-002\nSUP-003,,Germany" > test.csv
suppliers, errors = process_supplier_file(Path("test.csv"))
print(f"Loaded {len(suppliers)} suppliers")
print(f"Errors: {errors}")
```

</details>
