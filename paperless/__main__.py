#!/usr/bin/env python3
"""
Entry point for running paperless as a module.

This allows the package to be executed with:
    uv run python -m paperless

which will launch the CLI application.
"""

from paperless.cli.main import main

if __name__ == "__main__":
    main()
