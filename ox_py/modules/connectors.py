"""Connectors module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none

_CONNECTOR_FIELDS = """
  id
  name
  displayName
  description
  hostURL
  iconURL
  credentialsType
  isConfigured
  isResourceAvailable
  credentials {
    ... on TokenCredentials { token }
    ... on TokenOnlyCredentials { token }
    ... on UserPasswordCredentials { name password }
    ... on TokenAndUserCredentials { token name }
  }
"""


class ConnectorsModule(_BaseModule):
    """Manage external tool integrations.

    Attach to a client as ``client.connectors``.
    """

    def get_connectors_by_family(
        self,
        family: str,
    ) -> dict[str, Any]:
        """Retrieve all connectors belonging to a family.

        Args:
            family: Family identifier string (e.g. ``"Code Security"``,
                ``"Ticketing"``, ``"CI/CD"``).

        Returns:
            ``getConnectorsByFamily`` response with ``family``,
            ``familyDisplayName``, and ``connectors`` list.
        """
        query = """
        query GetConnectorsByFamily($family: String) {
          getConnectorsByFamily(family: $family) {
            family
            familyDisplayName
            connectors {
              id
              name
              displayName
              description
              hostURL
              iconURL
              credentialsType
              isConfigured
              isResourceAvailable
            }
          }
        }
        """
        return self._execute(query, {"family": family})

    def get_connector_resources(
        self,
        connector_id: str,
        *,
        resource_type: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve available resources for a connector.

        Args:
            connector_id: Connector identifier.
            resource_type: Optional ``ResourceType`` enum filter.

        Returns:
            ``getConnectorResources`` response.
        """
        query = """
        query GetConnectorResources($input: getConnectorResourcesInput!) {
          getConnectorResources(input: $input) {
            connectorId
            resources {
              id
              name
              type
              isMonitored
            }
          }
        }
        """
        return self._execute(
            query,
            {
                "input": _strip_none(
                    {"connectorId": connector_id, "resourceType": resource_type}
                )
            },
        )

    def add_credentials(
        self,
        connector_id: str,
        credentials_type: str,
        credentials_input: dict,
        *,
        host_url: str | None = None,
        credentials_name: str | None = None,
        is_cert_checks_disabled: bool | None = None,
    ) -> dict[str, Any]:
        """Add credentials to a connector.

        Args:
            connector_id: Target connector identifier.
            credentials_type: ``CredentialsType`` enum value.
            credentials_input: Authentication details dict. Fields vary by
                connector type — see docs for the full ``CredentialsInput``
                spec (token, name, password, clientId, secretKey, awsRoleArn,
                awsAccessKey, apiKey, etc.).
            host_url: Optional host URL override.
            credentials_name: Optional label for the credentials.
            is_cert_checks_disabled: Disable TLS certificate validation.

        Returns:
            ``addCredentials`` response (``ConnectorResponse``).
        """
        mutation = """
        mutation AddCredentials($input: addCredentialsInput!) {
          addCredentials(input: $input) {
            connector {
              id
              name
              displayName
              isConfigured
              isResourceAvailable
            }
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "connectorID": connector_id,
                        "credentialsType": credentials_type,
                        "credentialsInput": credentials_input,
                        "hostURL": host_url,
                        "credentialsName": credentials_name,
                        "isCertChecksDisabled": is_cert_checks_disabled,
                    }
                )
            },
        )

    def remove_credentials(
        self,
        connector_id: str,
        *,
        credentials_id: str | None = None,
        credentials_index: int | None = None,
    ) -> dict[str, Any]:
        """Remove credentials from a connector.

        Args:
            connector_id: Target connector identifier.
            credentials_id: Specific credentials ID to remove.
            credentials_index: Index of the credentials entry to remove.

        Returns:
            ``removeCredentials`` response (updated ``ConnectorResponse``).
        """
        mutation = """
        mutation RemoveCredentials($input: removeCredentialsInput!) {
          removeCredentials(input: $input) {
            connector {
              id
              name
              displayName
              isConfigured
            }
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "connectorID": connector_id,
                        "credentialsId": credentials_id,
                        "credentialsIndex": credentials_index,
                    }
                )
            },
        )

    def verify_single_connector_credentials(
        self,
        connector_id: str,
        credentials_index: int,
    ) -> dict[str, Any]:
        """Verify that a connector's credentials are valid.

        Args:
            connector_id: Connector identifier.
            credentials_index: Index of the credentials entry to verify.

        Returns:
            ``verifySingleConnectorCredentials`` response with a
            ``isValid`` boolean.
        """
        mutation = """
        mutation VerifySingleConnectorCredentials($input: verifyCredentialsInput!) {
          verifySingleConnectorCredentials(input: $input) {
            isValid
            error
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": {
                    "connectorID": connector_id,
                    "credentialsIndex": credentials_index,
                }
            },
        )

    def monitor_connector_resources(
        self,
        connector_id: str,
        resources: list[dict],
    ) -> dict[str, Any]:
        """Enable monitoring for specific connector resources.

        Args:
            connector_id: Connector identifier.
            resources: List of ``{"id": "...", "type": "..."}`` resource dicts.

        Returns:
            ``monitorConnectorResources`` response.
        """
        mutation = """
        mutation MonitorConnectorResources($input: monitorConnectorResourceInput!) {
          monitorConnectorResources(input: $input) {
            connectorId
            resources {
              id
              name
              type
              isMonitored
            }
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": {
                    "connectorID": connector_id,
                    "resources": resources,
                }
            },
        )
