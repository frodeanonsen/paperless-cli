import time
from pathlib import Path
from typing import Annotated

import typer

from paperless.lib.context import ctx
from paperless.lib.utils import mtime_iso_datetime, parse_prefix

app = typer.Typer(help="Import commands")


@app.command("dir")
def import_directory_command(
    folder: Annotated[Path, typer.Argument(help="Folder containing files to import (non-recursive)")],
    apply: Annotated[
        bool,
        typer.Option(help="Actually upload files (otherwise dry-run)"),
    ] = False,
    check: Annotated[
        bool,
        typer.Option(help="Check if document already exists by original filename before uploading"),
    ] = False,
    sleep: Annotated[
        float,
        typer.Option(help="Sleep seconds between uploads"),
    ] = 0.0,
):
    """
    Import files from a folder to Paperless-ngx via REST API.

    Files are processed non-recursively (only files in the specified folder).
    If filename starts with YYYYMMDD, that date is extracted and used as the
    document created date. Otherwise, the file's modification time is used.

    Example:
        paperless imports dir /path/to/documents --apply
        paperless imports dir /path/to/documents --apply --sleep 0.1
    """
    client = ctx.get_client()

    if not folder.exists() or not folder.is_dir():
        typer.echo(f"ERROR: Not a folder: {folder}", err=True)
        raise typer.Exit(2)

    files = sorted([p for p in folder.iterdir() if p.is_file()])
    if not files:
        typer.echo(f"No files found in {folder}")
        return

    ok = 0
    failed = 0
    skipped = 0
    total = 0

    for p in files:
        stem = p.stem
        if stem.startswith("."):
            continue

        total += 1

        created_date, cleaned_title = parse_prefix(stem)

        title = stem
        if created_date is not None and cleaned_title is not None:
            title = cleaned_title
            created = created_date
            created_source = "filename YYYYMMDD"
        else:
            created = mtime_iso_datetime(p)
            created_source = "filesystem mtime"

        typer.echo(f"\nFILE: {p.name}")
        typer.echo(f"  title   : {title}")
        typer.echo(f"  created : {created} ({created_source})")

        if check:
            existing = client.find_document_by_title(title)
            if existing:
                typer.echo(f"  SKIPPED: Document already exists (ID: {existing.get('id')})")
                skipped += 1
                if sleep:
                    time.sleep(sleep)
                continue

        if not apply:
            continue

        try:
            resp = client.post_document(p, title=title, created=created)
            typer.echo(f"  uploaded: {resp}")
            ok += 1
        except Exception as e:
            typer.echo(f"  ERROR uploading {p.name}: {e}", err=True)
            failed += 1

        if sleep:
            time.sleep(sleep)

    typer.echo(f"\nDone. Total={total}, Uploaded={ok}, Failed={failed}, Skipped={skipped}")
