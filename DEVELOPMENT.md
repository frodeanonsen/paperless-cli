# Development Guide

This document describes how to maintain code quality in this project.

## Prerequisites

- **Devbox**: Manages the development environment (includes uv, ruff, basedpyright, pre-commit, just)
- **direnv**: Automatically loads environment variables when you `cd` into the project
- **just**: Command runner (included in devbox, or install separately from https://just.systems/)

## Setup

1. Install the package in editable mode:
   ```bash
   just install
   # or
   uv pip install -e .
   ```

2. Install pre-commit hooks (recommended):
   ```bash
   just pre-commit-install
   # or
   pre-commit install
   ```

## Code Quality Tools

### Ruff (Linter & Formatter)

**Ruff** is an extremely fast Python linter and formatter that replaces multiple tools (flake8, isort, black, etc.).

```bash
# Run linter
just lint
# or
ruff check paperless

# Auto-fix linting issues
ruff check --fix paperless

# Format code
just format
# or
ruff format paperless

# Check formatting without modifying files
just format-check
# or
ruff format --check paperless
```

Configuration is in `[tool.ruff]` section of `pyproject.toml`.

### Basedpyright (Type Checker)

**Basedpyright** is a type checker for Python (community fork of Pyright with better defaults).

```bash
# Run type checker
just typecheck
# or
basedpyright --level error paperless

# Check specific file
basedpyright --level error paperless/cli/commands/imports.py
```

Configuration is in `[tool.basedpyright]` section of `pyproject.toml`.

## Running All Checks

```bash
# Run all quality checks at once
just check
```

This runs:
1. Ruff linter
2. Ruff formatter check
3. Basedpyright type checker

## Auto-fixing Issues

```bash
# Auto-fix linting issues and format code
just fix
```

This runs:
1. `ruff check --fix` - fixes auto-fixable linting issues
2. `ruff format` - formats code

## Pre-commit Hooks

Pre-commit hooks automatically run quality checks before each commit.

```bash
# Install hooks (one time)
just pre-commit-install

# Run manually on all files
just pre-commit-run

# Update hook versions
just pre-commit-update
```

The hooks will:
- Run ruff linter with auto-fix
- Run ruff formatter
- Run basedpyright type checker
- Check for trailing whitespace
- Check for proper file endings
- Validate YAML files
- Check for large files
- Check for merge conflicts

If any check fails, the commit is aborted. Fix the issues and try again.

## Devbox Scripts

Devbox provides convenient scripts:

```bash
# Run linter
devbox run lint

# Format code
devbox run format

# Check formatting
devbox run format-check

# Type check
devbox run typecheck

# Run all checks
devbox run check

# Auto-fix and format
devbox run fix
```

## Continuous Integration

GitHub Actions automatically runs all quality checks on:
- Push to main/master branch
- Pull requests to main/master branch

See `.github/workflows/ci.yml` for the CI configuration.

## Best Practices

### Type Annotations

Always add type annotations to function signatures:

```python
# Good
def process_document(doc_id: int, title: str) -> Dict[str, Any]:
    ...

# Bad
def process_document(doc_id, title):
    ...
```

### Handling Optional Values

Use proper null checks when dealing with optional values:

```python
# Good
if value is not None:
    process(value)

# Bad (type error if value can be None)
process(value)
```

### Imports

Ruff automatically sorts and organizes imports according to the isort standard.

### Line Length

Maximum line length is 88 characters (Black/Ruff default).

## Troubleshooting

### Type Errors

If you get type errors:
1. Make sure all function parameters and return types are annotated
2. Handle `None` cases explicitly with `Optional[T]` and null checks
3. Use `Any` sparingly, only when truly necessary

### Linting Errors

If you get linting errors that you believe are false positives:
1. First, double-check if the rule is catching a real issue
2. If it's truly a false positive, you can ignore it inline:
   ```python
   result = some_function()  # noqa: E501
   ```
3. Or disable a rule in `pyproject.toml` under `[tool.ruff.lint]`

### Pre-commit Failures

If pre-commit fails:
1. Read the error message carefully
2. Run `just fix` to auto-fix what can be fixed
3. Manually fix remaining issues
4. Stage the fixes: `git add -u`
5. Try committing again

## Quick Reference

| Command | Description |
|---------|-------------|
| `just install` | Install package in editable mode |
| `just lint` | Run linter |
| `just format` | Format code |
| `just format-check` | Check formatting |
| `just typecheck` | Run type checker |
| `just check` | Run all checks |
| `just fix` | Auto-fix and format |
| `just pre-commit-install` | Install pre-commit hooks |
| `just pre-commit-run` | Run pre-commit on all files |
| `just pre-commit-update` | Update pre-commit hooks |

## Resources

- [just Documentation](https://just.systems/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [Basedpyright Documentation](https://docs.basedpyright.com/)
- [Pre-commit Documentation](https://pre-commit.com/)
- [uv Documentation](https://docs.astral.sh/uv/)