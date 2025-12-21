# Paperless-ngx Toolkit

CLI tool for working with Paperless-ngx via the REST API.

This is a tool I mostly vibe coded for my own use, but it may be generally useful for others using Paperless-ngx.
Feel free to use and modify as you see fit.

## Setup

Set environment variables:

```bash
export PAPERLESS_URL="https://your-paperless-instance.com"
export PAPERLESS_API_TOKEN="your-api-token-here"
```

## Installation

Install the package in editable mode:

```bash
uv pip install -e .
```

This installs the `paperless` command-line tool with subcommands for managing tags, titles, and imports.

## Usage

The `paperless` CLI is organized into three main command groups:

- `paperless tags` - Tag management and metadata operations
- `paperless titles` - Document title cleanup operations
- `paperless imports` - Document import operations

### paperless tags add

Add tags, set correspondents, or document types based on content/title/filename matching.

```bash
# Dry run - search for "invoice" in content and show what would be tagged
uv run paperless tags add "invoice" --field=content --tag="Invoice"

# Actually apply changes
uv run paperless tags add "invoice" --field=content --tag="Invoice" --apply

# Use regex matching
uv run paperless tags add "invoice|receipt" --field=content --tag="Financial" --regex --apply

# Set correspondent only if currently empty
uv run paperless tags add "Bank Statement" --field=title --correspondent="My Bank" --only-if-empty --apply

# Create missing tags/correspondents
uv run paperless tags add "utility" --field=content --tag="Utilities" --create-missing --apply

# Add delay between API calls
uv run paperless tags add "tax" --field=content --tag="Tax" --sleep=0.1 --apply
```

**Options:**
- `--field=content|title|filename` - Field to search in (default: content)
- `--tag="Name"` - Tag to add
- `--correspondent="Name"` - Correspondent to set
- `--document-type="Type"` - Document type to set
- `--apply` - Actually make changes (omit for dry run)
- `--regex` - Treat search string as regex
- `--case-sensitive` - Case-sensitive matching
- `--create-missing` - Create tags/correspondents/types if they don't exist
- `--only-if-empty` - Only set correspondent/document-type if currently empty
- `--sleep=N` - Sleep N seconds between API calls

### paperless imports dir

Import documents from a directory (non-recursive).

Filenames starting with `YYYYMMDD Title` will use the date as document date and extract the title. Otherwise, uses filesystem mtime and filename as title.

```bash
# Dry run - show what would be uploaded
uv run paperless imports dir /path/to/documents

# Actually upload
uv run paperless imports dir /path/to/documents --apply

# Add delay between uploads
uv run paperless imports dir /path/to/documents --apply --sleep=0.1
```

**Options:**
- `--apply` - Actually upload documents (omit for dry run)
- `--sleep=N` - Sleep N seconds between uploads

### paperless titles fix_date

Fix document titles that start with `YYYYMMDD` by extracting the date and cleaning the title.

```bash
# Dry run - show what would be changed
uv run paperless titles fix_date

# Actually apply changes
uv run paperless titles fix_date --apply

# Only set document_date if currently empty
uv run paperless titles fix_date --apply --only-if-missing-date
```

**Options:**
- `--apply` - Actually make changes (omit for dry run)
- `--only-if-missing-date` - Only set document_date if currently empty

## Architecture

### Overview

The toolkit is built with a clean, modular architecture using Typer for CLI management and a dedicated API client for Paperless-ngx interactions.

```
┌─────────────────────────────────────────────────────────────┐
│                     paperless CLI                            │
│                    (Entry Point)                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┴──────────────┐
        │      cli/main.py             │
        │  (Command Registration)      │
        └──────────────┬───────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
   │  tags   │   │ titles  │   │ imports │
   │  .app   │   │  .app   │   │  .app   │
   └────┬────┘   └────┬────┘   └────┬────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
                ┌──────▼──────┐
                │   context   │
                │  .get_client│
                └──────┬──────┘
                       │
                ┌──────▼──────────┐
                │ PaperlessClient │
                │   (API Wrapper) │
                └─────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
   │ Session │   │  utils  │   │   API   │
   │  Reuse  │   │ (dates, │   │ Methods │
   │         │   │matchers)│   │         │
   └─────────┘   └─────────┘   └─────────┘
```

