# 0.1 — Your Workstation

**Level:** L0 Onboarding | **Type:** Build | **Time:** 3–4 hours | **Prereqs:** Basic Python syntax
**Competencies:** Environment setup | **Foundations:** —

---

## Learning Objectives

By the end of this module you will be able to:

1. Navigate a Unix-style terminal and run commands confidently
2. Set up a Python development environment using `uv` and virtual environments
3. Use VS Code (or Codespaces/devcontainers) effectively for data engineering work
4. Apply git and GitHub flow for version-controlled collaboration
5. Run automated tests and interpret their output to fix bugs

---

## The Problem

It's your first day at Northpeak Outfitters, an outdoor gear retailer expanding across Europe and North America. You've been hired as an AI Data Engineer to help the team build data pipelines that power their AI-driven product recommendations and customer support systems.

Your manager sends you a Slack message: "Welcome! Clone the data-platform repo and run `make test`. It should pass. Then fix the broken supplier import and open a PR. Let me know when it's ready for review."

You open your laptop. Where do you even start?

This scenario is surprisingly common. Surveys of junior data engineers consistently find that **40-60% of onboarding time** is spent on environment setup and tooling rather than actual work. A 2023 Developer Experience survey found that developers who can run tests locally within their first day are 3x more likely to contribute code in their first week.

The difference between a productive first day and a frustrating first week often comes down to understanding your workstation.

---

## The Concept

Your workstation is the foundation for everything you'll build in this course. Think of it like a workshop: a carpenter needs to know where the tools are, how to use the saw, and how to maintain the workspace before building furniture.

### The Terminal: Your Command Center

The terminal (also called shell or command line) is where you control your computer with text commands. While GUIs are great for some tasks, the terminal gives you:

- **Speed**: Type commands faster than clicking through menus
- **Automation**: Chain commands together and save them as scripts
- **Universality**: Works the same on any Linux/Mac machine (and WSL on Windows)
- **Remote access**: The only interface when SSHing into servers

```
┌─────────────────────────────────────────────────┐
│  ~ $ ls                                         │
│  datasets/  aide/  tests/  Makefile  README.md  │
│  ~ $ cd datasets                                │
│  ~/datasets $ python -m generators.orders       │
│  Generated 1000 orders to orders.parquet        │
│  ~/datasets $                                   │
└─────────────────────────────────────────────────│
```

The prompt (`~ $`) shows your current directory. Commands like `ls` (list files), `cd` (change directory), and `python -m` (run a module) are your daily vocabulary.

### Python Environment: Isolation is Safety

Python projects need specific package versions. If Project A needs `pandas 1.5` and Project B needs `pandas 2.0`, installing both globally creates conflicts. Virtual environments solve this:

```mermaid
flowchart LR
    subgraph Global["Global Python"]
        G[Python 3.11]
    end

    subgraph VE1["Project A venv"]
        A1[Python 3.11]
        A2[pandas 1.5]
        A3[numpy 1.24]
    end

    subgraph VE2["Project B venv"]
        B1[Python 3.11]
        B2[pandas 2.0]
        B3[numpy 1.26]
    end

    G --> VE1
    G --> VE2
```

We use **uv** for package management because it's fast (10-100x faster than pip) and handles virtual environments automatically.

### Version Control: Time Travel for Code

Git tracks every change to your code, letting you:
- Undo mistakes
- See who changed what and when
- Work on multiple features simultaneously
- Collaborate without overwriting each other's work

```mermaid
gitGraph
    commit id: "Initial commit"
    commit id: "Add data loader"
    branch fix-encoding
    checkout fix-encoding
    commit id: "Handle UTF-8"
    commit id: "Add tests"
    checkout main
    merge fix-encoding id: "Merge PR #42"
    commit id: "Update docs"
```

**GitHub Flow** is a simple workflow:
1. Create a branch for your feature/fix
2. Make commits on that branch
3. Open a Pull Request for review
4. After approval, merge to main

### Make: Your Task Runner

Makefiles define common tasks as simple commands. Instead of remembering `python -m pytest tests/ -v --timeout=60`, you just run:

```bash
make test
```

The Makefile in this course handles setup, testing, grading, and more.

### Tests: Your Safety Net

Automated tests verify your code works correctly. When you change code, tests catch bugs before they reach production. A failing test is a gift—it tells you exactly what's broken.

```python
# tests/test_math.py
def test_addition():
    assert 1 + 1 == 2  # This passes


def test_broken():
    assert 1 + 1 == 3  # This fails with a clear message
```

---

## Build It

Let's set up your workstation step by step.

### Step 1: Terminal Setup

**On Mac/Linux**, open Terminal (Mac) or your preferred terminal emulator (Linux).

