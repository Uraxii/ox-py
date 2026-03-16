"""Applications module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class ApplicationsModule(_BaseModule):
    """Query and manage applications.

    Attach to a client as ``client.applications``.
    """

    def get_applications(
        self,
        *,
        limit: int = 25,
        page: int = 0,
        scan_id: str | None = None,
        date_range: dict | None = None,
        search: str | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
        application_filters: list[str] | None = None,
        irrelevancy_filters: list[str] | None = None,
        conditional_filters: list[dict] | None = None,
        order_by: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of applications.

        Args:
            limit: Results per page (max 100).
            page: Page number.
            scan_id: Filter by scan.
            date_range: ``{"from": <ms>, "to": <ms>}`` range.
            search: Free-text search.
            owners: Filter by owner emails.
            tag_ids: Filter by tag IDs.
            application_filters: Values from ``ApplicationsFilter`` enum (e.g. ``["New"]``).
            irrelevancy_filters: Values from ``IrrelevancyFilter`` enum (e.g. ``["Archived"]``).
            conditional_filters: Advanced AND/OR filter list.
            order_by: ``{"field": "...", "direction": "ASC"|"DESC", "category": "..."}``

        Returns:
            ``getApplications`` response with ``applications``, ``total``, ``offset``, etc.
        """
        query = """
        query GetApplications($input: getApplicationsInput!) {
          getApplications(input: $input) {
            total
            offset
            totalFilteredApps
            totalIrrelevantApps
            applications {
              appId
              appName
              repoName
              branch
              risk
              securityPosture
              violationCount
              commitCount
              committersCount
              fileCount
              new
              relevant
              deployedProd
              publicVisibility
              created
              updated
              appOwners {
                name
                email
                roles
              }
              issuesBySeverity {
                info
                low
                medium
                high
                critical
              }
              tags {
                id
                name
              }
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "limit": limit,
                    "page": page,
                    "scanId": scan_id,
                    "dateRange": date_range,
                    "search": search,
                    "owners": owners,
                    "tagIds": tag_ids,
                    "applicationFilters": application_filters,
                    "irrelevancyFilters": irrelevancy_filters,
                    "conditionalFilters": conditional_filters,
                    "orderBy": order_by,
                }
            )
        }
        return self._execute(query, variables)

    def get_single_application_info(
        self,
        application_id: str,
        *,
        limit: int | None = None,
        offset: int | None = None,
        date_range: dict | None = None,
        scan_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve comprehensive details for a single application.

        Args:
            application_id: Unique application identifier.
            limit: Optional result limit for nested collections.
            offset: Optional offset for nested collections.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            scan_id: Optional scan context.

        Returns:
            ``getSingleApplicationInfo`` response (``Application`` object).
        """
        query = """
        query GetSingleApplicationInfo($input: singleApplicationInput!) {
          getSingleApplicationInfo(input: $input) {
            appId
            appName
            repoName
            branch
            branchesCount
            type
            size
            filesCount
            commitCount
            committersCount
            creator
            createdAt
            lastCodeChange
            daysSinceLastCodeChange
            risk
            securityPosture
            violationCount
            relevant
            scanId
            scannedAt
            deployedProd
            publicVisibility
            new
            appType
            appSubtype
            businessPriority
            oxInPipeline
            issuesBySeverity {
              info
              low
              medium
              high
              critical
            }
            appOwners {
              name
              email
              roles
            }
            languages {
              name
              percentage
            }
            tags {
              id
              name
            }
            scoreHistory {
              date
              score
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "applicationId": application_id,
                    "limit": limit,
                    "offset": offset,
                    "dateRange": date_range,
                    "scanId": scan_id,
                }
            )
        }
        return self._execute(query, variables)

    def get_applications_conditional_filters(
        self,
        field_name: str,
        value: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve lazy-loaded filter options for application list views.

        Args:
            field_name: The field to retrieve filter values for.
            value: Optional prefix to narrow autocomplete results.

        Returns:
            ``getApplicationsConditionalFilters`` response.
        """
        query = """
        query GetApplicationsConditionalFilters($input: autoCompleteSearch!) {
          getApplicationsConditionalFilters(input: $input) {
            fieldName
            values
          }
        }
        """
        return self._execute(
            query,
            {"input": _strip_none({"fieldName": field_name, "value": value})},
        )

    def set_priority(
        self,
        app_ids: list[str],
        priority: int,
    ) -> dict[str, Any]:
        """Set the priority for one or more applications.

        Args:
            app_ids: List of application IDs to update.
            priority: Priority value (e.g. ``100``).

        Returns:
            ``setPriority`` response with ``hasModifiedPriority`` boolean.
        """
        mutation = """
        mutation SetPriority($input: priorityInput!) {
          setPriority(input: $input) {
            hasModifiedPriority
          }
        }
        """
        return self._execute(
            mutation, {"input": {"appId": app_ids, "priority": priority}}
        )
