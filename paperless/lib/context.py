from .client import PaperlessClient


class AppContext:
    """Application context for shared state across commands."""

    def __init__(self):
        self._client: PaperlessClient | None = None

    def get_client(self) -> PaperlessClient:
        """Get or create the Paperless client from environment variables."""
        if self._client is None:
            self._client = PaperlessClient.from_env()
        return self._client


ctx = AppContext()
