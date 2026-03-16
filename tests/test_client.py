"""Tests for OxClient core behaviour."""

import json

import pytest
import respx
import httpx

from ox_py import OxClient, OxDryRunResult
from ox_py.exceptions import OxAPIError, OxAuthError, OxHTTPError, OxRateLimitError

API_URL = "https://api.cloud.ox.security/api/apollo-gateway"
FAKE_KEY = "test-key"
QUERY = "query { getMembers { id } }"


class TestOxClientAuth:
    def test_sends_authorization_header(self):
        with respx.mock:
            route = respx.post(API_URL).mock(
                return_value=httpx.Response(200, json={"data": {"getMembers": []}})
            )
            with OxClient(api_key=FAKE_KEY) as client:
                client.execute(QUERY)

            assert route.called
            sent_headers = route.calls[0].request.headers
            assert sent_headers["Authorization"] == FAKE_KEY
            assert sent_headers["Content-Type"] == "application/json"

    def test_raises_ox_auth_error_on_401(self):
        with respx.mock:
            respx.post(API_URL).mock(return_value=httpx.Response(401, text="Unauthorized"))
            with OxClient(api_key=FAKE_KEY) as client:
                with pytest.raises(OxAuthError):
                    client.execute(QUERY)

    def test_raises_ox_auth_error_on_403(self):
        with respx.mock:
            respx.post(API_URL).mock(return_value=httpx.Response(403, text="Forbidden"))
            with OxClient(api_key=FAKE_KEY) as client:
                with pytest.raises(OxAuthError):
                    client.execute(QUERY)

    def test_raises_rate_limit_error_on_429(self):
        with respx.mock:
            respx.post(API_URL).mock(return_value=httpx.Response(429, text="Too Many Requests"))
            with OxClient(api_key=FAKE_KEY) as client:
                with pytest.raises(OxRateLimitError):
                    client.execute(QUERY)

    def test_raises_http_error_on_500(self):
        with respx.mock:
            respx.post(API_URL).mock(
                return_value=httpx.Response(500, text="Internal Server Error")
            )
            with OxClient(api_key=FAKE_KEY) as client:
                with pytest.raises(OxHTTPError) as exc_info:
                    client.execute(QUERY)
            assert exc_info.value.status_code == 500

    def test_raises_api_error_on_graphql_errors(self):
        with respx.mock:
            respx.post(API_URL).mock(
                return_value=httpx.Response(
                    200,
                    json={"errors": [{"message": "Field not found"}]},
                )
            )
            with OxClient(api_key=FAKE_KEY) as client:
                with pytest.raises(OxAPIError) as exc_info:
                    client.execute(QUERY)
            assert "Field not found" in str(exc_info.value)
            assert exc_info.value.errors[0]["message"] == "Field not found"

    def test_returns_data_on_success(self):
        with respx.mock:
            respx.post(API_URL).mock(
                return_value=httpx.Response(
                    200, json={"data": {"getMembers": [{"id": "m1"}]}}
                )
            )
            with OxClient(api_key=FAKE_KEY) as client:
                data = client.execute(QUERY)
            assert data == {"getMembers": [{"id": "m1"}]}

    def test_sends_variables(self):
        with respx.mock:
            route = respx.post(API_URL).mock(
                return_value=httpx.Response(200, json={"data": {}})
            )
            with OxClient(api_key=FAKE_KEY) as client:
                client.execute(QUERY, variables={"limit": 10})

            body = json.loads(route.calls[0].request.content)
            assert body["variables"] == {"limit": 10}

    def test_context_manager(self):
        with respx.mock:
            respx.post(API_URL).mock(return_value=httpx.Response(200, json={"data": {}}))
            with OxClient(api_key=FAKE_KEY) as client:
                assert client is not None

    def test_repr_does_not_contain_api_key(self):
        client = OxClient(api_key="super-secret-key")
        assert "super-secret-key" not in repr(client)
        assert "OxClient" in repr(client)


MUTATION = """
mutation SetIssueOwner($input: setIssueOwnerInput!) {
  setIssueOwner(input: $input) {
    issueId
  }
}
"""
ANON_MUTATION = "mutation { setIssueOwner(input: {}) { issueId } }"


class TestDryRun:
    def test_mutation_is_intercepted_no_http_call(self):
        with respx.mock:
            client = OxClient(api_key=FAKE_KEY, dry_run=True)
            result = client.execute(MUTATION, variables={"input": {"issueId": "abc"}})

        assert isinstance(result, OxDryRunResult)
        assert not respx.calls  # no HTTP request made

    def test_mutation_name_is_extracted(self):
        client = OxClient(api_key=FAKE_KEY, dry_run=True)
        result = client.execute(MUTATION, variables={"input": {"issueId": "abc"}})
        assert isinstance(result, OxDryRunResult)
        assert result.mutation_name == "SetIssueOwner"

    def test_variables_are_captured(self):
        variables = {"input": {"issueId": "abc", "ownerEmail": "user@example.com"}}
        client = OxClient(api_key=FAKE_KEY, dry_run=True)
        result = client.execute(MUTATION, variables=variables)
        assert isinstance(result, OxDryRunResult)
        assert result.variables == variables

    def test_variables_are_shallow_copied(self):
        variables = {"input": {"issueId": "abc"}}
        client = OxClient(api_key=FAKE_KEY, dry_run=True)
        result = client.execute(MUTATION, variables=variables)
        assert isinstance(result, OxDryRunResult)
        variables["extra"] = "injected"
        assert "extra" not in result.variables  # type: ignore[operator]

    def test_no_variables_captured_as_none(self):
        client = OxClient(api_key=FAKE_KEY, dry_run=True)
        result = client.execute(MUTATION)
        assert isinstance(result, OxDryRunResult)
        assert result.variables is None

    def test_anonymous_mutation_returns_unknown_name(self):
        client = OxClient(api_key=FAKE_KEY, dry_run=True)
        result = client.execute(ANON_MUTATION)
        assert isinstance(result, OxDryRunResult)
        assert result.mutation_name == "UnknownMutation"

    def test_query_still_executes_in_dry_run_mode(self):
        with respx.mock:
            respx.post(API_URL).mock(
                return_value=httpx.Response(200, json={"data": {"getIssues": []}})
            )
            client = OxClient(api_key=FAKE_KEY, dry_run=True)
            result = client.execute(QUERY)

        assert result == {"getIssues": []}

    def test_dry_run_false_by_default_executes_mutation(self):
        with respx.mock:
            respx.post(API_URL).mock(
                return_value=httpx.Response(200, json={"data": {"setIssueOwner": {"issueId": "abc"}}})
            )
            client = OxClient(api_key=FAKE_KEY)
            result = client.execute(MUTATION, variables={"input": {"issueId": "abc"}})

        assert result == {"setIssueOwner": {"issueId": "abc"}}
