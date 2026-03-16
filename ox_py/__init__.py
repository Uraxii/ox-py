"""ox-py — Python client for the Ox Security API.

Quickstart::

    from ox_py import OxClient

    client = OxClient(api_key="your-api-key-secret")

    # List applications
    result = client.applications.get_applications(limit=10)
    for app in result["getApplications"]["applications"]:
        print(app["appName"], app["risk"])

    # Get a specific issue with full severity factors
    issue = client.issues.get_single_issue_info("issue-id-here")
"""

from .client import OxClient
from .exceptions import (
    OxAPIError,
    OxAuthError,
    OxDryRunResult,
    OxError,
    OxHTTPError,
    OxRateLimitError,
)

__all__ = [
    "OxClient",
    "OxDryRunResult",
    "OxError",
    "OxAuthError",
    "OxRateLimitError",
    "OxAPIError",
    "OxHTTPError",
]

__version__ = "0.1.0"
