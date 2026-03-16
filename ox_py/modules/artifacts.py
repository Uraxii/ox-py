"""Artifacts module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class ArtifactsModule(_BaseModule):
    """Query artifact (container image / package) data.

    Attach to a client as ``client.artifacts``.
    """

    def get_artifacts_v2(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        scan_id: str | None = None,
        search: str | None = None,
        owners: list[str] | None = None,
        tag_ids: list[str] | None = None,
        conditional_filters: list[dict] | None = None,
        sort: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve a paginated list of artifacts (v2).

        Args:
            limit: Results per page.
            offset: Pagination offset.
            scan_id: Filter by scan.
            search: Free-text search.
            owners: Owner email filter list.
            tag_ids: Tag ID filter list.
            conditional_filters: Advanced AND/OR filter list.
            sort: ``{"field": "...", "order": "ASC"|"DESC"}`` sort spec.

        Returns:
            ``getArtifactsV2`` response with ``artifacts``, ``total``, ``offset``.
        """
        query = """
        query GetArtifactsV2($input: getArtifactsV2Input!) {
          getArtifactsV2(input: $input) {
            total
            offset
            totalFilteredArtifacts
            artifacts {
              id
              appDescription {
                appName
                appType
                appId
                businessPriority
              }
              artifactInfo {
                type
                name
                version
                hash
                registry
                visibility
                firstSeenDate
                runtime
                cloudDeployed
                osName
                osVersion
              }
              totalIssuesBySeverity {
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
              registryDescription {
                type
                name
                project
                link
                tags
                lastUpdate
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
                    "search": search,
                    "owners": owners,
                    "tagIds": tag_ids,
                    "conditionalFilters": conditional_filters,
                    "sort": sort,
                }
            )
        }
        return self._execute(query, variables)

    def get_artifact(self, artifact_id: str) -> dict[str, Any]:
        """Retrieve full details for a single artifact.

        Args:
            artifact_id: Unique artifact identifier (hash + name + registry).

        Returns:
            ``getArtifact`` response (``ArtifactInfo`` object).
        """
        query = """
        query GetArtifact($input: getArtifactInput!) {
          getArtifact(input: $input) {
            id
            appDescription {
              appName
              appType
              appId
              businessPriority
            }
            artifactInfo {
              type
              name
              version
              hash
              registry
              visibility
              firstSeenDate
              runtime
              cloudDeployed
              osName
              osVersion
            }
            totalIssuesBySeverity {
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
            registryDescription {
              type
              name
              project
              link
              tags
              uploadTime
              lastUpdate
              buildTime
            }
            cloudData {
              cloudIdentifier
              link
              account
              zone
              cluster
            }
            packages {
              appId
              appName
              repoName
              link
              type
            }
            issueCounts {
              vulnDepIssues
              vulnDepBaseIssues
              vulnDepPublicImageIssues
            }
          }
        }
        """
        return self._execute(query, {"input": {"artifactId": artifact_id}})

    def get_unscanned_artifacts(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        search: str | None = None,
        date_range: dict | None = None,
        filters: dict | None = None,
        sort: dict | None = None,
        owners: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve artifacts that have not yet been scanned.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text search.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            filters: ``UnscannedArtifactFilters`` object.
            sort: Sort specification.
            owners: Owner email filter list.

        Returns:
            ``getUnscannedArtifacts`` response.
        """
        query = """
        query GetUnscannedArtifacts($input: getUnscannedArtifactsInput!) {
          getUnscannedArtifacts(input: $input) {
            total
            offset
            totalFilteredUnscannedArtifacts
            unscannedArtifacts {
              id
              artifactId
              registryType
              registryName
              registryLink
              imageName
              imageTags
              imageCreationDate
              imageDigest
              reason
              error
              scanId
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
                    "dateRange": date_range,
                    "filters": filters,
                    "sort": sort,
                    "owners": owners,
                }
            )
        }
        return self._execute(query, variables)

    def get_artifacts_top_filters(
        self,
        top_filters: list[str],
        *,
        scan_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve aggregated top-filter counts for artifact views.

        Args:
            top_filters: List of ``ArtifactTopFilters`` enum values.
            scan_id: Optional scan context.

        Returns:
            ``getArtifactsTopFilters`` response.
        """
        query = """
        query GetArtifactsTopFilters($input: getArtifactsInput!) {
          getArtifactsTopFilters(input: $input) {
            filter
            count
            label
          }
        }
        """
        return self._execute(
            query,
            {
                "input": _strip_none(
                    {"topFilters": top_filters, "scanId": scan_id}
                )
            },
        )
