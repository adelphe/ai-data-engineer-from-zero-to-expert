# Contributing to AI Data Engineer

Thank you for your interest in improving this course! This document explains how to contribute.

## Quick Links

- [Issues](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues) - Report bugs or request features
- [Discussions](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/discussions) - Ask questions or share ideas
- [Code of Conduct](CODE_OF_CONDUCT.md) - Expected behavior

## Ways to Contribute

### Report a Bug

1. Search [existing issues](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues) first
2. If new, [create an issue](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/issues/new?template=bug_report.yml)
3. Include: module, steps to reproduce, error message, environment

### Improve Content

For typos, unclear explanations, or small improvements:

1. Click the edit button on GitHub
2. Make your changes
3. Submit a pull request

For larger changes, open an issue first to discuss.

### Add Examples or Exercises

We welcome additional practice problems:

1. Follow the existing format in `exercises.md`
2. Include solutions
3. Test that they work

### Translate Content

We're building translation support. Contact us in Discussions if interested.

## Development Setup

```bash
# Fork and clone
git clone https://github.com/YOUR-USERNAME/ai-data-engineer-from-zero-to-expert.git
cd ai-data-engineer-from-zero-to-expert

# Set up environment
make setup

# Run tests
make test

# Run linting
make lint
```

## Pull Request Process

1. **Branch**: Create from `main`
2. **Code**: Make focused changes
3. **Test**: Run `make lint && make test`
4. **Commit**: Use clear commit messages
5. **Submit**: Open a PR with a description

### Commit Messages

Follow conventional commits:

```
feat(module-1.4): add business rule validation exercise
fix(generator): correct order date generation
docs(readme): clarify installation steps
```

### PR Guidelines

- One logical change per PR
- Update tests if changing code
- Update docs if changing behavior
- Keep changes minimal and focused

## Code Style

We enforce style automatically:

```bash
# Format and lint
make lint-fix

# Type check
uv run mypy aide/
```

### Python Guidelines

- Type hints for all functions
- Docstrings for public functions
- Small, focused functions
- Tests for new functionality

### Content Guidelines

- Clear, concise explanations
- Concrete examples over theory
- Consistent terminology ([Glossary](docs/glossary.md))
- Production failure stories when relevant

## Review Process

1. Automated checks must pass
2. A maintainer will review
3. Address any feedback
4. Maintainer merges when ready

## License

By contributing, you agree your work will be licensed under:

- **MIT License** for code
- **CC BY 4.0** for content

## Questions?

- Open a [Discussion](https://github.com/ai-data-engineer/ai-data-engineer-from-zero-to-expert/discussions)
- Tag maintainers in an issue

Thank you for helping make this course better!
