# Paperless toolkit

This repo contains a cli tool working with Paperless-ngx.

Always use the docs for the latest version of paperless-ngx: https://docs.paperless-ngx.com/

Do not write any documentation other than simple inline comments unless explicitly asked to.


## Dependencies
Dependencies are managed with Devbox. See devbox.json for details.
Python dependencies are managed with uv. See pyproject.toml for details.
Environment is managed by direnv in the .envrc file.

## Task Runner
This project uses `just` as the command runner (not make). See justfile for available commands.
Run `just` or `just --list` to see all available commands.


## Installation

Install the package in editable mode:

```bash
uv pip install -e .
```

This installs the command-line tool: `paperless`


## Development

Environment is automatically sourced by direnv when you `cd` into the repo. This also includes devbox environment and provides access to uv.

To run the tool:

```bash
paperless titles fix_date 
```

To run scripts directly without installation:

```bash
uv run python -m paperless titles fix_date
```

## Development Commands

Run quality checks:

```bash
just check          # Run all checks (lint + format + typecheck)
just fix            # Auto-fix linting and format code
just lint           # Run linter only
just format         # Format code
just typecheck      # Run type checker
```
