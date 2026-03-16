"""Shared base for all API modules."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..client import OxClient


def _strip_none(d: dict) -> dict:
    """Return a copy of *d* with all ``None`` values removed (non-recursive)."""
    return {k: v for k, v in d.items() if v is not None}


class _BaseModule:
    """Holds a reference to the parent client."""

    def __init__(self, client: OxClient) -> None:
        self._client = client

    def _execute(self, query: str, variables: dict[str, Any] | None = None) -> Any:
        return self._client.execute(query, variables)


