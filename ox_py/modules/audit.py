"""Audit Logs module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class AuditModule(_BaseModule):
    """Query audit log entries.

    Attach to a client as ``client.audit``.

    Audit log entries expire after 365 days.
    """

    def get_logs(
        self,
        *,
        limit: int = 50,
        skip: int = 0,
        log_types: list[str] | None = None,
        log_names: list[str] | None = None,
        user_emails: list[str] | None = None,
        date_range: dict | None = None,
        order_by: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve audit log entries.

        Args:
            limit: Number of results (pagination limit).
            skip: Number of entries to skip (pagination offset).
            log_types: Filter by ``LogType`` enum values.
            log_names: Filter by ``LogName`` enum values.
            user_emails: Filter by user email addresses.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
                Entries expire after 365 days.
            order_by: ``{"field": "...", "direction": "ASC"|"DESC"}``

        Returns:
            List of ``AuditLog`` objects.
        """
        query = """
        query GetLogs($input: getLogsInput!) {
          getLogs(input: $input) {
            id
            userId
            userEmail
            appId
            appName
            repoName
            logType
            logName
            date
            scanId
            ticketId
            ticketingVendor
            messagingVendor
            slackUser
            channel
            link
            registry
            dockerfile
            connector
            resources
            ownersWithRoles {
              owner
              email
              roles
            }
            tags {
              id
              name
            }
            policies {
              policyId
              policyName
              severity
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "limit": limit,
                    "skip": skip,
                    "logTypes": log_types,
                    "logNames": log_names,
                    "userEmails": user_emails,
                    "dateRange": date_range,
                    "orderBy": order_by,
                }
            )
        }
        return self._execute(query, variables)

    def get_logs_count(
        self,
        *,
        log_types: list[str] | None = None,
        log_names: list[str] | None = None,
        user_emails: list[str] | None = None,
        date_range: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve the count of audit log entries matching the given criteria.

        Args:
            log_types: Filter by ``LogType`` enum values.
            log_names: Filter by ``LogName`` enum values.
            user_emails: Filter by user email addresses.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.

        Returns:
            Dict with ``count`` (Float) field.
        """
        query = """
        query GetLogsCount($input: getLogsInput!) {
          getLogsCount(input: $input) {
            count
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "logTypes": log_types,
                    "logNames": log_names,
                    "userEmails": user_emails,
                    "dateRange": date_range,
                }
            )
        }
        return self._execute(query, variables)
