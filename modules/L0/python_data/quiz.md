# Quiz 0.2 — Python for Data Engineering

## Questions

### Q1: Type Hints

What is wrong with this function signature?

```python
def parse_supplier(data: dict) -> Supplier | None:
    ...
```

A) Nothing, it's correct
B) `dict` should specify key and value types like `dict[str, Any]`
C) `Supplier | None` syntax requires Python 3.10+
D) Both B and C

<details>
<summary>Answer</summary>

**D) Both B and C**

For maximum compatibility, use `Optional[Supplier]` from typing, and specify dict types: `dict[str, Any]`. In Python 3.9+, you can use `dict[str, Any]` directly. The union operator `|` requires Python 3.10+.

</details>

---

### Q2: Generator vs List

What is the key advantage of using a generator over a list when processing files?

A) Generators are always faster
B) Generators use constant memory regardless of file size
C) Generators can be iterated multiple times
D) Generators support indexing

<details>
<summary>Answer</summary>

**B) Generators use constant memory regardless of file size**

Generators yield values one at a time, never loading the entire file. Lists load all data into memory. Note: generators can only be iterated once and don't support indexing.

</details>

---

### Q3: Encoding Error

You see this error:
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xf6
```

What does this mean?

A) The file is corrupted
B) The file uses an encoding other than UTF-8 (likely Latin-1)
C) Python is too old
D) The file is empty

<details>
<summary>Answer</summary>

**B) The file uses an encoding other than UTF-8 (likely Latin-1)**

Byte `0xf6` is the Latin-1 encoding of "ö". In UTF-8, the character "ö" is encoded as two bytes (`0xc3 0xb6`). When Python tries to read a Latin-1 file as UTF-8, it fails on these bytes.

</details>

---

### Q4: Dataclass Defaults

What is wrong with this dataclass?

```python
@dataclass
class Supplier:
    is_active: bool = True
    name: str
    id: str
```

A) Nothing, it's valid
B) Fields with defaults must come after fields without defaults
C) `is_active` should not have a default
D) The order of fields doesn't matter

<details>
<summary>Answer</summary>

**B) Fields with defaults must come after fields without defaults**

In a dataclass, fields with default values must be defined after fields without defaults. The correct order is: `id`, `name`, then `is_active`.

</details>

---

### Q5: Error Handling

Which approach follows the "fail closed" principle?

A) `except: pass`
B) `except Exception as e: logging.warning(e); return []`
C) `except Exception as e: logging.error(e); raise`
D) Not using try/except at all

<details>
<summary>Answer</summary>

**C) `except Exception as e: logging.error(e); raise`**

Fail closed means making errors visible, not hiding them. Option A silently ignores errors (worst). Option B logs but returns empty data, hiding the problem from callers. Option C logs AND re-raises, ensuring the problem is both recorded and surfaced.

</details>

---

### Q6: Generator Syntax

What does this function return?

```python
def numbers():
    yield 1
    yield 2
    return 3
```

A) `[1, 2, 3]`
B) `3`
C) A generator object that yields 1, then 2, then stops
D) A generator object that yields 1, 2, 3

<details>
<summary>Answer</summary>

**C) A generator object that yields 1, then 2, then stops**

The `return 3` in a generator doesn't yield 3—it sets the `StopIteration` exception's value (rarely used). The generator yields 1 and 2, then terminates.

</details>

---

### Q7: Replacement Character

What does the character `\ufffd` (�) in text indicate?

A) The text was successfully converted
B) The original bytes couldn't be decoded and were replaced
C) The file is in UTF-16 format
D) There's a bug in Python's unicode handling

<details>
<summary>Answer</summary>

**B) The original bytes couldn't be decoded and were replaced**

The Unicode Replacement Character (U+FFFD, displayed as �) is inserted when using `errors="replace"` and the decoder encounters bytes it can't interpret. This is a warning sign that encoding detection may have failed.

</details>

---

### Q8: Pydantic vs Dataclass

When should you use Pydantic instead of a plain dataclass?

A) When you need automatic `__repr__`
B) When you need runtime type validation and coercion
C) When you want better performance
D) When you need default values

<details>
<summary>Answer</summary>

**B) When you need runtime type validation and coercion**

Dataclasses don't validate types at runtime—you can assign a string to an `int` field without error. Pydantic validates and coerces types when creating instances. Use Pydantic for external data (API responses, file parsing) where validation matters.

</details>

---

### Q9: File Reading

What's the problem with this code for processing a 10GB file?

```python
with open("huge.csv") as f:
    data = f.read()
    for line in data.split("\n"):
        process(line)
```

A) The file should be opened in binary mode
B) `f.read()` loads the entire file into memory
C) `split("\n")` is slower than `splitlines()`
D) The file handle isn't closed properly

<details>
<summary>Answer</summary>

**B) `f.read()` loads the entire file into memory**

This code loads all 10GB into memory, then creates another copy when splitting. Instead, iterate directly: `for line in f: process(line)`. This processes one line at a time with constant memory.

</details>

---

### Q10: Common Encodings

Which encoding can represent ANY byte value without error?

A) UTF-8
B) ASCII
C) Latin-1 (ISO-8859-1)
D) UTF-16

<details>
<summary>Answer</summary>

**C) Latin-1 (ISO-8859-1)**

Latin-1 maps every byte (0x00-0xFF) to a character, so it never raises `UnicodeDecodeError`. This makes it useful as a fallback, but it may produce wrong characters for non-Latin-1 files. UTF-8 and ASCII reject invalid byte sequences.

</details>

---

## Spaced Review (from Module 0.1)

### R1: Git Workflow

You've made changes but `git status` shows "nothing to commit". What's most likely?

A) Git is broken
B) You need to run `git add` first
C) Your changes are in a different branch
D) The files are in `.gitignore`

<details>
<summary>Answer</summary>

**B) You need to run `git add` first**

Git requires explicitly staging changes with `git add` before they can be committed. Modified files appear in `git status` under "Changes not staged for commit" until added.

</details>

---

### R2: Virtual Environments

Why do we use virtual environments?

A) To make Python run faster
B) To isolate project dependencies from system Python and other projects
C) To encrypt our code
D) To use multiple Python versions simultaneously

<details>
<summary>Answer</summary>

**B) To isolate project dependencies from system Python and other projects**

Virtual environments let each project have its own package versions without conflicts. Project A can use pandas 1.5 while Project B uses pandas 2.0, each in its own venv.

</details>
