# Contributing

Thank you for your interest in improving the AI Data Engineer course!

## Ways to Contribute

### Report Issues

Found a bug or unclear explanation?

1. Check [existing issues](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues)
2. If new, [open an issue](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues/new/choose)

### Fix Typos and Improve Content

1. Fork the repository
2. Make your changes
3. Submit a pull request

For small fixes, you can edit directly on GitHub.

### Add Examples or Exercises

We welcome additional practice problems! Please:

1. Follow the existing format
2. Include solutions
3. Test that they work

### Translate Content

We're building support for translations. See `i18n/` for the structure.

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR-USERNAME/ai-data-engineer-from-zero-to-expert.git
cd ai-data-engineer-from-zero-to-expert

# Set up development environment
make setup

# Run tests
make test

# Run linting
make lint
```

## Pull Request Process

1. Create a branch from `main`
2. Make your changes
3. Run `make lint` and `make test`
4. Submit a PR with a clear description

### PR Guidelines

- Keep changes focused (one fix/feature per PR)
- Update documentation if needed
- Add tests for new functionality
- Follow existing code style

## Code Style

We use:

- **Ruff** for Python linting and formatting
- **mypy** for type checking
- **pre-commit** hooks to enforce style

Run before committing:

```bash
make lint-fix
```

## Content Guidelines

### Lessons

- Clear, concise explanations
- Concrete examples over abstract concepts
- Production failure stories when relevant
- Consistent terminology (see [Glossary](glossary.md))

### Code

- Typed Python with docstrings
- Small, readable functions
- Tests for all functionality

## License

By contributing, you agree that your contributions will be licensed under:

- **MIT License** for code
- **CC BY 4.0** for content

## Questions?

Ask in [Discussions](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/discussions) or reach out to the maintainers.
