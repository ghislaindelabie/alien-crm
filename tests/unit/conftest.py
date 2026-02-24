"""Unit test fixtures — no external dependencies required."""

import json
import os
import pytest


@pytest.fixture(scope="session")
def project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


@pytest.fixture(scope="session")
def notion_schemas_path(project_root):
    return os.path.join(project_root, "notion-crm", "schemas.md")


@pytest.fixture(scope="session")
def workflow_json_path(project_root):
    return os.path.join(project_root, "lemlist-n8n", "workflow.json")


@pytest.fixture(scope="session")
def workflow_data(workflow_json_path):
    """Load and parse workflow.json. Skip if file doesn't exist (pre-merge)."""
    if not os.path.exists(workflow_json_path):
        pytest.skip("workflow.json not yet merged (PR #5)")
    with open(workflow_json_path) as f:
        return json.load(f)


@pytest.fixture(scope="session")
def db_ids_path(project_root):
    return os.path.join(project_root, "notion-crm", "db-ids.md")


@pytest.fixture(scope="session")
def prompt_templates_path(project_root):
    return os.path.join(project_root, "notion-crm", "prompt-templates.md")