**On Windows**, install [Windows Subsystem for Linux (WSL2)](https://docs.microsoft.com/en-us/windows/wsl/install):

```bash
wsl --install
```

Restart and open Ubuntu from the Start menu. You now have a Linux terminal.

Verify your shell works:

```bash
echo "Hello from $(whoami) on $(hostname)"
pwd  # Print working directory
ls   # List files
```

### Step 2: Install uv

[uv](https://docs.astral.sh/uv/) is a fast Python package manager. Install it:

```bash
# Mac/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with Homebrew
brew install uv
```

Verify:

```bash
uv --version
# uv 0.4.x
```

### Step 3: Clone and Set Up the Repository

```bash
# Fork on GitHub first (click Fork button), then:
git clone https://github.com/YOUR_USERNAME/ai-data-engineer-from-zero-to-expert.git
cd ai-data-engineer-from-zero-to-expert

# Set up the project (creates venv, installs deps)
make setup
```

This creates a `.venv` folder with all dependencies isolated from your system Python.

### Step 4: Verify Everything Works

```bash
# Activate the environment (uv does this automatically for most commands)
source .venv/bin/activate

# Run the test suite
make test
```

You should see test output with green checkmarks for passing tests.

### Step 5: VS Code Setup (Recommended)

Install [VS Code](https://code.visualstudio.com/) and these extensions:
- **Python** (Microsoft)
- **Pylance** (Microsoft)
- **Ruff** (Astral)

Open the project:

```bash
code .
```

VS Code will detect the `.venv` and use it automatically. You can run tests directly in the editor.

### Step 6: Alternative — GitHub Codespaces

No local setup needed! On the GitHub repo page:
1. Click **Code** → **Codespaces** → **Create codespace on main**
2. Wait for the environment to build
3. You have a full VS Code in your browser with everything installed

---

## Use It

Let's practice with a real task.

### Running Your First Test

```bash
make lab M=0.1
```

You'll see output like:

```
modules/L0/workstation/lab/tests/test_workstation.py::test_hello_data_engineer FAILED
```

The test expects a function that returns a greeting. Your job is to make it pass.

### Reading the Test Output

When a test fails, pytest shows:
1. **Which test failed**: `test_hello_data_engineer`
2. **Where it failed**: The file and line number
3. **What was expected vs actual**: `AssertionError: assert 'Hello' == 'Goodbye'`

```
>       assert greeting == "Hello, Data Engineer!"
E       AssertionError: assert None == 'Hello, Data Engineer!'
E        +  where None = hello()
```

This tells you: the `hello()` function returned `None` but should return `"Hello, Data Engineer!"`.

### Fixing the Code

Open `modules/L0/workstation/lab/workstation.py` and implement the function:

```python
def hello() -> str:
    """Return the course greeting."""
    return "Hello, Data Engineer!"
```

Run the test again:

```bash
make lab M=0.1
```

Green checkmarks.

### Opening a PR

Commit your change and push:

```bash
git checkout -b fix/hello-function
git add modules/L0/workstation/lab/workstation.py
git commit -m "feat(0.1): implement hello function"
git push -u origin fix/hello-function
```

Go to GitHub and click **Compare & pull request**. Write a brief description and submit.

---

## Ship It

This module doesn't add code to `aide/`, but it establishes the workflow you'll use for every module:

1. Read the failing tests
2. Implement the solution
3. Verify tests pass locally
4. Open a PR

Future modules will add components to `aide/` that build on each other. Module 0.2 introduces `aide.io` for robust file reading.

---

## Failure Modes & Debugging

### "Command not found: uv"

**Symptom**: Terminal says `uv: command not found`

**Cause**: uv isn't in your PATH or wasn't installed

**Fix**: Re-run the install script and ensure `~/.cargo/bin` (or the installed path) is in your `~/.bashrc` or `~/.zshrc`:

```bash
export PATH="$HOME/.cargo/bin:$PATH"
source ~/.bashrc
```

**Foundation broken**: This is a setup issue, not a data foundation problem.

### "No module named 'aide'"

**Symptom**: Python can't find the aide package

**Cause**: Virtual environment not activated or not installed

**Fix**:
```bash
make setup
source .venv/bin/activate
```

**Foundation broken**: Environment isolation failure.

### "Tests pass locally but fail in CI"

**Symptom**: Green locally, red in GitHub Actions

**Cause**: Usually different Python versions, missing dependencies, or OS differences

**Fix**: Check the CI logs, ensure your `pyproject.toml` matches CI Python version, use the devcontainer for guaranteed consistency.

**Foundation broken**: F5 (Reproducibility) — your environment isn't reproducible.

---

## Going Deeper

### Why uv over pip?

uv uses a Rust-based resolver that's dramatically faster. For this course, `make setup` takes ~10 seconds with uv vs ~2 minutes with pip. At scale, this compounds: CI runs faster, developer iteration is quicker.

### Containerized Development

Devcontainers ensure identical environments across all machines. The `.devcontainer/` folder in this repo defines everything needed. This is how production teams maintain reproducibility across dozens of developers.

### SSH Keys for Git

For private repos or frequent pushing, SSH keys are more secure than HTTPS passwords:

```bash
ssh-keygen -t ed25519 -C "your@email.com"
cat ~/.ssh/id_ed25519.pub
# Add this to GitHub → Settings → SSH Keys
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands**:
- `make lab M=0.1` — Run lab tests
- `make grade M=0.1` — Grade your solution
- `make hint M=0.1 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.1` — Install reference code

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
| **Terminal** | "Command line", "shell", "bash" | A text-based interface for running programs by typing commands |
| **Virtual environment** | "venv", "virtualenv" | An isolated Python installation with its own packages, separate from the system Python |
| **Repository (repo)** | "The codebase", "the project" | A directory tracked by git containing all files and their version history |
| **Pull Request (PR)** | "PR", "merge request" | A proposal to merge changes from one branch into another, allowing review and discussion |

---

## Further Reading

1. [The Missing Semester of Your CS Education - Shell](https://missing.csail.mit.edu/2020/shell/) — MIT course on command-line tools
2. [uv Documentation](https://docs.astral.sh/uv/) — Official uv guide
3. [Pro Git Book](https://git-scm.com/book/en/v2) — Comprehensive git resource (free online)
4. [GitHub Flow Guide](https://docs.github.com/en/get-started/quickstart/github-flow) — Official GitHub workflow documentation
5. [pytest Documentation](https://docs.pytest.org/) — Testing framework we use throughout the course
