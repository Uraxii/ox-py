"""Pipeline module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class PipelineModule(_BaseModule):
    """Query and configure CI/CD pipeline scan settings and trend data.

    Attach to a client as ``client.pipeline``.
    """

    def get_pipeline_summary(
        self,
        *,
        app_ids: list[str] | None = None,
        date_range: dict | None = None,
        filters: dict | None = None,
    ) -> dict[str, Any]:
        """Retrieve pipeline scan summary statistics.

        Args:
            app_ids: Filter by specific application IDs.
            date_range: ``{"from": <ms>, "to": <ms>}`` filter.
            filters: ``pipelineSummaryFilters`` object.

        Returns:
            ``getPipelineSummary`` response (``pipelineSummaryResponse``).
        """
        query = """
        query GetPipelineSummary($input: getPipelineSummaryInput!) {
          getPipelineSummary(input: $input) {
            totalScans
            blockedScans
            monitoredScans
            passedScans
            totalIssues
            blockedIssues
            monitoredIssues
          }
        }
        """
        variables = {
            "input": _strip_none(
                {
                    "appIds": app_ids,
                    "dateRange": date_range,
                    "filters": filters,
                }
            )
        }
        return self._execute(query, variables)

    def get_blocked_vs_monitor_trend(
        self,
        *,
        date_range: dict,
        app_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve trend data comparing blocked vs monitored pipeline scans.

        Args:
            date_range: ``{"from": <ms>, "to": <ms>}`` required range.
            app_ids: Optional filter by application IDs.

        Returns:
            ``getBlockedVsMonitorTrend`` response.
        """
        query = """
        query GetBlockedVsMonitorTrend($input: getPipelineSummaryInput!) {
          getBlockedVsMonitorTrend(input: $input) {
            date
            blocked
            monitored
            passed
          }
        }
        """
        variables = {
            "input": _strip_none({"dateRange": date_range, "appIds": app_ids})
        }
        return self._execute(query, variables)

    def get_duration_trend(
        self,
        *,
        date_range: dict,
        app_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve pipeline scan duration trend data.

        Args:
            date_range: ``{"from": <ms>, "to": <ms>}`` required range.
            app_ids: Optional filter by application IDs.

        Returns:
            ``getDurationTrend`` response.
        """
        query = """
        query GetDurationTrend($input: getPipelineSummaryInput!) {
          getDurationTrend(input: $input) {
            date
            averageDuration
            minDuration
            maxDuration
          }
        }
        """
        variables = {
            "input": _strip_none({"dateRange": date_range, "appIds": app_ids})
        }
        return self._execute(query, variables)

    def get_severity_trends_in_pipeline(
        self,
        *,
        date_range: dict,
        app_ids: list[str] | None = None,
    ) -> dict[str, Any]:
        """Retrieve trend data for severity levels across pipeline scans.

        Args:
            date_range: ``{"from": <ms>, "to": <ms>}`` required range.
            app_ids: Optional filter by application IDs.

        Returns:
            ``getSeverityTrendsInPipeline`` response.
        """
        query = """
        query GetSeverityTrendsInPipeline($input: getPipelineSummaryInput!) {
          getSeverityTrendsInPipeline(input: $input) {
            date
            critical
            high
            medium
            low
            info
          }
        }
        """
        variables = {
            "input": _strip_none({"dateRange": date_range, "appIds": app_ids})
        }
        return self._execute(query, variables)

    def get_pipeline_scan_settings(
        self,
        app_id: str,
    ) -> dict[str, Any]:
        """Retrieve pipeline scan settings for an application.

        Args:
            app_id: Application identifier.

        Returns:
            ``getPipelineScanSettings`` response (``getPipelineScanSettingsResponse``).
        """
        query = """
        query GetPipelineScanSettings($input: getPipelineScanSettingsInput!) {
          getPipelineScanSettings(input: $input) {
            appId
            blockOnSeverity
            monitorOnSeverity
            isActive
            scanTypes
            triggeringEvents {
              type
              value
              branchSelectionType
              branches
            }
          }
        }
        """
        return self._execute(query, {"input": {"appId": app_id}})

    def set_pipeline_scan_settings(
        self,
        app_id: str,
        settings: dict,
    ) -> dict[str, Any]:
        """Update pipeline scan settings for an application.

        Args:
            app_id: Application identifier.
            settings: ``setPipelineScanSettingsInput`` dict. Fields include:
                ``blockOnSeverity``, ``monitorOnSeverity``, ``isActive``,
                ``scanTypes``, ``triggeringEvents``.

        Returns:
            ``setPipelineScanSettings`` response.
        """
        mutation = """
        mutation SetPipelineScanSettings($input: setPipelineScanSettingsInput!) {
          setPipelineScanSettings(input: $input) {
            appId
            blockOnSeverity
            monitorOnSeverity
            isActive
          }
        }
        """
        return self._execute(
            mutation, {"input": {"appId": app_id, **settings}}
        )
