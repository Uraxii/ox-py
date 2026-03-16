"""API Security module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class ApiSecurityModule(_BaseModule):
    """Query API security inventory.

    Attach to a client as ``client.api_security``.
    """

    def get_api_security_items(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        search: str | None = None,
        filters: dict | None = None,
        order_by: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve API security inventory items.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text search.
            filters: ``ApiSecFilters`` object (method, path, status, severity, etc.).
            order_by: ``ApiSecurityOrderBy`` sort object.

        Returns:
            ``getApiSecurityItems`` response (``ApiSecurityItemsResponse``).
        """
        query = """
        query GetApiSecurityItems($input: getApiSecurityInput!) {
          getApiSecurityItems(input: $input) {
            total
            offset
            items {
              id
              path
              method
              service
              appId
              appName
              severity
              status
              isAuthenticated
              isExposed
              issueCount
              functions {
                name
                file
                line
              }
              parameters {
                name
                type
                required
              }
              responses {
                statusCode
                description
              }
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "limit": limit,
                    "offset": offset,
                    "search": search,
                    "filters": filters,
                    "orderBy": order_by,
                }
            )
        }
        return self._execute(query, variables)

    def get_api_security_filters_lazy(
        self,
        field_name: str,
        value: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve lazy-loaded filter options for API security views.

        Args:
            field_name: The field to retrieve filter values for.
            value: Optional prefix to narrow autocomplete results.

        Returns:
            ``getApiSecurityFiltersLazy`` response with filter values.
        """
        query = """
        query GetApiSecurityFiltersLazy($input: autoCompleteSearch!) {
          getApiSecurityFiltersLazy(input: $input) {
            fieldName
            values
          }
        }
        """
        return self._execute(
            query,
            {"input": _strip_none({"fieldName": field_name, "value": value})},
        )
