import os
import sys
from collections.abc import Iterator
from typing import Any

import requests


class PaperlessClient:
    """Client for interacting with Paperless-ngx API."""

    def __init__(self, base_url: str, token: str):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create a configured requests session with authentication headers."""
        session = requests.Session()
        session.headers.update(
            {
                "Authorization": f"Token {self.token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )
        return session

    def _iter_paginated(self, url: str, params: dict[str, Any] | None, timeout: int = 60) -> Iterator[dict[str, Any]]:
        """Iterate over paginated API results."""
        while url:
            r = self.session.get(url, params=params, timeout=timeout)
            r.raise_for_status()
            data = r.json()
            yield from data.get("results", [])
            url = data.get("next")
            params = None

    def iter_documents(self, page_size: int = 100) -> Iterator[dict[str, Any]]:
        """Iterate over all documents in Paperless."""
        url = f"{self.base_url}/api/documents/"
        params = {"page_size": page_size, "ordering": "id"}
        yield from self._iter_paginated(url, params)

    def get_document(self, doc_id: int) -> dict[str, Any]:
        """Fetch a single document by ID."""
        r = self.session.get(f"{self.base_url}/api/documents/{doc_id}/", timeout=60)
        r.raise_for_status()
        return r.json()

    def find_document_by_title(self, title: str) -> dict[str, Any] | None:
        """
        Search for a document by title using the title__icontains filter.

        Returns the first matching document or None if not found.
        """
        # Use title__icontains filter to find documents with matching title
        url = f"{self.base_url}/api/documents/"
        params = {"title__icontains": title, "page_size": 50}

        r = self.session.get(url, params=params, timeout=60)
        r.raise_for_status()
        data = r.json()

        # Filter results for exact title match (case-insensitive)
        title_lower = title.lower()
        for doc in data.get("results", []):
            doc_title = (doc.get("title") or "").lower()
            if doc_title == title_lower:
                return doc

        return None

    def list_all(self, endpoint: str, page_size: int = 200) -> list[dict[str, Any]]:
        """List all items from an API endpoint."""
        url = f"{self.base_url}/api/{endpoint}/"
        params = {"page_size": page_size, "ordering": "name"}
        return list(self._iter_paginated(url, params))

    def ensure_named_object_id(self, endpoint: str, name: str, create: bool) -> int | None:
        """
        Find or create a named object (tag, correspondent, document_type).

        Args:
            endpoint: API endpoint (tags, correspondents, document_types)
            name: Name of the object to find or create
            create: Whether to create the object if it doesn't exist

        Returns:
            Object ID if found or created, None if not found and create=False
        """
        name_l = name.strip().lower()
        for obj in self.list_all(endpoint):
            if (obj.get("name") or "").strip().lower() == name_l:
                return int(obj["id"])
        if not create:
            return None
        r = self.session.post(f"{self.base_url}/api/{endpoint}/", json={"name": name}, timeout=60)
        r.raise_for_status()
        return int(r.json()["id"])

    def patch_document(self, doc_id: int, payload: dict[str, Any]) -> None:
        """Update a document with the given payload."""
        r = self.session.patch(f"{self.base_url}/api/documents/{doc_id}/", json=payload, timeout=60)
        r.raise_for_status()

    def post_document(self, file_path, title: str, created: str):
        """Upload a document to Paperless."""
        url = f"{self.base_url}/api/documents/post_document/"
        headers = {"Authorization": f"Token {self.token}", "Accept": "application/json"}

        data = {"title": title, "created": created}

        with open(file_path, "rb") as f:
            files = {"document": (file_path.name, f, "application/octet-stream")}
            # Don't use session here to avoid Content-Type header conflict
            r = requests.post(url, headers=headers, data=data, files=files, timeout=180)
            r.raise_for_status()
            return r.json()

    @classmethod
    def from_env(cls) -> "PaperlessClient":
        """Create a client from environment variables."""
        base_url = os.environ.get("PAPERLESS_URL", "").rstrip("/")
        token = os.environ.get("PAPERLESS_API_TOKEN", "")
        if not base_url or not token:
            print("ERROR: Set PAPERLESS_URL and PAPERLESS_API_TOKEN.", file=sys.stderr)
            sys.exit(2)
        return cls(base_url, token)
