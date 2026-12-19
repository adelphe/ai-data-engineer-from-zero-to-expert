# Lab 0.2 — Robust File Reader

## Context

The procurement team has sent you supplier data files from three regional offices. Unfortunately, each office uses different software, and the files have various encoding issues and corrupt lines. Your task is to build a robust file reader that can handle these problems gracefully.

The files contain:
- **UTF-8/Latin-1 encoding mix**: Some supplier names have accented characters encoded incorrectly
- **Bad lines**: Truncated records, extra fields, empty lines, malformed quotes
- **Control characters**: Null bytes and other problematic characters

Your reader must process these files without crashing and report all issues found.

---

## Tasks

### Task 1: Implement `detect_encoding`

Complete the `detect_encoding` method that tries multiple encodings and returns the first one that works.

**Test:** `test_detect_encoding_utf8`, `test_detect_encoding_fallback`

### Task 2: Implement `read_lines` Generator

Complete the `read_lines` generator that yields `(line_num, content, warnings)` tuples.

**Test:** `test_read_lines_basic`, `test_read_lines_with_warnings`

### Task 3: Handle Problematic Characters

Detect and handle:
- Replacement characters (U+FFFD) indicating encoding issues
- Null bytes and control characters
- Lines exceeding the maximum length

**Test:** `test_handles_replacement_chars`, `test_handles_null_bytes`, `test_handles_control_chars`

### Task 4: Implement `count_issues`

Create a method that counts issues by type for quality reporting.

**Test:** `test_count_issues`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Detects UTF-8 encoding correctly | `test_detect_encoding_utf8` | 10 |
| Falls back to Latin-1 when UTF-8 fails | `test_detect_encoding_fallback` | 10 |
| Reads basic files line by line | `test_read_lines_basic` | 15 |
| Reports line numbers starting at 1 | `test_read_lines_line_numbers` | 5 |
| Detects replacement characters | `test_handles_replacement_chars` | 10 |
| Removes null bytes and warns | `test_handles_null_bytes` | 10 |
| Removes control characters and warns | `test_handles_control_chars` | 10 |
| Skips blank lines when configured | `test_skip_blank_lines` | 10 |
| Counts issues by type | `test_count_issues` | 10 |
| Handles missing files with FileNotFoundError | `test_missing_file` | 5 |
| All type hints present and correct | `test_type_hints` | 5 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=0.2

# Run specific test
pytest modules/L0/0.2-python-data/lab/tests/test_reader.py::test_detect_encoding_utf8 -v

# Check your grade
make grade M=0.2

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=0.2 N=1
```

---

## Common Errors

### "AssertionError: Expected encoding 'latin-1', got 'utf-8'"

Your `detect_encoding` method is not trying encodings in order, or is not catching `UnicodeDecodeError` properly.

### "AssertionError: Warnings list is empty"

Your `read_lines` method is not detecting problematic characters. Check for:
- `"\ufffd"` (replacement character)
- `"\x00"` (null byte)
- Characters with `ord(c) < 32` (control characters, except tab)

### "TypeError: 'generator' object is not subscriptable"

You're trying to index a generator. Use `list()` to convert first, or iterate properly:
```python
# Wrong
result = reader.read_lines(path)[0]

# Right
result = list(reader.read_lines(path))[0]
# or
for line_num, content, warnings in reader.read_lines(path):
    ...
```

### "FileNotFoundError not raised"

Your `read_lines` method needs to check if the file exists and raise `FileNotFoundError` if not:
```python
if not path.exists():
    raise FileNotFoundError(f"File not found: {path}")
```

---

## Stretch Goals (Ungraded)

1. **BOM detection**: Detect and handle UTF-8 BOM (byte order mark)
2. **Charset detection**: Integrate `charset-normalizer` for statistical encoding detection
3. **Streaming CSV**: Combine with `csv.reader` for proper CSV parsing with encoding handling
4. **Progress reporting**: Add optional progress callback for large files
