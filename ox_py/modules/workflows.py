"""Workflows module."""

from __future__ import annotations

from typing import Any

from ._base import _BaseModule, _strip_none


class WorkflowsModule(_BaseModule):
    """Query and configure pipeline workflow policies.

    Attach to a client as ``client.workflows``.
    """

    def get_pipeline_applications(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        search: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve applications with pipeline configurations.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text search.

        Returns:
            ``getPipelineApplications`` response.
        """
        query = """
        query GetPipelineApplications($input: getPipelineApplicationsInput!) {
          getPipelineApplications(input: $input) {
            total
            applications {
              appId
              appName
              repoName
              workflowType
            }
          }
        }
        """
        variables = {
            "input": _strip_none(
                {"limit": limit, "offset": offset, "search": search}
            )
        }
        return self._execute(query, variables)

    def get_pipeline_workflow_applications(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        search: str | None = None,
        workflow_type: str | None = None,
    ) -> dict[str, Any]:
        """Retrieve applications with their workflow policy settings.

        Args:
            limit: Results per page.
            offset: Pagination offset.
            search: Free-text search.
            workflow_type: ``WorkflowType`` enum filter.

        Returns:
            ``getPipelineWorkflowApplications`` response.
        """
        query = """
        query GetPipelineWorkflowApplications($input: getPipelineWorkflowApplicationsInput!) {
          getPipelineWorkflowApplications(input: $input) {
            total
            applications {
              appId
              appName
              repoName
              workflowType
              pipelineSettings {
                blockOnSeverity
                monitorOnSeverity
                isActive
              }
              policy {
                policyId
                policyName
                workflowType
                triggers {
                  type
                  value
                }
                actions {
                  type
                  value
                }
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
                    "workflowType": workflow_type,
                }
            )
        }
        return self._execute(query, variables)

    def update_workflow(
        self,
        app_ids: list[str],
        policy: dict,
        *,
        pipeline_settings: dict | None = None,
    ) -> dict[str, Any]:
        """Update workflow policy configuration for applications.

        Args:
            app_ids: Application IDs to update.
            policy: ``updateWorkflowPolicyInput`` dict with ``workflowType``,
                ``triggers`` list, and ``actions`` list.
            pipeline_settings: Optional ``pipelineSettingsInput`` dict
                (``blockOnSeverity``, ``monitorOnSeverity``, ``isActive``).

        Returns:
            Mutation response.
        """
        mutation = """
        mutation UpdateWorkflow($input: appInput!) {
          updateWorkflow(input: $input) {
            success
            updatedAppIds
          }
        }
        """
        return self._execute(
            mutation,
            {
                "input": _strip_none(
                    {
                        "appIds": app_ids,
                        "policy": policy,
                        "pipelineSettings": pipeline_settings,
                    }
                )
            },
        )
