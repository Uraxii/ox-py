"""CI/CD Issues module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class CicdIssuesModule(_BaseModule):
    """Query CI/CD pipeline issues.

    Attach to a client as ``client.cicd_issues``.
    """

    def get_cicd_issues(
        self,
        *,
        limit: int,
        offset: int = 0,
        search: list[dict] | None = None,
        scan_id: str | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
        sort: dict | None = None,
        inventory_filters: list[str] | None = None,
        conditional_filters: list[dict] | None = None,
        open_items: list[str] | None = None,
        date_range: dict | None = None,
        issue_id: str | None = None,
        top_offset: int | None = None,
        scroll_direction: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of CI/CD pipeline issues.

        Args:
            limit: Number of results to return.
            offset: Pagination offset.
            search: List of ``{"fieldName": "...", "value": "..."}`` autocomplete filters.
            scan_id: Optional scan identifier.
            owners: Filter by owner emails.
            tag_ids: Filter by tag IDs.
            sort: ``{"field": "...", "order": "ASC"|"DESC"}`` sort spec.
            inventory_filters: ``InventoryTypes`` enum values (e.g. ``["New"]``).
            conditional_filters: Advanced AND/OR filter list.
            open_items: ``FilterTypes`` enum values.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            issue_id: Pin results to a specific issue.
            top_offset: Top-offset for scroll pagination.
            scroll_direction: ``"up"`` or ``"down"``.

        Returns:
            ``getCicdIssues`` response (``IssuesResponse`` type).
        """
        query = """
        query GetCicdIssues($input: CICDIssuesInput!) {
          getCicdIssues(input: $input) {
            totalIssues
            totalFilteredIssues
            totalActiveIssues
            offset
            topOffset
            cursorValue
            issues {
              issueId
              severity
              description
              issueStatus
              scanDate
              fixAvailable
              category {
                name
                subCategory
              }
              owners {
                name
                email
              }
              cicdFields {
                jobId
                branches
                workflows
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
                    "sort": sort,
                    "inventoryFilters": inventory_filters,
                    "conditionalFilters": conditional_filters,
                    "openItems": open_items,
                    "dateRange": date_range,
                    "issueId": issue_id,
                    "topOffset": top_offset,
                    "scrollDirection": scroll_direction,
                }
            )
        }
        return self._execute(query, variables)

    def get_cicd_issue(
        self,
        issue_id: str,
        *,
        scan_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve full details for a single CI/CD issue.

        Args:
            issue_id: Unique issue identifier.
            scan_id: Optional scan context.

        Returns:
            ``getCicdIssue`` response with complete issue details.
        """
        query = """
        query GetCicdIssue($input: singleIssueInput!) {
          getCicdIssue(input: $input) {
            issueId
            severity
            originalSeverity
            overrideSeverity
            description
            issueStatus
            scanDate
            fixAvailable
            isFixApplied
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
            cicdFields {
              jobId
              branches
              triggers
              workflows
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
