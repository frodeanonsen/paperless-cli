# justfile for paperless project
# Run `just` or `just --list` to see available commands

# Default recipe to display help
default:
    @just --list

# Install the package in editable mode
install:
    uv pip install -e .

# Run ruff linter
lint:
    ruff check paperless

# Format code with ruff
format:
    ruff format paperless

# Check code formatting without modifying
format-check:
    ruff format --check paperless

# Run basedpyright type checker
typecheck:
    basedpyright --level error paperless

# Run all checks (lint + format-check + typecheck)
check: lint format-check typecheck
    @echo "✓ All checks passed!"

# Auto-fix linting issues and format code
fix:
    ruff check --fix paperless
    ruff format paperless

# Run tests
test:
    @echo "Error: no test specified"
    @exit 1

# Remove build artifacts and caches
clean:
    rm -rf .ruff_cache
    rm -rf .pytest_cache
    rm -rf *.egg-info
    rm -rf build/
    rm -rf dist/
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete

# Install pre-commit hooks
pre-commit-install:
    pre-commit install

# Run pre-commit on all files
pre-commit-run:
    pre-commit run --all-files

# Update pre-commit hooks
pre-commit-update:
    pre-commit autoupdate
