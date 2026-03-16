"""Ox Security API client."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

import httpx

from .exceptions import OxAPIError, OxAuthError, OxDryRunResult, OxError, OxHTTPError, OxRateLimitError
from .modules.api_security import ApiSecurityModule
from .modules.application_owners import ApplicationOwnersModule
from .modules.applications import ApplicationsModule
from .modules.artifacts import ArtifactsModule
from .modules.audit import AuditModule
from .modules.cicd_issues import CicdIssuesModule
from .modules.cloud_security import CloudSecurityModule
from .modules.connectors import ConnectorsModule
from .modules.exclusions import ExclusionsModule
from .modules.issues import IssuesModule
from .modules.organization import OrganizationModule
from .modules.pipeline import PipelineModule
from .modules.sbom import SbomModule
from .modules.tags import TagsModule
from .modules.workflows import WorkflowsModule

_BASE_URL = "https://api.cloud.ox.security/api/apollo-gateway"

_HTTP_ERRORS: dict[int, Callable[[], OxError]] = {
    401: lambda: OxAuthError("Authentication failed (HTTP 401). Check your API key."),
    403: lambda: OxAuthError("Authentication failed (HTTP 403). Check your API key."),
    429: lambda: OxRateLimitError(
        "Rate limit exceeded. Ox Security allows 1,000 requests/hour "
        "and 15,000 requests/day."
    ),
}


class OxClient:
    """Client for the Ox Security GraphQL API.

    Args:
        api_key: API Key Secret obtained from OX Dashboard → Settings → API Key Settings.
        base_url: Override the default API endpoint (useful for on-prem deployments).
        timeout: HTTP request timeout in seconds (default 30).
        httpx_client: Provide a pre-configured ``httpx.Client`` to reuse sessions,
            set custom SSL options, proxies, etc.
        dry_run: When ``True``, GraphQL mutations are intercepted and returned as
            :class:`~ox_py.OxDryRunResult` objects without making any HTTP requests.
            GraphQL queries (reads) are unaffected and execute normally.

    Usage::

        client = OxClient(api_key="your-secret")
        apps = client.applications.get_applications(limit=25)
        issue = client.issues.get_single_issue_info(issue_id="abc-123")

        # Context manager closes the HTTP session automatically
        with OxClient(api_key="your-secret") as client:
            apps = client.applications.get_applications(limit=25)

        # Dry-run mode: mutations are intercepted, queries still execute
        with OxClient(api_key="your-secret", dry_run=True) as client:
            result = client.issues.set_issue_owner("issue-123", "user@example.com")
            assert isinstance(result, OxDryRunResult)
            print(result.mutation_name, result.variables)
    """

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = _BASE_URL,
        timeout: float = 30.0,
        httpx_client: httpx.Client | None = None,
        dry_run: bool = False,
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url
        self._owns_client = httpx_client is None
        self._http = httpx_client or httpx.Client(timeout=timeout)
        self._dry_run = dry_run

        self.api_security = ApiSecurityModule(self)
        self.application_owners = ApplicationOwnersModule(self)
        self.applications = ApplicationsModule(self)
        self.artifacts = ArtifactsModule(self)
        self.audit = AuditModule(self)
        self.cicd_issues = CicdIssuesModule(self)
        self.cloud_security = CloudSecurityModule(self)
        self.connectors = ConnectorsModule(self)
        self.exclusions = ExclusionsModule(self)
        self.issues = IssuesModule(self)
        self.organization = OrganizationModule(self)
        self.pipeline = PipelineModule(self)
        self.sbom = SbomModule(self)
        self.tags = TagsModule(self)
        self.workflows = WorkflowsModule(self)

    def __repr__(self) -> str:
        return f"OxClient(base_url={self._base_url!r})"

    def __enter__(self) -> OxClient:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying HTTP client if it was created internally."""
        if self._owns_client:
            self._http.close()

    def execute(
        self,
        query: str,
        variables: dict[str, Any] | None = None,
    ) -> dict[str, Any] | OxDryRunResult:
        """Execute a raw GraphQL query or mutation.

        Args:
            query: GraphQL query or mutation string.
            variables: GraphQL variables dict.

        Returns:
            The ``data`` field of the GraphQL response, or an
            :class:`~ox_py.OxDryRunResult` if ``dry_run=True`` and the
            operation is a mutation. Queries always execute and return a dict.
            Anonymous mutations (no operation name) return
            ``OxDryRunResult(mutation_name="UnknownMutation", ...)``.

        Raises:
            OxAuthError: On 401 / 403 responses.
            OxRateLimitError: On 429 responses.
            OxAPIError: When the response contains GraphQL ``errors``.
            OxHTTPError: For any other non-200 HTTP response.
        """
        if self._dry_run and query.lstrip().startswith("mutation"):
            # Regex is intentionally simple — keep it that way to avoid ReDoS.
            match = re.search(r"mutation\s+(\w+)", query)
            name = match.group(1) if match else "UnknownMutation"
            return OxDryRunResult(
                mutation_name=name,
                variables=dict(variables) if variables else None,
            )

        payload: dict[str, Any] = {"query": query}
        if variables:
            payload["variables"] = variables

        response = self._http.post(
            self._base_url,
            json=payload,
            headers={"Authorization": self._api_key, "Content-Type": "application/json"},
        )

        if response.status_code != 200:
            if factory := _HTTP_ERRORS.get(response.status_code):
                raise factory()
            raise OxHTTPError(response.status_code, response.text)

        body = response.json()
        if errors := body.get("errors"):
            raise OxAPIError(errors)

        return body.get("data", {})
