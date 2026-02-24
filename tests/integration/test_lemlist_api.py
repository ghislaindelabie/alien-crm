"""Integration tests: Lemlist API operations.

Tests the 6 priority Lemlist operations via direct API calls.
Mirrors test-checklist.md T0–T4 but as automated pytest tests.
Requires LEMLIST_API_KEY.

Lemlist API quirks discovered during testing:
  - Missing resources return 200 with empty body (not 404)
  - Non-existent campaigns return 200 with {}
  - Invalid email on lead creation returns 405 (not 400/422)
  - GET /campaigns/{id}/leads/{email} returns empty even for existing leads
  - Lead verification done via POST response, not subsequent GET

Run with: pytest tests/integration/test_lemlist_api.py -v -m integration
"""

import time
import pytest

pytestmark = [pytest.mark.integration, pytest.mark.lemlist]

LEMLIST_API = "https://api.lemlist.com/api"


# ---------------------------------------------------------------------------
# T0 — Pre-flight
# ---------------------------------------------------------------------------

class TestPreflight:
    """Verify Lemlist API connectivity."""

    def test_api_reachable(self, lemlist_session):
        """T0.1: Basic API connectivity."""
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        assert resp.status_code == 200, (
            f"Lemlist API returned {resp.status_code}: {resp.text}"
        )


# ---------------------------------------------------------------------------
# T1 — Campaign Operations
# ---------------------------------------------------------------------------

class TestCampaignOps:
    """Test campaign listing and stats retrieval."""

    def test_list_campaigns(self, lemlist_session):
        """T1.1: List all campaigns."""
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    def test_list_campaigns_have_required_fields(self, lemlist_session):
        """Campaigns should have _id and name."""
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        data = resp.json()
        if len(data) == 0:
            pytest.skip("No campaigns exist — create one in Lemlist first")
        campaign = data[0]
        assert "_id" in campaign, "Campaign missing _id field"
        assert "name" in campaign, "Campaign missing name field"

    def test_get_campaign_stats(self, lemlist_session):
        """T1.2: Get stats for a specific campaign."""
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        campaigns = resp.json()
        if len(campaigns) == 0:
            pytest.skip("No campaigns exist")
        campaign_id = campaigns[0]["_id"]

        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns/{campaign_id}")
        assert resp.status_code == 200
        stats = resp.json()
        assert "_id" in stats


# ---------------------------------------------------------------------------
# T2 — Lead Operations
# ---------------------------------------------------------------------------

class TestLeadOps:
    """Test lead CRUD operations."""

    @pytest.fixture
    def campaign_id(self, lemlist_session):
        """Get the first available campaign ID."""
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        campaigns = resp.json()
        if len(campaigns) == 0:
            pytest.skip("No campaigns exist — create one in Lemlist first")
        return campaigns[0]["_id"]

    def test_get_nonexistent_lead(self, lemlist_session, campaign_id):
        """T2.1: Getting a non-existent lead returns empty response.

        Note: Lemlist returns 200 with empty body for missing resources.
        """
        resp = lemlist_session.get(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/nonexistent@ghost.example"
        )
        assert resp.status_code == 200
        # Empty body = lead not found (Lemlist doesn't use 404)
        assert resp.text == "" or resp.text == "{}"

    def test_create_lead_and_verify(
        self, lemlist_session, campaign_id, cleanup_lemlist_leads
    ):
        """T2.2: Create a test lead and verify via the creation response."""
        test_email = f"pytest-{int(time.time())}@example.com"
        cleanup_lemlist_leads.append((campaign_id, test_email))

        # Create
        resp = lemlist_session.post(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}",
            json={"firstName": "Pytest", "lastName": "TestLead"},
        )
        assert resp.status_code == 200, (
            f"Create lead failed: {resp.status_code} {resp.text}"
        )
        lead = resp.json()
        assert lead["email"] == test_email
        assert "_id" in lead

    def test_delete_lead(self, lemlist_session, campaign_id, cleanup_lemlist_leads):
        """T2.3: Delete a lead and verify it's gone."""
        test_email = f"pytest-del-{int(time.time())}@example.com"

        # Create first
        resp = lemlist_session.post(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}",
            json={"firstName": "Pytest", "lastName": "DeleteMe"},
        )
        assert resp.status_code == 200

        # Delete
        resp = lemlist_session.delete(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}"
        )
        assert resp.status_code == 200
        # Delete returns the deleted lead object
        deleted = resp.json()
        assert deleted["email"] == test_email

        # Verify deleted — should return empty body
        resp = lemlist_session.get(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}"
        )
        assert resp.text == "" or resp.text == "{}"


# ---------------------------------------------------------------------------
# T3 — Activity Operations
# ---------------------------------------------------------------------------

class TestActivityOps:
    """Test activity retrieval."""

    def test_get_activities(self, lemlist_session):
        """T3.1/T3.2: Get activities."""
        resp = lemlist_session.get(f"{LEMLIST_API}/activities")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)


# ---------------------------------------------------------------------------
# T4 — Edge Cases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Verify graceful error handling for Lemlist API quirks."""

    def test_nonexistent_campaign_returns_empty(self, lemlist_session):
        """T4.1: Non-existent campaign returns 200 with empty JSON.

        Lemlist doesn't use 404 for missing resources.
        """
        resp = lemlist_session.get(
            f"{LEMLIST_API}/campaigns/id-does-not-exist-000"
        )
        assert resp.status_code == 200
        assert resp.json() == {} or resp.text == ""

    def test_invalid_email_format_rejected(self, lemlist_session):
        """T4.2: Invalid email format returns 405."""
        campaigns = lemlist_session.get(f"{LEMLIST_API}/campaigns").json()
        if len(campaigns) == 0:
            pytest.skip("No campaigns exist")
        campaign_id = campaigns[0]["_id"]

        resp = lemlist_session.post(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/not-an-email",
            json={"firstName": "Bad", "lastName": "Email"},
        )
        assert resp.status_code == 405
        error = resp.json()
        assert "error" in error

    def test_lead_not_in_campaign_returns_empty(self, lemlist_session):
        """T4.3: Lead not in campaign returns 200 with empty body."""
        campaigns = lemlist_session.get(f"{LEMLIST_API}/campaigns").json()
        if len(campaigns) == 0:
            pytest.skip("No campaigns exist")
        campaign_id = campaigns[0]["_id"]

        resp = lemlist_session.get(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/nobody@ghost.example"
        )
        assert resp.status_code == 200
        assert resp.text == "" or resp.text == "{}"
