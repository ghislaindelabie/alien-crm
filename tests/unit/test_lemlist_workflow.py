"""Unit tests: validate the Lemlist n8n workflow configuration.

These tests parse workflow.json and verify structure, tool definitions,
and parameter correctness — no API calls required. Session F should expand these.
"""

import pytest

pytestmark = [pytest.mark.unit, pytest.mark.lemlist]

# ---------------------------------------------------------------------------
# Expected workflow structure
# ---------------------------------------------------------------------------

EXPECTED_TOOLS = {
    "list_campaigns",
    "get_campaign_stats",
    "create_lead",
    "get_lead",
    "delete_lead",
    "get_activities",
}

EXPECTED_METHODS = {
    "list_campaigns": "GET",
    "get_campaign_stats": "GET",
    "create_lead": "POST",
    "get_lead": "GET",
    "delete_lead": "DELETE",
    "get_activities": "GET",
}

LEMLIST_API_BASE = "https://api.lemlist.com/api"


class TestWorkflowStructure:
    """Verify the n8n workflow JSON has correct top-level structure."""

    def test_workflow_has_name(self, workflow_data):
        assert "name" in workflow_data
        assert "Lemlist" in workflow_data["name"]

    def test_workflow_has_nodes(self, workflow_data):
        assert "nodes" in workflow_data
        assert len(workflow_data["nodes"]) > 0

    def test_mcp_trigger_present(self, workflow_data):
        triggers = [
            n for n in workflow_data["nodes"]
            if n["type"] == "@n8n/n8n-nodes-langchain.mcpTrigger"
        ]
        assert len(triggers) == 1, "Exactly one MCP Server Trigger expected"

    def test_mcp_trigger_path(self, workflow_data):
        trigger = next(
            n for n in workflow_data["nodes"]
            if n["type"] == "@n8n/n8n-nodes-langchain.mcpTrigger"
        )
        assert trigger["parameters"]["path"] == "lemlist-mcp-server"


class TestToolNodes:
    """Verify all 6 Lemlist tool nodes exist with correct configuration."""

    def _tool_nodes(self, workflow_data):
        return {
            n["name"]: n for n in workflow_data["nodes"]
            if n["type"] == "@n8n/n8n-nodes-langchain.toolHttpRequest"
        }

    def test_all_six_tools_present(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        assert set(tools.keys()) == EXPECTED_TOOLS, (
            f"Missing tools: {EXPECTED_TOOLS - set(tools.keys())}"
        )

    @pytest.mark.parametrize("tool_name,method", EXPECTED_METHODS.items())
    def test_tool_http_method(self, workflow_data, tool_name, method):
        tools = self._tool_nodes(workflow_data)
        if tool_name not in tools:
            pytest.skip(f"{tool_name} not in workflow")
        assert tools[tool_name]["parameters"]["method"] == method

    def test_all_tools_use_lemlist_api(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        for name, node in tools.items():
            url = node["parameters"]["url"]
            # Remove n8n expression prefix if present
            clean_url = url.lstrip("=")
            assert clean_url.startswith(LEMLIST_API_BASE), (
                f"Tool '{name}' URL doesn't start with Lemlist API base: {url}"
            )

    def test_all_tools_use_credentials(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        for name, node in tools.items():
            assert node["parameters"].get("authentication") == "predefinedCredentialType", (
                f"Tool '{name}' should use predefined credentials"
            )
            assert "credentials" in node, f"Tool '{name}' missing credentials block"

    def test_tools_have_descriptions(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        for name, node in tools.items():
            desc = node["parameters"].get("description", "")
            assert len(desc) > 10, (
                f"Tool '{name}' description too short: '{desc}'"
            )


class TestToolParameters:
    """Verify tools that accept parameters use $fromAI() expressions."""

    def _tool_nodes(self, workflow_data):
        return {
            n["name"]: n for n in workflow_data["nodes"]
            if n["type"] == "@n8n/n8n-nodes-langchain.toolHttpRequest"
        }

    def test_get_campaign_stats_requires_campaign_id(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("get_campaign_stats")
        if not node:
            pytest.skip("get_campaign_stats not in workflow")
        assert "$fromAI" in node["parameters"]["url"]
        assert "campaignId" in node["parameters"]["url"]

    def test_create_lead_requires_email_and_campaign(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("create_lead")
        if not node:
            pytest.skip("create_lead not in workflow")
        url = node["parameters"]["url"]
        assert "$fromAI" in url
        assert "campaignId" in url
        assert "email" in url

    def test_create_lead_sends_body(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("create_lead")
        if not node:
            pytest.skip("create_lead not in workflow")
        assert node["parameters"].get("sendBody") is True
        body_params = node["parameters"].get("bodyParameters", {}).get("parameters", [])
        param_names = {p["name"] for p in body_params}
        assert "firstName" in param_names, "create_lead missing firstName param"
        assert "lastName" in param_names, "create_lead missing lastName param"

    def test_get_lead_requires_email_and_campaign(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("get_lead")
        if not node:
            pytest.skip("get_lead not in workflow")
        url = node["parameters"]["url"]
        assert "campaignId" in url
        assert "email" in url

    def test_delete_lead_requires_email_and_campaign(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("delete_lead")
        if not node:
            pytest.skip("delete_lead not in workflow")
        url = node["parameters"]["url"]
        assert "campaignId" in url
        assert "email" in url

    def test_list_campaigns_no_dynamic_params(self, workflow_data):
        tools = self._tool_nodes(workflow_data)
        node = tools.get("list_campaigns")
        if not node:
            pytest.skip("list_campaigns not in workflow")
        assert "$fromAI" not in node["parameters"]["url"], (
            "list_campaigns should not require dynamic parameters"
        )
