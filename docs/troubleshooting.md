# Troubleshooting

Solutions to common problems.

## Installation Issues

### "uv: command not found"

The uv package manager isn't in your PATH.

```bash
# Add to PATH (bash)
echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

# Or reinstall
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### "Python 3.11 not found"

Install Python 3.11:

=== "macOS"

    ```bash
    brew install python@3.11
    ```

=== "Ubuntu/Debian"

    ```bash
    sudo apt update
    sudo apt install python3.11 python3.11-venv
    ```

=== "Windows (WSL)"

    ```bash
    sudo apt update
    sudo apt install python3.11 python3.11-venv
    ```

### "ModuleNotFoundError" during setup

Dependencies may not have installed correctly:

```bash
uv sync --all-extras --refresh
```

## Test Failures

### Tests timeout

Increase the timeout:

```bash
PYTEST_TIMEOUT=180 make test
```

### "HashingEmbedder produces different results"

Check your NumPy version:

```bash
python -c "import numpy; print(numpy.__version__)"
```

The course requires NumPy >= 1.26.0 for consistent random number generation.

### "Generator checksums don't match"

Regenerate with the correct seed:

```bash
make generate SEED=42
make generate-check
```

## Lab Issues

### "Starter code already passes"

This is a bug. Please [report it](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues).

### "Can't find test file"

Make sure you're running from the repository root:

```bash
pwd  # Should be .../ai-data-engineer-from-zero-to-expert
make lab M=1.4
```

## Docker Issues

### "Cannot connect to Docker daemon"

Make sure Docker is running:

```bash
# macOS
open -a Docker

# Linux
sudo systemctl start docker
```

### "Port already in use"

Another service is using the port. Find and stop it:

```bash
# Find what's using port 9001
lsof -i :9001

# Or use different ports
docker compose --profile observability up -d --scale prometheus=0
```

## Local LLM Issues

### "Ollama not responding"

Check if Ollama is running:

```bash
ollama list
```

If not, start it:

```bash
make llm-up
```

### "Model too slow"

Try a smaller model:

```bash
ollama pull llama3.2:1b
export OLLAMA_MODEL=llama3.2:1b
```

### "Out of memory"

The default model (Llama 3.2 3B) needs ~8GB RAM. If you have less:

1. Use MockLLM for graded work (always works)
2. Use a smaller model for demos
3. Use cloud LLM if you have API credits

## Still Stuck?

1. Search [existing issues](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues)
2. Ask in [Discussions](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/discussions)
3. Open a new issue with:
   - Your OS and Python version
   - The exact error message
   - Steps to reproduce
