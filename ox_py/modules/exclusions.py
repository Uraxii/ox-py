"""Exclusions module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class ExclusionsModule(_BaseModule):
    """Manage issue and application exclusions (false-positive reporting).

    Attach to a client as ``client.exclusions``.
    """

    def get_exclusions(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        filters: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve existing exclusion rules.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            filters: ``exclusionsFilters`` object (type, scope, relevance,
                status, expiredAt, etc.).

        Returns:
            ``getExclusions`` response (``getExclusionsRes``).
        """
        query = """
        query GetExclusions($input: getExclusionsInput!) {
          getExclusions(input: $input) {
            total
            offset
            exclusions {
              id
              type
              scope
              relevance
              reason
              status
              createdAt
              expiredAt
              createdBy
              appIds
              issueIds
              rule {
                field
                value
              }
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {"limit": limit, "offset": offset, "filters": filters}
            )
        }
        return self._execute(query, variables)

    def exclude_issues(
        self,
        issue_ids: list[str],
        reason: str,
        *,
        rule: dict | None = None,
        scope: str | None = None,
        expired_at: int | None = None,
    ) -> dict[str, Any]:
        """Exclude one or more issues.

        Args:
            issue_ids: List of issue IDs to exclude.
            reason: Justification for the exclusion.
            rule: Optional ``exclusionRuleInput`` to extend the exclusion to
                similar issues (field + value matcher).
            scope: ``ExclusionScope`` enum value (e.g. ``"GLOBAL"``).
            expired_at: Optional expiry timestamp in milliseconds.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation ExcludeIssues($input: excludeIssuesInput!) {
          excludeIssues(input: $input) {
            id
            type
            reason
            status
            createdAt
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "issueIds": issue_ids,
                        "reason": reason,
                        "rule": rule,
                        "scope": scope,
                        "expiredAt": expired_at,
                    }
                )
            },
        )

    def exclude_applications(
        self,
        app_ids: list[str],
        reason: str,
        *,
        expired_at: int | None = None,
    ) -> dict[str, Any]:
        """Exclude one or more applications from scanning results.

        Args:
            app_ids: Application IDs to exclude.
            reason: Justification for the exclusion.
            expired_at: Optional expiry timestamp in milliseconds.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation ExcludeApplications($input: excludeApplicationInput!) {
          excludeApplications(input: $input) {
            id
            type
            reason
            status
            createdAt
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "appIds": app_ids,
                        "reason": reason,
                        "expiredAt": expired_at,
                    }
                )
            },
        )

    def exclude_alert(
        self,
        alert_id: str,
        reason: str,
        *,
        rule: dict | None = None,
        scope: str | None = None,
        expired_at: int | None = None,
    ) -> dict[str, Any]:
        """Exclude an alert.

        Args:
            alert_id: Alert identifier.
            reason: Justification for the exclusion.
            rule: Optional ``exclusionRuleInput``.
            scope: ``ExclusionScope`` enum value.
            expired_at: Optional expiry timestamp in milliseconds.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation ExcludeAlert($input: excludeAlertInput!) {
          excludeAlert(input: $input) {
            id
            type
            reason
            status
            createdAt
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "alertId": alert_id,
                        "reason": reason,
                        "rule": rule,
                        "scope": scope,
                        "expiredAt": expired_at,
                    }
                )
            },
        )

    def remove_apps_exclusion(
        self,
        exclusion_ids: list[str],
        app_ids: list[str],
    ) -> dict[str, Any]:
        """Remove application-level exclusions.

        Args:
            exclusion_ids: IDs of the exclusion rules to remove.
            app_ids: Application IDs to un-exclude.

        Returns:
            ``removeAppsExclusion`` response.
        """
        mutation = """
        mutation RemoveAppsExclusion($input: removeAppsExclusionInput!) {
          removeAppsExclusion(input: $input) {
            success
            removedIds
          }
        }
        """
        return self._execute(
            mutation,
            {"input": {"exclusionIds": exclusion_ids, "appIds": app_ids}},
        )

    def report_alert_as_false_positive_for_aggregations(
        self,
        alert_id: str,
        cve_and_libs: list[dict] | None = None,
    ) -> dict[str, Any]:
        """Report an aggregation alert as a false positive.

        Args:
            alert_id: Alert identifier.
            cve_and_libs: List of ``{"cve": "...", "lib": "..."}`` entries.

        Returns:
            ``reportAlertAsFalsePositiveForAggregations`` response.
        """
        mutation = """
        mutation ReportAlertAsFalsePositiveForAggregations($input: reportFalsePositiveInput!) {
          reportAlertAsFalsePositiveForAggregations(input: $input) {
            success
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {"alertId": alert_id, "cveAndLibs": cve_and_libs}
                )
            },
        )

    def report_alert_as_false_positive_for_pipeline_issues(
        self,
        alert_id: str,
    ) -> dict[str, Any]:
        """Report a pipeline issue alert as a false positive.

        Args:
            alert_id: Alert identifier.

        Returns:
            ``reportAlertAsFalsePositiveForPipelineIssues`` response.
        """
        mutation = """
        mutation ReportAlertAsFalsePositiveForPipelineIssues($input: reportFalsePositiveInput!) {
          reportAlertAsFalsePositiveForPipelineIssues(input: $input) {
            success
          }
        }
        """
        return self._execute(mutation, {"input": {"alertId": alert_id}})
