"""Shared test fixtures for alien-crm test suite."""

import os
import pytest
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


# ---------------------------------------------------------------------------
# Environment helpers
# ---------------------------------------------------------------------------

def _require_env(key: str) -> str:
    val = os.getenv(key)
    if not val:
        pytest.skip(f"Missing env var: {key}")
    return val


# ---------------------------------------------------------------------------
# Notion fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def notion_token():
    return _require_env("NOTION_TOKEN")


@pytest.fixture(scope="session")
def notion_client(notion_token):
    from notion_client import Client
    return Client(auth=notion_token)


@pytest.fixture(scope="session")
def notion_db_ids():
    """All 4 Notion database IDs."""
    return {
        "contacts": _require_env("NOTION_CONTACTS_DB_ID"),
        "companies": _require_env("NOTION_COMPANIES_DB_ID"),
        "deals": _require_env("NOTION_DEALS_DB_ID"),
        "interactions": _require_env("NOTION_INTERACTIONS_DB_ID"),
    }


@pytest.fixture(scope="session")
def notion_ds_ids(notion_client, notion_db_ids):
    """Derive data source IDs from database IDs (notion-client v3).

    In v3, queries use data_sources.query(data_source_id=...) instead of
    databases.query(database_id=...). The DS ID is fetched from each DB.
    """
    ds_ids = {}
    for name, db_id in notion_db_ids.items():
        db = notion_client.databases.retrieve(database_id=db_id)
        data_sources = db.get("data_sources", [])
        assert len(data_sources) > 0, f"No data source found for {name} DB"
        ds_ids[name] = data_sources[0]["id"]
    return ds_ids


@pytest.fixture
def cleanup_notion_pages(notion_client):
    """Collect page IDs during a test; archive them all on teardown."""
    created_pages: list[str] = []
    yield created_pages
    for page_id in created_pages:
        try:
            notion_client.pages.update(page_id, archived=True)
        except Exception:
            pass  # best-effort cleanup


# ---------------------------------------------------------------------------
# Lemlist fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def lemlist_api_key():
    return _require_env("LEMLIST_API_KEY")


@pytest.fixture(scope="session")
def lemlist_session(lemlist_api_key):
    """Requests session pre-configured for Lemlist API."""
    import requests
    s = requests.Session()
    s.auth = ("", lemlist_api_key)
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture
def cleanup_lemlist_leads(lemlist_session):
    """Collect (campaign_id, email) pairs; delete them on teardown."""
    created_leads: list[tuple[str, str]] = []
    yield created_leads
    for campaign_id, email in created_leads:
        try:
            lemlist_session.delete(
                f"https://api.lemlist.com/api/campaigns/{campaign_id}/leads/{email}"
            )
        except Exception:
            pass


# ---------------------------------------------------------------------------
# n8n MCP fixtures (for E2E tests)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def n8n_mcp_url():
    return _require_env("N8N_MCP_URL")


@pytest.fixture(scope="session")
def n8n_mcp_token():
    return _require_env("N8N_MCP_TOKEN")
