# Quiz — Module 0.1

Answer these questions to check your understanding. Try to answer without looking back at the lesson.

---

## Questions

### 1. Terminal Basics

What does the `cd` command do?

- A) Copy a directory
- B) Change the current directory
- C) Create a directory
- D) Count files in a directory

<details>
<summary>Answer</summary>

**B) Change the current directory**

`cd` stands for "change directory" and moves you to a different folder.

</details>

---

### 2. Virtual Environments

Why do we use virtual environments in Python projects?

- A) To make Python run faster
- B) To isolate project dependencies from other projects and system Python
- C) To encrypt our code
- D) To share code with teammates

<details>
<summary>Answer</summary>

**B) To isolate project dependencies from other projects and system Python**

Virtual environments let each project have its own packages without conflicts.

</details>

---

### 3. Git Branches

What is the purpose of creating a branch before making changes?

- A) To delete the main branch
- B) To work on changes without affecting the main codebase until they're reviewed
- C) To speed up git operations
- D) To automatically deploy code

<details>
<summary>Answer</summary>

**B) To work on changes without affecting the main codebase until they're reviewed**

Branches let you develop features in isolation before merging.

</details>

---

### 4. Reading Test Output

A test shows: `AssertionError: assert 5 == 3`

What does this tell you?

- A) The test expected 5 but got 3
- B) The test expected 3 but got 5
- C) Both values should be multiplied
- D) The test passed

<details>
<summary>Answer</summary>

**B) The test expected 3 but got 5**

In `assert actual == expected`, the left side is what your code produced (5), and the right side is what the test expected (3).

</details>

---

### 5. Make Commands

What does `make lab M=0.1` do in this course?

- A) Downloads module 0.1
- B) Runs the lab tests for module 0.1
- C) Creates a new lab
- D) Deletes the module

<details>
<summary>Answer</summary>

**B) Runs the lab tests for module 0.1**

The `make lab M=X` command runs pytest on the lab tests for the specified module.

</details>

---

### 6. Package Managers

What advantage does `uv` have over `pip`?

- A) It only works on Windows
- B) It's significantly faster (10-100x) due to its Rust-based resolver
- C) It doesn't need Python installed
- D) It automatically writes your code

<details>
<summary>Answer</summary>

**B) It's significantly faster (10-100x) due to its Rust-based resolver**

uv's Rust implementation makes dependency resolution much faster than pip.

</details>

---

### 7. Pull Requests

What must happen before a Pull Request is merged in a typical workflow?

- A) The PR must be open for at least 24 hours
- B) The code is reviewed and approved by a team member
- C) The author must delete their branch first
- D) All comments must be deleted

<details>
<summary>Answer</summary>

**B) The code is reviewed and approved by a team member**

GitHub Flow requires review before merging to ensure code quality.

</details>

---

### 8. Test-Driven Development

Why is it helpful that the lab tests are written before you implement the solution?

- A) Tests are easier to write before code
- B) You know exactly what behavior is expected before you start coding
- C) Python requires tests first
- D) It makes the tests run faster

<details>
<summary>Answer</summary>

**B) You know exactly what behavior is expected before you start coding**

Tests serve as a specification for what your code should do.

</details>

---

## Spaced Review

These questions review concepts from prerequisites or will be built upon in future modules.

### SR1: Python Functions (from prerequisites)

What does the following function return?

```python
def greet(name: str) -> str:
    message = f"Hello, {name}!"
    return message
```

When called as `greet("World")`?

<details>
<summary>Answer</summary>

It returns the string `"Hello, World!"`

The f-string interpolates the `name` variable into the template.

</details>

---

### SR2: Looking Ahead

In module 0.2, you'll build a "robust file reader" that handles encoding errors gracefully. Why might a data engineering pipeline encounter encoding errors?

<details>
<summary>Answer</summary>

Data comes from many sources — different systems, countries, and eras. A CSV from an old Windows system might be Latin-1 encoded while another is UTF-8. If your code assumes one encoding and encounters another, you get garbled characters or crashes. This is especially common in:

- Legacy systems
- International data (names with accents, non-Latin scripts)
- Files exported from different operating systems
- Mixed-source data warehouses

Module 0.2 teaches you to handle this gracefully.

</details>
