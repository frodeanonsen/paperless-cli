import time
from typing import Annotated

import typer

from paperless.lib.context import ctx
from paperless.lib.utils import build_matcher

app = typer.Typer(help="Tag management commands")


@app.command("add")
def add_tag_command(
    needle: Annotated[str, typer.Argument(help="Text to search for in documents")],
    field: Annotated[
        str,
        typer.Option(help="Field to search in: content, title, or filename"),
    ] = "content",
    tag: Annotated[
        str | None,
        typer.Option(help="Tag name to add to matching documents"),
    ] = None,
    correspondent: Annotated[
        str | None,
        typer.Option(help="Correspondent name to set on matching documents"),
    ] = None,
    document_type: Annotated[
        str | None,
        typer.Option(help="Document type name to set on matching documents"),
    ] = None,
    apply: Annotated[
        bool,
        typer.Option(help="Actually apply changes (otherwise dry-run)"),
    ] = False,
    regex: Annotated[
        bool,
        typer.Option(help="Treat needle as a regular expression"),
    ] = False,
    case_sensitive: Annotated[
        bool,
        typer.Option(help="Use case-sensitive matching"),
    ] = False,
    create_missing: Annotated[
        bool,
        typer.Option(help="Create tags/correspondents/document types if they don't exist"),
    ] = False,
    only_if_empty: Annotated[
        bool,
        typer.Option(help="Only set correspondent/document_type if currently empty"),
    ] = False,
    sleep: Annotated[
        float,
        typer.Option(help="Sleep seconds between operations"),
    ] = 0.0,
):
    """
    Search documents and add tags or set correspondent/document type.

    Example:
        paperless tags add "invoice" --field=content --tag="Finance" --apply
    """
    client = ctx.get_client()

    if field not in ("content", "title", "filename"):
        typer.echo("ERROR: --field must be one of: content, title, filename", err=True)
        raise typer.Exit(2)

    if not any([tag, correspondent, document_type]):
        typer.echo(
            "ERROR: Provide at least one action: --tag, --correspondent, --document-type",
            err=True,
        )
        raise typer.Exit(2)

    matcher = build_matcher(needle, regex, case_sensitive)

    allow_create = apply and create_missing

    tag_id = client.ensure_named_object_id("tags", tag, create=allow_create) if tag else None
    corr_id = (
        client.ensure_named_object_id("correspondents", correspondent, create=allow_create) if correspondent else None
    )
    dtype_id = (
        client.ensure_named_object_id("document_types", document_type, create=allow_create) if document_type else None
    )

    if apply:
        if tag and tag_id is None:
            typer.echo(
                f"ERROR: Tag {tag!r} not found. Use --create-missing to create it.",
                err=True,
            )
            raise typer.Exit(2)
        if correspondent and corr_id is None:
            typer.echo(
                f"ERROR: Correspondent {correspondent!r} not found. Use --create-missing to create it.",
                err=True,
            )
            raise typer.Exit(2)
        if document_type and dtype_id is None:
            typer.echo(
                f"ERROR: Document type {document_type!r} not found. Use --create-missing to create it.",
                err=True,
            )
            raise typer.Exit(2)

    typer.echo(f"{'APPLY' if apply else 'DRY RUN'} mode")
    typer.echo(f"Field: {field}")
    typer.echo(f"Needle: {needle!r} ({'regex' if regex else 'substring'})")
    if tag:
        typer.echo(f"Action: add tag {tag!r} (id={tag_id if tag_id else 'n/a'})")
    if correspondent:
        typer.echo(f"Action: set correspondent {correspondent!r} (id={corr_id if corr_id else 'n/a'})")
    if document_type:
        typer.echo(f"Action: set document_type {document_type!r} (id={dtype_id if dtype_id else 'n/a'})")
    if only_if_empty:
        typer.echo("Guard: only set correspondent/document_type if currently empty.")
    if create_missing:
        typer.echo("Will create missing objects (only in APPLY mode).")

    matched = 0
    updated = 0

    for doc in client.iter_documents(page_size=100):
        doc_id = doc.get("id")
        if not doc_id:
            continue

        if field == "title":
            text = doc.get("title") or ""
            if not matcher(text):
                if sleep:
                    time.sleep(sleep)
                continue
            full = client.get_document(int(doc_id))
        else:
            full = client.get_document(int(doc_id))
            if field == "content":
                text = full.get("content") or ""
            else:
                text = full.get("original_file_name") or ""
            if not text or not matcher(text):
                if sleep:
                    time.sleep(sleep)
                continue

        matched += 1
        title = full.get("title") or ""
        payload = {}

        if tag_id is not None:
            current_tag_ids = [int(x) for x in (full.get("tags") or [])]
            if tag_id not in current_tag_ids:
                payload["tags"] = sorted(set(current_tag_ids + [tag_id]))

        if corr_id is not None:
            current_corr = full.get("correspondent")
            if only_if_empty:
                if not current_corr:
                    payload["correspondent"] = corr_id
            else:
                if current_corr != corr_id:
                    payload["correspondent"] = corr_id

        if dtype_id is not None:
            current_dtype = full.get("document_type")
            if only_if_empty:
                if not current_dtype:
                    payload["document_type"] = dtype_id
            else:
                if current_dtype != dtype_id:
                    payload["document_type"] = dtype_id

        if not payload:
            typer.echo(f"[HIT] id={doc_id} title={title!r} (no changes needed)")
            if sleep:
                time.sleep(sleep)
            continue

        typer.echo(f"[HIT] id={doc_id} title={title!r} -> changes: {list(payload.keys())}")

        if apply:
            client.patch_document(int(doc_id), payload)
            updated += 1

        if sleep:
            time.sleep(sleep)

    typer.echo()
    typer.echo(f"Matched: {matched}")
    typer.echo(f"Updated: {updated}" if apply else "Updated: 0 (dry run)")
