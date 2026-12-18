# AI Data Engineer: From Zero to Expert

Build the data foundation that makes AI agents reliable.

[![CI](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/actions/workflows/ci.yml/badge.svg)](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/actions/workflows/ci.yml)
[![Docs](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/actions/workflows/docs.yml/badge.svg)](https://ai-data-engineer.github.io/ai-data-engineer-from-zero-to-expert/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

## The Problem

AI agents fail silently when their data is stale, inconsistent, or untrustworthy. Most courses teach you to build RAG demos but not production systems.

## The Solution

This hands-on course teaches you to build **agent-ready data systems** through 36 modules, 5 projects, and a capstone. You'll work with realistic data, encounter real failures, and build infrastructure that actually works.

## The Seven Foundations

Every module connects to these agent-ready foundations:

| # | Foundation | Why It Matters |
|---|------------|----------------|
| F1 | **Freshness** | Stale data = wrong answers |
| F2 | **Data Quality** | Garbage in = garbage out |
| F3 | **Semantic Clarity** | Conflicting definitions = confused agents |
| F4 | **Access Control** | No guardrails = security disasters |
| F5 | **Lineage** | No provenance = no accountability |
| F6 | **Human-in-the-Loop** | Full automation = uncontrolled risk |
| F7 | **Observability** | No visibility = silent failures |

## Get Started in 2 Minutes

### Option 1: GitHub Codespaces (Recommended)

Click **Code** > **Codespaces** > **Create codespace**. Done.

### Option 2: Local Setup

```bash
git clone https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert.git
cd ai-data-engineer-from-zero-to-expert

# Install uv (fast Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Set up everything
make setup

# Verify it works
make test
```

## Course Structure

| Level | Focus | Modules | Hours | Gate Project |
|-------|-------|---------|-------|--------------|
| **L0** | Onboarding | 0.1-0.6 | 22-28 | Data Detective |
| **L1** | Foundations | 1.1-1.5 | 25-30 | Clean Training Set |
| **L2** | RAG Systems | 2.1-2.7 | 40-50 | DocChat v1 |
| **L3** | Operations | 3.1-3.8 | 50-60 | Silent Drift Incident |
| **L4** | Expert | 4.1-4.10 | 50-65 | Capstone (5 tracks) |

[View full syllabus](docs/syllabus.md)

## How It Works

Each module follows the same pattern:

1. **Learn** - Read the lesson (README.md)
2. **Practice** - Work through exercises
3. **Build** - Complete the lab
4. **Assess** - Take the quiz
5. **Advance** - Move to the next module

```bash
# Start a module
cat modules/L1/1.4-quality/README.md

# Run the lab tests
make lab M=1.4

# Get a hint if stuck
make hint M=1.4 N=1

# Check your grade
make grade M=1.4
```

## Key Features

- **Offline-first**: All graded tests pass without API keys or network
- **Realistic data**: 500K+ records from a fictional outdoor retailer
- **Built-in failures**: Injected defects teach debugging skills
- **Progressive difficulty**: From basics to agent-ready production systems
- **Industry context**: "In industry" boxes show real-world tools

## Documentation

- [Installation Guide](docs/getting-started/installation.md)
- [Syllabus](docs/syllabus.md)
- [Glossary](docs/glossary.md)
- [Troubleshooting](docs/troubleshooting.md)

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md).

## Community

- [GitHub Discussions](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/discussions) - Questions and discussions
- [Issues](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues) - Bug reports and feature requests

## License

- **Code**: MIT License
- **Content**: CC BY 4.0

See [LICENSE](LICENSE) for details.
