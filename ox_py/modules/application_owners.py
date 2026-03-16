"""Application Owners module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class ApplicationOwnersModule(_BaseModule):
    """Query and manage application ownership.

    Attach to a client as ``client.application_owners``.
    """

    def get_app_owners(
        self,
        *,
        app_ids: list[str] | None = None,
        role: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve owners for applications.

        Args:
            app_ids: Filter by specific application IDs.
            role: Filter by owner role (``AppOwnerRole`` enum value).

        Returns:
            ``getAppOwners`` response with list of ``AppOwner`` objects.
        """
        query = """
        query GetAppOwners($input: getAppOwnersInput!) {
          getAppOwners(input: $input) {
            appId
            owners {
              name
              email
              role
            }
          }
        }
        """
        return self._execute(
            query,
            {"input": _strip_none({"appIds": app_ids, "role": role})},
        )

    def get_app_owners_by_app_ids_and_role(
        self,
        app_ids: list[str],
        role: str,
    ) -> dict[str, Any]:
        """Retrieve owners for specific applications filtered by role.

        Args:
            app_ids: List of application IDs.
            role: ``AppOwnerRole`` enum value.

        Returns:
            ``getAppOwnersByAppIdsAndRole`` response.
        """
        query = """
        query GetAppOwnersByAppIdsAndRole($input: getAppOwnersByAppIdsAndRoleInput!) {
          getAppOwnersByAppIdsAndRole(input: $input) {
            appId
            owners {
              name
              email
              role
            }
          }
        }
        """
        return self._execute(
            query, {"input": {"appIds": app_ids, "role": role}}
        )

    def set_app_owners(
        self,
        app_ids: list[str],
        owners: list[dict],
        role: str,
    ) -> dict[str, Any]:
        """Set owners for applications by role.

        Args:
            app_ids: Application IDs to update.
            owners: List of owner dicts with ``email`` and optionally ``name``.
            role: ``AppOwnerRole`` enum value (e.g. ``"OWNER"``, ``"CONTRIBUTOR"``).

        Returns:
            Mutation response.
        """
        mutation = """
        mutation SetAppOwners($input: setApplicationsOwnersByRoleInput!) {
          setAppOwners(input: $input) {
            appId
            owners {
              name
              email
              role
            }
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": {
                    "appIds": app_ids,
                    "owners": owners,
                    "role": role,
                }
            },
        )
