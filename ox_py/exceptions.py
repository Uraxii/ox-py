"""Exceptions and structured result types for the Ox Security API client."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class OxDryRunResult:
    """Returned by ``OxClient.execute()`` for mutations when ``dry_run=True``.

    No HTTP request is made. This object describes what *would* have been sent.

    Attributes:
        mutation_name: The GraphQL operation name extracted from the mutation
            string, or ``"UnknownMutation"`` for anonymous mutations.
        variables: A shallow copy of the variables dict that would have been
            sent, or ``None`` if no variables were provided.
    """

    mutation_name: str
    variables: dict[str, Any] | None


class OxError(Exception):
    """Base exception for all Ox Security API errors."""


class OxAuthError(OxError):
    """Raised when authentication fails (401/403)."""


class OxRateLimitError(OxError):
    """Raised when the API rate limit is exceeded (429).

    Limits: 1,000 requests/hour, 15,000 requests/day.
    """


class OxAPIError(OxError):
    """Raised when the API returns GraphQL errors in the response body."""

    def __init__(self, errors: list[dict]) -> None:
        self.errors = errors
        messages = "; ".join(e.get("message", str(e)) for e in errors)
        super().__init__(f"GraphQL errors: {messages}")


class OxHTTPError(OxError):
    """Raised for unexpected HTTP-level errors."""

    def __init__(self, status_code: int, body: str) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(f"HTTP {status_code}: {body}")
