# Lab 0.1 — Your First Contribution

## Context

You've just joined Northpeak Outfitters. Your manager has asked you to verify your environment is set up correctly and make a small contribution to prove you're ready to work on the codebase.

The team uses a simple convention: every new team member implements a few utility functions in their first PR. It's a rite of passage and verifies:
- You can clone and set up the repo
- You can run tests locally
- You understand the git workflow
- You can open a PR

## Tasks

### Task 1: Environment Setup

1. Fork the repository on GitHub
2. Clone your fork locally
3. Run `make setup` to install dependencies
4. Verify the setup by running `make test` (some tests may fail — that's expected)

### Task 2: Implement the Functions

The test at `modules/L0/workstation/lab/tests/test_workstation.py` expects certain functions to work. Open the starter file and implement:

1. `hello()` — Returns the standard course greeting
2. `northpeak_welcome(name: str)` — Returns a personalized welcome message
3. `count_files(directory: Path)` — Counts files in a directory (not recursive)

### Task 3: Run the Tests

```bash
make lab M=0.1
```

All tests should pass with green checkmarks.

### Task 4: Commit and Push

```bash
git checkout -b feat/workstation-lab
git add modules/L0/workstation/lab/workstation.py
git commit -m "feat(0.1): implement workstation lab functions"
git push -u origin feat/workstation-lab
```

### Task 5: Open a Pull Request

Go to your fork on GitHub and open a Pull Request to the `main` branch of your fork.

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| `hello()` returns exact greeting | `test_hello_data_engineer` | 25 |
| `northpeak_welcome()` formats name correctly | `test_northpeak_welcome` | 25 |
| `northpeak_welcome()` handles edge cases | `test_welcome_edge_cases` | 15 |
| `count_files()` returns correct count | `test_count_files` | 20 |
| `count_files()` handles empty directory | `test_count_files_empty` | 15 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=0.1

# Run with verbose output
uv run pytest modules/L0/workstation/lab/tests/ -v

# Run a specific test
uv run pytest modules/L0/workstation/lab/tests/test_workstation.py::test_hello_data_engineer -v
```

---

## Common Errors and What They Mean

### `ModuleNotFoundError: No module named 'aide'`

**Meaning**: The virtual environment isn't activated or wasn't set up properly.

**Fix**: Run `make setup` again, then `source .venv/bin/activate`.

### `AssertionError: assert None == 'Hello, Data Engineer!'`

**Meaning**: Your function is returning `None` instead of a string. This happens when you forget to include a `return` statement.

**Fix**: Add `return "..."` to your function.

### `TypeError: count_files() takes 0 positional arguments but 1 was given`

**Meaning**: Your function signature doesn't match what the test expects. The test passes a `Path` argument.

**Fix**: Make sure your function is defined as `def count_files(directory: Path) -> int:`

### `PermissionError: [Errno 13] Permission denied`

**Meaning**: You're trying to access a file or directory you don't have permission for.

**Fix**: Make sure you're working in your cloned repo directory, not in `/` or another system directory.

### `FileNotFoundError: No such file or directory`

**Meaning**: The path you're checking doesn't exist.

**Fix**: The `count_files` function should handle this gracefully by checking if the directory exists first.

---

## Stretch Goals (Ungraded)

1. **Add type hints**: Make sure all your functions have proper type annotations
2. **Add docstrings**: Document what each function does
3. **Handle Unicode names**: Make `northpeak_welcome()` work with names like "José" or "田中"
4. **Write your own test**: Add a test case in a new file `test_my_cases.py`
