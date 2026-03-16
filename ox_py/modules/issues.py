"""Issues module — the largest and most-used Ox Security API surface."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class IssuesModule(_BaseModule):
    """Query and manage security issues.

    Attach to a client as ``client.issues``.
    """

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def get_issues(
        self,
        *,
        limit: int,
        offset: int = 0,
        search: str | None = None,
        scan_id: str | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
        date_range: dict | None = None,
        conditional_filters: list[dict] | None = None,
        filters: dict | None = None,
        sort: dict | None = None,
        open_items: list[str] | None = None,
        top_offset: int | None = None,
        issue_id: str | None = None,
        scroll_direction: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of active issues.

        Args:
            limit: Number of results to return.
            offset: Pagination offset.
            search: Free-text search string.
            scan_id: Filter by a specific scan identifier.
            owners: Filter by issue owner email addresses.
            tag_ids: Filter by tag IDs.
            date_range: ``{"from": <ms>, "to": <ms>}`` timestamp range.
            conditional_filters: Advanced AND/OR filter list.
            filters: ``issueFilters`` object (severity, status, category, etc.).
            sort: ``{"field": "...", "order": "ASC"|"DESC"}`` sort spec.
            open_items: List of ``FilterTypes`` enum values.
            top_offset: Top-offset for scroll-based pagination.
            issue_id: Pin results to a specific issue.
            scroll_direction: ``"up"`` or ``"down"`` for cursor pagination.

        Returns:
            ``getIssues`` response dict with ``issues``, ``totalIssues``, ``offset``, etc.
        """
        query = """
        query GetIssues($input: issuesInput!) {
          getIssues(input: $input) {
            totalIssues
            totalFilteredIssues
            totalResolvedIssues
            totalActiveIssues
            offset
            topOffset
            selectedPosition
            cursorValue
            issues {
              issueId
              severity
              description
              issueStatus
              scanDate
              fixAvailable
              isFixApplied
              category {
                name
                subCategory
              }
              owners {
                name
                email
              }
              compliance {
                name
                link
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
                    "scanID": scan_id,
                    "owners": owners,
                    "tagIds": tag_ids,
                    "dateRange": date_range,
                    "conditionalFilters": conditional_filters,
                    "issueFilters": filters,
                    "sort": sort,
                    "openItems": open_items,
                    "topOffset": top_offset,
                    "issueId": issue_id,
                    "scrollDirection": scroll_direction,
                }
            )
        }
        return self._execute(query, variables)

    def get_single_issue_info(
        self,
        issue_id: str,
        *,
        scan_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve comprehensive details for a single issue.

        Severity factors are only available through this endpoint, not
        ``get_issues``.

        Args:
            issue_id: The unique issue identifier.
            scan_id: Optional scan context.

        Returns:
            ``getSingleIssueInfo`` response dict.
        """
        query = """
        query GetSingleIssueInfo($input: singleIssueInput!) {
          getSingleIssueInfo(input: $input) {
            issueId
            severity
            originalSeverity
            overrideSeverity
            overrideSeverityReason
            highestOXCVESeverity
            description
            issueStatus
            scanDate
            fixAvailable
            isFixApplied
            scaFixType
            impact
            exposure
            category {
              name
              subCategory
            }
            owners {
              name
              email
            }
            compliance {
              name
              link
            }
            importantSeverityBreakdown {
              name
              value
              status
            }
            fixes {
              description
              type
            }
            sbom {
              libName
              libVersion
              totalVulnerabilities
            }
            aggregations {
              total
              items {
                id
                values
              }
            }
            latestCommit {
              id
              message
              author
              date
            }
          }
        }
        """
        variables = {
            "input": _strip_none({"issueId": issue_id, "scanId": scan_id})
        }
        return self._execute(query, variables)

    def get_resolved_issues(
        self,
        *,
        limit: int,
        offset: int = 0,
        date_range: dict | None = None,
        filters: dict | None = None,
        sort: dict | None = None,
        search: str | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve resolved issues.

        Args:
            limit: Number of results.
            offset: Pagination offset.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            filters: ``issueFilters`` object.
            sort: Sort specification.
            search: Free-text search.
            owners: Owner email filter list.
            tag_ids: Tag ID filter list.

        Returns:
            ``getResolvedIssues`` response dict.
        """
        query = """
        query GetResolvedIssues($input: resolvedIssuesInput!) {
          getResolvedIssues(input: $input) {
            totalIssues
            totalFilteredIssues
            offset
            issues {
              issueId
              severity
              description
              issueStatus
              scanDate
              category {
                name
                subCategory
              }
              owners {
                name
                email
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
                    "dateRange": date_range,
                    "issueFilters": filters,
                    "sort": sort,
                    "search": search,
                    "owners": owners,
                    "tagIds": tag_ids,
                }
            )
        }
        return self._execute(query, variables)

    def get_removed_issues(
        self,
        *,
        limit: int,
        offset: int = 0,
        date_range: dict | None = None,
        filters: dict | None = None,
        sort: dict | None = None,
        search: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve removed/disappeared issues."""
        query = """
        query GetRemovedIssues($input: disappearedIssuesInput!) {
          getRemovedIssues(input: $input) {
            totalIssues
            totalFilteredIssues
            offset
            issues {
              issueId
              severity
              description
              issueStatus
              scanDate
              category {
                name
                subCategory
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
                    "dateRange": date_range,
                    "issueFilters": filters,
                    "sort": sort,
                    "search": search,
                }
            )
        }
        return self._execute(query, variables)

    def get_issues_statuses(
        self,
        issue_ids: list[str],
    ) -> dict[str, Any]:
        """Retrieve current status for a list of issue IDs."""
        query = """
        query GetIssuesStatuses($input: getIssueStatusInput!) {
          getIssuesStatuses(input: $input) {
            issueId
            issueStatus
          }
        }
        """
        return self._execute(query, {"input": {"issueIds": issue_ids}})

    def get_issues_trend_data(
        self,
        *,
        date_range: dict,
        conditional_filters: list[dict] | None = None,
    ) -> dict[str, Any]:
        """Retrieve historical issue trend data.

        Args:
            date_range: ``{"from": <ms>, "to": <ms>}`` required range.
            conditional_filters: Optional AND/OR filter list.

        Returns:
            ``getIssuesTrendData`` response.
        """
        query = """
        query GetIssuesTrendData($input: issuesTrendDataConditionalFilters!) {
          getIssuesTrendData(input: $input) {
            date
            total
            critical
            high
            medium
            low
            info
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "dateRange": date_range,
                    "conditionalFilters": conditional_filters,
                }
            )
        }
        return self._execute(query, variables)

    def get_issue_prioritization(
        self,
        *,
        limit: int = 10,
        offset: int = 0,
    ) -> dict[str, Any]:
        """Retrieve issue prioritization analysis."""
        query = """
        query GetIssuePrioritization($input: fetchDashboardInput!) {
          getIssuePrioritization(input: $input) {
            totalIssues
            issues {
              issueId
              severity
              description
              riskScore
            }
          }
        }
        """
        return self._execute(query, {"input": {"limit": limit, "offset": offset}})

    def get_sbom_issues_breakdown(
        self,
        *,
        app_id: str | None = None,
        artifact_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve SBOM-related issue breakdown."""
        query = """
        query GetSbomIssuesBreakdown($appId: String, $artifactId: String) {
          getSbomIssuesBreakdown(appId: $appId, artifactId: $artifactId) {
            totalLibraries
            vulnerableLibraries
            severityBreakdown {
              critical
              high
              medium
              low
              info
            }
          }
        }
        """
        return self._execute(
            query,
            _strip_none({"appId": app_id, "artifactId": artifact_id}),
        )

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def add_comment_to_issue(
        self,
        issue_id: str,
        comment: str,
    ) -> dict[str, Any]:
        """Add a comment to an issue.

        Args:
            issue_id: Target issue ID.
            comment: Comment text to add.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation AddCommentToIssue($input: addCommentToIssueInput!) {
          addCommentToIssue(input: $input) {
            issueId
            comment
          }
        }
        """
        return self._execute(
            mutation, {"input": {"issueId": issue_id, "comment": comment}}
        )

    def set_issue_owner(
        self,
        issue_id: str,
        owner_email: str,
    ) -> dict[str, Any]:
        """Assign an owner to an issue.

        Args:
            issue_id: Target issue ID.
            owner_email: Email address of the new owner.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation SetIssueOwner($input: setIssueOwnerInput!) {
          setIssueOwner(input: $input) {
            issueId
            owner {
              name
              email
            }
          }
        }
        """
        return self._execute(
            mutation,
            {"input": {"issueId": issue_id, "ownerEmail": owner_email}},
        )

    def reset_issue_owner(self, issue_id: str) -> dict[str, Any]:
        """Clear the owner assignment from an issue."""
        mutation = """
        mutation ResetIssueOwner($input: resetIssueOwnerInput!) {
          resetIssueOwner(input: $input) {
            issueId
          }
        }
        """
        return self._execute(mutation, {"input": {"issueId": issue_id}})

    def update_issue_severity(
        self,
        issue_id: str,
        severity: str,
        reason: str | None = None,
    ) -> dict[str, Any]:
        """Override the severity of an issue.

        Args:
            issue_id: Target issue ID.
            severity: New severity value (e.g. ``"critical"``, ``"high"``,
                ``"medium"``, ``"low"``, ``"info"``).
            reason: Optional justification for the override.

        Returns:
            Mutation response.
        """
        mutation = """
        mutation UpdateIssueSeverity($input: updateIssueSeverityInput!) {
          updateIssueSeverity(input: $input) {
            issueId
            severity
            overrideSeverity
            overrideSeverityReason
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "issueId": issue_id,
                        "severity": severity,
                        "reason": reason,
                    }
                )
            },
        )