### Project Structure

```
paperless/
├── paperless/
│   ├── __init__.py
│   ├── __main__.py                    # Entry point for python -m paperless
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── main.py                    # Main CLI app with command registration
│   │   └── commands/
│   │       ├── __init__.py
│   │       ├── tags.py                # All tag commands
│   │       ├── titles.py              # All title commands
│   │       └── imports.py             # All import commands
│   └── lib/
│       ├── __init__.py
│       ├── client.py                  # PaperlessClient class
│       ├── context.py                 # Application context
│       └── utils/
│           ├── __init__.py
│           ├── dates.py               # Date parsing utilities
│           └── matchers.py            # Text matching utilities
├── pyproject.toml
└── README.md
```

### Core Components

#### Command Organization

The CLI uses Typer's native command group pattern. Each command group (tags, titles, imports) is a single module that exports a `typer.Typer()` instance. The main app registers these groups:

```python
# cli/main.py
app = typer.Typer(name="paperless", help="Paperless-ngx toolkit")
app.add_typer(tags.app, name="tags")
app.add_typer(titles.app, name="titles")
app.add_typer(imports.app, name="imports")
```

Each command module follows this pattern:

```python
# cli/commands/tags.py
app = typer.Typer(help="Tag management commands")

@app.command("add")
def add_tag_command(...):
    client = ctx.get_client()
    # Implementation
```

#### API Client

All Paperless-ngx API interactions are encapsulated in the `PaperlessClient` class located in `lib/client.py`. This provides:

- **Session reuse**: A single `requests.Session` is created and reused for all API calls, enabling connection pooling and improved performance
- **Clean interface**: Methods like `iter_documents()`, `get_document()`, `patch_document()` provide a clear API
- **Centralized configuration**: API credentials and base URL are managed in one place
- **Easy testing**: Commands can mock the client instead of individual API calls

Example usage:

```python
client = PaperlessClient.from_env()  # Load from environment variables
for doc in client.iter_documents():
    print(doc['title'])
```

#### Application Context

The `AppContext` class in `lib/context.py` manages shared state across command execution:

```python
class AppContext:
    def get_client(self) -> PaperlessClient:
        if self._client is None:
            self._client = PaperlessClient.from_env()
        return self._client

ctx = AppContext()  # Global context instance
```

This provides:
- **Lazy loading**: Client is only created when first needed
- **Singleton pattern**: Same client instance used throughout command execution
- **Dependency injection**: Commands get the client through the context rather than creating it themselves

#### Utility Modules

Common functionality is organized in `lib/utils/`:

- `dates.py` - Date parsing (`parse_yyyymmdd`, `parse_prefix`, `mtime_iso_datetime`)
- `matchers.py` - Text matching (`build_matcher` for regex/substring/case-sensitive matching)

These utilities are reusable across commands and easy to test independently.

### Performance Features

- **Connection pooling**: The client's session reuses TCP connections
- **Pagination**: Documents are fetched using iterators to avoid loading everything into memory
- **Rate limiting**: Commands support `--sleep` option to throttle API calls
- **Lazy loading**: API client is only created when needed

### Adding New Commands

To add a command to an existing group, edit the appropriate module:

```python
# In commands/tags.py
@app.command("rename")
def rename_tag(old: str, new: str, apply: bool = False):
    """Rename a tag."""
    client = ctx.get_client()
    # Implementation
```

To add a new command group:

1. Create `commands/newgroup.py` with a `typer.Typer()` instance
2. Add to `cli/main.py`: `app.add_typer(newgroup.app, name="newgroup")`
3. Export from `commands/__init__.py`

### Environment Configuration

The toolkit requires two environment variables:

- `PAPERLESS_URL` - Base URL of your Paperless-ngx instance
- `PAPERLESS_API_TOKEN` - API authentication token

These are loaded automatically by `PaperlessClient.from_env()` when the first command executes.
