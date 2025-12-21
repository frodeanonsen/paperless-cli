#!/usr/bin/env python3

import typer

from paperless.cli.commands import imports, tags, titles

app = typer.Typer(
    name="paperless",
    help="Paperless-ngx toolkit for managing documents via API",
    add_completion=False,
)

app.add_typer(tags.app, name="tags")
app.add_typer(titles.app, name="titles")
app.add_typer(imports.app, name="imports")


def main():
    """Main entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
