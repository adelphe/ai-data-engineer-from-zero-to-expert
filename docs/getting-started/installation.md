# Installation

Get the course environment running in under 2 minutes.

## Prerequisites

- Python 3.11 or later
- Git
- 8GB RAM minimum (16GB recommended for local LLM)

## Quick Start

### Option 1: GitHub Codespaces (Recommended)

The fastest way to start. No local setup required.

1. Click the "Code" button on GitHub
2. Select "Codespaces" tab
3. Click "Create codespace on main"

The environment will be ready in about 2 minutes.

### Option 2: Local Setup

```bash
# Clone the repository
git clone https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert.git
cd ai-data-engineer-from-zero-to-expert

# Install uv (fast Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Set up the environment
make setup
```

## Verify Installation

```bash
# Run the test suite
make test

# If all tests pass, you're ready!
```

## Optional: Local LLM

For the full experience with real model outputs:

```bash
# Install Ollama (macOS)
brew install ollama

# Or on Linux
curl -fsSL https://ollama.com/install.sh | sh

# Start the LLM
make llm-up
```

## Troubleshooting

### "Command not found: uv"

Make sure uv is in your PATH:

```bash
source ~/.bashrc  # or ~/.zshrc
```

### "Python 3.11 not found"

Install Python 3.11:

```bash
# macOS
brew install python@3.11

# Ubuntu/Debian
sudo apt install python3.11
```

### Tests fail with timeout

Increase the timeout:

```bash
PYTEST_TIMEOUT=120 make test
```

See [Troubleshooting](../troubleshooting.md) for more help.
