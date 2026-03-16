"""Tests for API module method signatures and GraphQL payload construction."""

import json
import pytest
import respx
import httpx

from ox_py import OxClient

API_URL = "https://api.cloud.ox.security/api/apollo-gateway"
FAKE_KEY = "test-key"


def _captured_body(route) -> dict:
    return json.loads(route.calls[0].request.content)


def _ok(data: dict) -> httpx.Response:
    return httpx.Response(200, json={"data": data})


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------

class TestApplicationsModule:
    def test_get_applications_sends_limit(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getApplications": {"total": 0, "applications": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.applications.get_applications(limit=5)
            body = _captured_body(route)
            assert body["variables"]["input"]["limit"] == 5

    def test_get_applications_strips_none(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getApplications": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.applications.get_applications(limit=10)
            body = _captured_body(route)
            # None fields should be stripped
            assert "scanId" not in body["variables"]["input"]
            assert "search" not in body["variables"]["input"]

    def test_get_applications_includes_optional_fields(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getApplications": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.applications.get_applications(
                    limit=10,
                    search="my-repo",
                    owners=["alice@example.com"],
                    tag_ids=["tag-1"],
                )
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["search"] == "my-repo"
            assert inp["owners"] == ["alice@example.com"]
            assert inp["tagIds"] == ["tag-1"]

    def test_get_single_application_info(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSingleApplicationInfo": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.applications.get_single_application_info("app-123")
            body = _captured_body(route)
            assert body["variables"]["input"]["applicationId"] == "app-123"

    def test_set_priority(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"setPriority": {"hasModifiedPriority": True}}))
            with OxClient(api_key=FAKE_KEY) as client:
                result = client.applications.set_priority(["app-1", "app-2"], 100)
            body = _captured_body(route)
            assert body["variables"]["input"]["appId"] == ["app-1", "app-2"]
            assert body["variables"]["input"]["priority"] == 100


# ---------------------------------------------------------------------------
# Issues
# ---------------------------------------------------------------------------

class TestIssuesModule:
    def test_get_issues_required_params(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getIssues": {"issues": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.get_issues(limit=10)
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["limit"] == 10
            assert inp["offset"] == 0

    def test_get_single_issue_info(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSingleIssueInfo": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.get_single_issue_info("issue-abc")
            body = _captured_body(route)
            assert body["variables"]["input"]["issueId"] == "issue-abc"

    def test_get_single_issue_info_with_scan_id(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSingleIssueInfo": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.get_single_issue_info("issue-abc", scan_id="scan-xyz")
            body = _captured_body(route)
            assert body["variables"]["input"]["scanId"] == "scan-xyz"

    def test_add_comment_to_issue(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"addCommentToIssue": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.add_comment_to_issue("issue-1", "Hello")
            body = _captured_body(route)
            assert body["variables"]["input"]["issueId"] == "issue-1"
            assert body["variables"]["input"]["comment"] == "Hello"

    def test_set_issue_owner(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"setIssueOwner": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.set_issue_owner("issue-1", "bob@example.com")
            body = _captured_body(route)
            assert body["variables"]["input"]["ownerEmail"] == "bob@example.com"

    def test_update_issue_severity(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"updateIssueSeverity": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.update_issue_severity("issue-1", "high", reason="Risk accepted")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["severity"] == "high"
            assert inp["reason"] == "Risk accepted"

    def test_update_issue_severity_strips_none_reason(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"updateIssueSeverity": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.update_issue_severity("issue-1", "medium")
            body = _captured_body(route)
            assert "reason" not in body["variables"]["input"]

    def test_reset_issue_owner(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"resetIssueOwner": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.issues.reset_issue_owner("issue-1")
            body = _captured_body(route)
            assert body["variables"]["input"]["issueId"] == "issue-1"


# ---------------------------------------------------------------------------
# Artifacts
# ---------------------------------------------------------------------------

class TestArtifactsModule:
    def test_get_artifacts_v2(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getArtifactsV2": {"artifacts": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.artifacts.get_artifacts_v2(limit=5, offset=10)
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["limit"] == 5
            assert inp["offset"] == 10

    def test_get_artifact(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getArtifact": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.artifacts.get_artifact("artifact-hash-123")
            body = _captured_body(route)
            assert body["variables"]["input"]["artifactId"] == "artifact-hash-123"

    def test_get_unscanned_artifacts(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getUnscannedArtifacts": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.artifacts.get_unscanned_artifacts(limit=20)
            body = _captured_body(route)
            assert body["variables"]["input"]["limit"] == 20


# ---------------------------------------------------------------------------
# Exclusions
# ---------------------------------------------------------------------------

class TestExclusionsModule:
    def test_exclude_issues(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"excludeIssues": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.exclusions.exclude_issues(["i-1", "i-2"], reason="False positive")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["issueIds"] == ["i-1", "i-2"]
            assert inp["reason"] == "False positive"

    def test_exclude_issues_strips_none(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"excludeIssues": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.exclusions.exclude_issues(["i-1"], reason="FP")
            body = _captured_body(route)
            assert "rule" not in body["variables"]["input"]
            assert "scope" not in body["variables"]["input"]

    def test_exclude_applications(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"excludeApplications": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.exclusions.exclude_applications(["app-1"], reason="Out of scope")
            body = _captured_body(route)
            assert body["variables"]["input"]["appIds"] == ["app-1"]

    def test_get_exclusions(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getExclusions": {"exclusions": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.exclusions.get_exclusions(limit=20)
            body = _captured_body(route)
            assert body["variables"]["input"]["limit"] == 20


# ---------------------------------------------------------------------------
# Tags
# ---------------------------------------------------------------------------

class TestTagsModule:
    def test_get_all_tags(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getAllTags": {"tags": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.tags.get_all_tags(search="prod")
            body = _captured_body(route)
            assert body["variables"]["input"]["search"] == "prod"

    def test_add_tags(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"addTags": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.tags.add_tags([{"name": "prod", "type": "CUSTOM"}])
            body = _captured_body(route)
            assert body["variables"]["input"]["tags"][0]["name"] == "prod"

    def test_remove_tags(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"removeTags": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.tags.remove_tags(["tag-1", "tag-2"])
            body = _captured_body(route)
            assert body["variables"]["input"]["tagIds"] == ["tag-1", "tag-2"]

    def test_modify_apps_tags(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"modifyAppsTags": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.tags.modify_apps_tags(
                    ["app-1"],
                    tag_ids_to_add=["t1"],
                    tag_ids_to_remove=["t2"],
                )
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["tagIdsToAdd"] == ["t1"]
            assert inp["tagIdsToRemove"] == ["t2"]


# ---------------------------------------------------------------------------
# Audit
# ---------------------------------------------------------------------------

class TestAuditModule:
    def test_get_logs(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getLogs": []}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.audit.get_logs(
                    limit=10,
                    skip=5,
                    log_types=["SCAN"],
                    user_emails=["alice@example.com"],
                )
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["limit"] == 10
            assert inp["skip"] == 5
            assert inp["logTypes"] == ["SCAN"]
            assert inp["userEmails"] == ["alice@example.com"]

    def test_get_logs_count(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getLogsCount": {"count": 42}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.audit.get_logs_count(log_types=["SCAN"])
            body = _captured_body(route)
            assert body["variables"]["input"]["logTypes"] == ["SCAN"]


# ---------------------------------------------------------------------------
# Organization
# ---------------------------------------------------------------------------

class TestOrganizationModule:
    def test_get_members(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getMembers": []}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.organization.get_members()
            body = _captured_body(route)
            assert "getMembers" in body["query"]

    def test_create_invitation(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"createInvitation": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.organization.create_invitation("bob@example.com", "admin")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["email"] == "bob@example.com"
            assert inp["role"] == "admin"

    def test_create_invitation_strips_none_scopes(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"createInvitation": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.organization.create_invitation("bob@example.com", "admin")
            body = _captured_body(route)
            assert "scopes" not in body["variables"]["input"]

    def test_delete_invitation(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"deleteInvitation": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.organization.delete_invitation("inv-123")
            body = _captured_body(route)
            assert body["variables"]["id"] == "inv-123"


# ---------------------------------------------------------------------------
# Connectors
# ---------------------------------------------------------------------------

class TestConnectorsModule:
    def test_get_connectors_by_family(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getConnectorsByFamily": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.connectors.get_connectors_by_family("Code Security")
            body = _captured_body(route)
            assert body["variables"]["family"] == "Code Security"

    def test_add_credentials(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"addCredentials": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.connectors.add_credentials(
                    "connector-1",
                    "TOKEN",
                    {"token": "abc123"},
                )
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["connectorID"] == "connector-1"
            assert inp["credentialsType"] == "TOKEN"
            assert inp["credentialsInput"]["token"] == "abc123"

    def test_remove_credentials(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"removeCredentials": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.connectors.remove_credentials("connector-1", credentials_id="cred-99")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["connectorID"] == "connector-1"
            assert inp["credentialsId"] == "cred-99"


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class TestPipelineModule:
    def test_get_pipeline_summary(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getPipelineSummary": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.pipeline.get_pipeline_summary(app_ids=["app-1"])
            body = _captured_body(route)
            assert body["variables"]["input"]["appIds"] == ["app-1"]

    def test_get_pipeline_scan_settings(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getPipelineScanSettings": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.pipeline.get_pipeline_scan_settings("app-abc")
            body = _captured_body(route)
            assert body["variables"]["input"]["appId"] == "app-abc"


# ---------------------------------------------------------------------------
# Cloud Security
# ---------------------------------------------------------------------------

class TestCloudSecurityModule:
    def test_get_cloud_items(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getCloudItems": {"cloudItems": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.cloud_security.get_cloud_items(limit=10)
            body = _captured_body(route)
            assert body["variables"]["input"]["limit"] == 10

    def test_get_single_cloud_bom_item(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSingleCloudBomItem": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.cloud_security.get_single_cloud_bom_item("item-xyz")
            body = _captured_body(route)
            assert body["variables"]["input"]["id"] == "item-xyz"


# ---------------------------------------------------------------------------
# SBOM
# ---------------------------------------------------------------------------

class TestSbomModule:
    def test_get_sbom_libraries(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSbomLibraries": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.sbom.get_sbom_libraries(app_id="app-1", limit=25)
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["appId"] == "app-1"
            assert inp["limit"] == 25

    def test_get_single_sbom_library(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getSingleSbomLibrary": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.sbom.get_single_sbom_library("lib-123", app_id="app-1")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["libraryId"] == "lib-123"
            assert inp["appId"] == "app-1"


# ---------------------------------------------------------------------------
# CICD Issues
# ---------------------------------------------------------------------------

class TestCicdIssuesModule:
    def test_get_cicd_issues(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getCicdIssues": {"issues": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.cicd_issues.get_cicd_issues(limit=10, offset=0)
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["limit"] == 10
            assert inp["offset"] == 0

    def test_get_cicd_issue(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getCicdIssue": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.cicd_issues.get_cicd_issue("cicd-issue-1")
            body = _captured_body(route)
            assert body["variables"]["input"]["issueId"] == "cicd-issue-1"


# ---------------------------------------------------------------------------
# Workflows
# ---------------------------------------------------------------------------

class TestWorkflowsModule:
    def test_get_pipeline_applications(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getPipelineApplications": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.workflows.get_pipeline_applications(limit=10)
            body = _captured_body(route)
            assert body["variables"]["input"]["limit"] == 10

    def test_update_workflow(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"updateWorkflow": {}}))
            policy = {"workflowType": "BLOCK", "triggers": [], "actions": []}
            with OxClient(api_key=FAKE_KEY) as client:
                client.workflows.update_workflow(["app-1"], policy)
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["appIds"] == ["app-1"]
            assert inp["policy"]["workflowType"] == "BLOCK"


# ---------------------------------------------------------------------------
# Application Owners
# ---------------------------------------------------------------------------

class TestApplicationOwnersModule:
    def test_get_app_owners(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getAppOwners": []}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.application_owners.get_app_owners(app_ids=["app-1"], role="OWNER")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["appIds"] == ["app-1"]
            assert inp["role"] == "OWNER"

    def test_set_app_owners(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"setAppOwners": {}}))
            owners = [{"email": "alice@example.com", "name": "Alice"}]
            with OxClient(api_key=FAKE_KEY) as client:
                client.application_owners.set_app_owners(["app-1"], owners, "OWNER")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["appIds"] == ["app-1"]
            assert inp["role"] == "OWNER"
            assert inp["owners"][0]["email"] == "alice@example.com"


# ---------------------------------------------------------------------------
# API Security
# ---------------------------------------------------------------------------

class TestApiSecurityModule:
    def test_get_api_security_items(self):
        with respx.mock:
            route = respx.post(API_URL).mock(return_value=_ok({"getApiSecurityItems": {"items": []}}))
            with OxClient(api_key=FAKE_KEY) as client:
                client.api_security.get_api_security_items(limit=10, search="auth")
            body = _captured_body(route)
            inp = body["variables"]["input"]
            assert inp["limit"] == 10
            assert inp["search"] == "auth"
