"""Cloud Security module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class CloudSecurityModule(_BaseModule):
    """Query cloud security posture data.

    Attach to a client as ``client.cloud_security``.
    """

    def get_cloud_items(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        scan_id: str | None = None,
        cbom_id: str | None = None,
        date_range: dict | None = None,
        filters: dict | None = None,
        filter_search: list[dict] | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
        search: str | None = None,
        open_items: list[str] | None = None,
        order_by: dict | None = None,
        top_offset: int | None = None,
        scroll_direction: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve cloud BOM items.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            scan_id: Optional scan context.
            cbom_id: Filter by CBOM identifier.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            filters: ``CloudItemsFilters`` object (service, type, cloudProvider,
                accountId, region, severities, isExposed, etc.).
            filter_search: List of ``{"fieldName": "...", "value": "..."}`` autocomplete filters.
            owners: Owner email filter list.
            tag_ids: Tag ID filter list.
            search: Free-text search.
            open_items: ``FilterTypes`` enum values.
            order_by: ``{"field": "...", "direction": "ASC"|"DESC"}``
            top_offset: Top-offset for scroll pagination.
            scroll_direction: ``"up"`` or ``"down"``.

        Returns:
            ``getCloudItems`` response with ``cloudItems``, ``total``, ``totalFiltered``.
        """
        query = """
        query GetCloudItems($input: cloudItemsInput!) {
          getCloudItems(input: $input) {
            total
            totalFiltered
            offset
            topOffset
            cloudItems {
              id
              assetName
              resourceId
              cbomId
              cloudProvider
              accountId
              accountName
              region
              service
              subService
              serviceCategory
              resourceType
              resourceName
              resourceArn
              imageSource
              registryType
              registryName
              imageScanStatus
              isExposed
              cluster
              link
              artifactIds
              relatedIssues {
                info
                low
                medium
                high
                critical
              }
              issueSeverityBreakdown {
                name
                tab
                severities {
                  info
                  low
                  medium
                  high
                  critical
                }
              }
              applications {
                appId
                appName
              }
              workloads {
                name
                type
                namespace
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
                    "scanId": scan_id,
                    "cbomId": cbom_id,
                    "dateRange": date_range,
                    "filters": filters,
                    "filterSearch": filter_search,
                    "owners": owners,
                    "tagIds": tag_ids,
                    "search": search,
                    "openItems": open_items,
                    "orderBy": order_by,
                    "topOffset": top_offset,
                    "scrollDirection": scroll_direction,
                }
            )
        }
        return self._execute(query, variables)

    def get_single_cloud_bom_item(
        self,
        item_id: str,
        *,
        scan_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve full details for a single cloud BOM item.

        Args:
            item_id: Unique cloud BOM item identifier.
            scan_id: Optional scan context.

        Returns:
            ``getSingleCloudBomItem`` response (``CloudItem`` object).
        """
        query = """
        query GetSingleCloudBomItem($input: getSingleCloudBomItem!) {
          getSingleCloudBomItem(input: $input) {
            id
            assetName
            resourceId
            cbomId
            cloudProvider
            accountId
            accountName
            region
            service
            subService
            serviceCategory
            resourceType
            resourceName
            resourceArn
            firstSeen
            imageScanStatus
            isExposed
            imageSource
            registryType
            registryName
            artifactIds
            link
            cluster
            relatedIssues {
              info
              low
              medium
              high
              critical
            }
            issueSeverityBreakdown {
              name
              tab
              severities {
                info
                low
                medium
                high
                critical
              }
            }
            issuesStats {
              totalIssues
            }
            applications {
              appId
              appName
            }
            workloads {
              name
              type
              namespace
            }
            exposurePath {
              id
              type
              name
            }
          }
        }
        """
        variables = {
            "input": _strip_none({"id": item_id, "scanId": scan_id})
        }
        return self._execute(query, variables)
