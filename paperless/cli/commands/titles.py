from typing import Annotated

import typer

from paperless.lib.context import ctx
from paperless.lib.utils import parse_prefix

app = typer.Typer(help="Title management commands")


@app.command("fix_date")
def fix_date_command(
    apply: Annotated[
        bool,
        typer.Option(help="Actually apply changes (otherwise dry-run)"),
    ] = False,
    only_if_missing_date: Annotated[
        bool,
        typer.Option(help="Set document_date only if it is missing/empty"),
    ] = False,
):
    """
    Fix document titles by extracting YYYYMMDD date prefixes.

    Finds documents with titles like "YYYYMMDD Title Text" and:
    - Removes the date prefix from the title
    - Sets the document_date to the extracted date

    Example:
        paperless titles fix_date --apply
        paperless titles fix_date --only-if-missing-date --apply
    """
    client = ctx.get_client()

    changed = 0
    matched = 0

    typer.echo(f"{'APPLY' if apply else 'DRY RUN'} mode")
    typer.echo(f"Base URL: {client.base_url}")
    if only_if_missing_date:
        typer.echo("Will set document_date only if it is missing/empty.")

    for doc in client.iter_documents(page_size=100):
        doc_id = doc.get("id")
        title = (doc.get("title") or "").strip()
        if not doc_id or not title:
            continue

        new_doc_date, new_title = parse_prefix(title)
        if not new_doc_date:
            continue

        matched += 1

        current_doc_date = None
        if only_if_missing_date:
            full = client.get_document(doc_id)
            current_doc_date = full.get("document_date")

        payload = {"title": new_title}
        if not only_if_missing_date or not current_doc_date:
            payload["document_date"] = new_doc_date

        would_change_date = "document_date" in payload and payload["document_date"] != current_doc_date
        would_change_title = new_title != title
        if not would_change_title and not would_change_date and only_if_missing_date:
            continue

        typer.echo(f"[MATCH] id={doc_id}")
        typer.echo(f"  old title: {title}")
        typer.echo(f"  new title: {new_title}")
        if "document_date" in payload:
            if current_doc_date is not None:
                typer.echo(f"  old date : {current_doc_date}")
            typer.echo(f"  new date : {new_doc_date}")
        else:
            typer.echo("  date     : unchanged (only-if-missing-date)")

        if apply:
            client.patch_document(doc_id, payload)
            changed += 1

    typer.echo()
    typer.echo(f"Matched: {matched}")
    typer.echo(f"Updated: {changed}" if apply else "Updated: 0 (dry run)")


@app.command("clean")
def clean_command(
    apply: Annotated[
        bool,
        typer.Option(help="Actually apply changes (otherwise dry-run)"),
    ] = False,
):
    """
    Clean document titles by replacing underscores with spaces.

    Finds documents with titles containing underscores and replaces them with spaces.

    Example:
        paperless titles clean --apply
    """
    client = ctx.get_client()

    changed = 0
    matched = 0

    typer.echo(f"{'APPLY' if apply else 'DRY RUN'} mode")
    typer.echo(f"Base URL: {client.base_url}")

    for doc in client.iter_documents(page_size=100):
        doc_id = doc.get("id")
        title = (doc.get("title") or "").strip()
        if not doc_id or not title:
            continue

        if "_" not in title:
            continue

        matched += 1
        new_title = title.replace("_", " ")

        typer.echo(f"[MATCH] id={doc_id}")
        typer.echo(f"  old title: {title}")
        typer.echo(f"  new title: {new_title}")

        if apply:
            client.patch_document(doc_id, {"title": new_title})
            changed += 1

    typer.echo()
    typer.echo(f"Matched: {matched}")
    typer.echo(f"Updated: {changed}" if apply else "Updated: 0 (dry run)")
