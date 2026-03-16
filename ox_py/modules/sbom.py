"""SBOM (Software Bill of Materials) module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class SbomModule(_BaseModule):
    """Query Software Bill of Materials data and vulnerabilities.

    Attach to a client as ``client.sbom``.
    """

    def get_sbom_libraries(
        self,
        *,
        app_id: str | None = None,
        artifact_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
        search: str | None = None,
        filters: dict | None = None,
        sort: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve SBOM library inventory.

        Args:
            app_id: Filter by application ID.
            artifact_id: Filter by artifact ID.
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text search for library name/version.
            filters: ``sbomLibFilters`` object.
            sort: ``sbomLibSortInput`` object.

        Returns:
            ``getSbomLibraries`` response (``sbomLibResponse``).
        """
        query = """
        query GetSbomLibraries($input: getSbomInput!) {
          getSbomLibraries(input: $input) {
            total
            offset
            libraries {
              id
              name
              version
              type
              license
              path
              totalVulnerabilities
              severityBreakdown {
                critical
                high
                medium
                low
                info
              }
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "appId": app_id,
                    "artifactId": artifact_id,
                    "limit": limit,
                    "offset": offset,
                    "search": search,
                    "filters": filters,
                    "sort": sort,
                }
            )
        }
        return self._execute(query, variables)

    def get_sbom_vulnerable_libraries(
        self,
        *,
        app_id: str | None = None,
        artifact_id: str | None = None,
        limit: int = 50,
        offset: int = 0,
        search: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve SBOM libraries with known vulnerabilities.

        Args:
            app_id: Filter by application ID.
            artifact_id: Filter by artifact ID.
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text library search.

        Returns:
            ``getSbomVulnerableLibraries`` response.
        """
        query = """
        query GetSbomVulnerableLibraries($input: sbomVulnerableLibrariesInput!) {
          getSbomVulnerableLibraries(input: $input) {
            total
            offset
            libraries {
              id
              name
              version
              type
              totalVulnerabilities
              highestSeverity
              cveIds
              severityBreakdown {
                critical
                high
                medium
                low
                info
              }
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "appId": app_id,
                    "artifactId": artifact_id,
                    "limit": limit,
                    "offset": offset,
                    "search": search,
                }
            )
        }
        return self._execute(query, variables)

    def get_sbom(
        self,
        *,
        app_id: str | None = None,
        artifact_id: str | None = None,
        format: str | None = None,
    ) -> dict[str, Any]:
        """Export a full SBOM.

        Args:
            app_id: Application identifier.
            artifact_id: Artifact identifier.
            format: Export format (e.g. ``"SPDX"``, ``"CycloneDX"``).

        Returns:
            ``getSbom`` response with SBOM document data.
        """
        query = """
        query GetSbom($input: getApplicationsSbom!) {
          getSbom(input: $input) {
            format
            version
            content
            downloadUrl
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "appId": app_id,
                    "artifactId": artifact_id,
                    "format": format,
                }
            )
        }
        return self._execute(query, variables)

    def get_single_sbom_library(
        self,
        library_id: str,
        *,
        app_id: str | None = None,
        artifact_id: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve detailed information about a specific SBOM library.

        Args:
            library_id: Library identifier.
            app_id: Optional application context.
            artifact_id: Optional artifact context.

        Returns:
            ``getSingleSbomLibrary`` response.
        """
        query = """
        query GetSingleSbomLibrary($input: getSingleSbomLibraryInput!) {
          getSingleSbomLibrary(input: $input) {
            id
            name
            version
            type
            license
            path
            description
            homepage
            totalVulnerabilities
            vulnerabilities {
              cveId
              severity
              description
              fixVersion
              publishedDate
            }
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
        variables = {
            "input": _strip_none(
                {
                    "libraryId": library_id,
                    "appId": app_id,
                    "artifactId": artifact_id,
                }
            )
        }
        return self._execute(query, variables)
