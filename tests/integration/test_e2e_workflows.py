"""End-to-end tests: cross-system CRM workflows.

Tests that span Notion + Lemlist, simulating real business operations.
Requires both NOTION_TOKEN and LEMLIST_API_KEY.

Run with: pytest tests/integration/test_e2e_workflows.py -v -m e2e
"""

import time
import pytest

pytestmark = [pytest.mark.e2e, pytest.mark.notion, pytest.mark.lemlist]

LEMLIST_API = "https://api.lemlist.com/api"


class TestNewProspectWorkflow:
    """E2E: Create a new prospect across Notion + Lemlist.

    Workflow:
    1. Create company in Notion
    2. Create contact in Notion (linked to company)
    3. Create deal in Notion (linked to company + contact)
    4. Add contact as lead in Lemlist campaign
    5. Verify all records are consistent
    6. Clean up everything
    """

    @pytest.fixture
    def campaign_id(self, lemlist_session):
        resp = lemlist_session.get(f"{LEMLIST_API}/campaigns")
        campaigns = resp.json()
        if len(campaigns) == 0:
            pytest.skip("No Lemlist campaigns — create one first")
        return campaigns[0]["_id"]

    def test_full_prospect_lifecycle(
        self, notion_client, lemlist_session, notion_db_ids,
        campaign_id, cleanup_notion_pages, cleanup_lemlist_leads,
    ):
        test_ts = int(time.time())
        test_email = f"pytest-e2e-{test_ts}@example.com"

        # 1. Create company in Notion
        company = notion_client.pages.create(
            parent={"database_id": notion_db_ids["companies"]},
            properties={
                "Name": {"title": [{"text": {"content": f"E2E TestCo {test_ts}"}}]},
                "Status": {"select": {"name": "Prospect"}},
                "Industry": {"select": {"name": "SaaS"}},
            },
        )
        cleanup_notion_pages.append(company["id"])

        # 2. Create contact linked to company
        contact = notion_client.pages.create(
            parent={"database_id": notion_db_ids["contacts"]},
            properties={
                "Name": {"title": [{"text": {"content": f"E2E Contact {test_ts}"}}]},
                "Email": {"email": test_email},
                "Status": {"select": {"name": "Lead"}},
                "Company": {"relation": [{"id": company["id"]}]},
            },
        )
        cleanup_notion_pages.append(contact["id"])

        # 3. Create deal
        deal = notion_client.pages.create(
            parent={"database_id": notion_db_ids["deals"]},
            properties={
                "Deal Name": {"title": [{"text": {"content": f"E2E Deal {test_ts}"}}]},
                "Company": {"relation": [{"id": company["id"]}]},
                "Contact": {"relation": [{"id": contact["id"]}]},
                "Stage": {"select": {"name": "Discovery"}},
                "Value": {"number": 10000},
                "Priority": {"select": {"name": "Medium"}},
                "PACTS — Pain": {"number": 2},
                "PACTS — Authority": {"number": 2},
                "PACTS — Capacity": {"number": 2},
                "PACTS — Timeline": {"number": 2},
                "PACTS — Strategic Fit": {"number": 2},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        # 4. Add to Lemlist campaign
        cleanup_lemlist_leads.append((campaign_id, test_email))
        resp = lemlist_session.post(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}",
            json={
                "firstName": "E2E",
                "lastName": f"Contact{test_ts}",
                "companyName": f"E2E TestCo {test_ts}",
            },
        )
        assert resp.status_code in (200, 201)

        # 5. Verify Notion records
        # Company exists and has contact linked
        company_read = notion_client.pages.retrieve(page_id=company["id"])
        assert company_read["archived"] is False

        # Contact linked to company
        contact_read = notion_client.pages.retrieve(page_id=contact["id"])
        company_rel = contact_read["properties"]["Company"]["relation"]
        assert len(company_rel) == 1
        assert company_rel[0]["id"] == company["id"]

        # Deal has PACTS Total = 10
        deal_read = notion_client.pages.retrieve(page_id=deal["id"])
        pacts = deal_read["properties"]["PACTS Total"]["formula"]
        if pacts["type"] == "number":
            assert pacts["number"] == 10

        # Verify Lemlist lead
        resp = lemlist_session.get(
            f"{LEMLIST_API}/campaigns/{campaign_id}/leads/{test_email}"
        )
        assert resp.status_code == 200


class TestInteractionLogging:
    """E2E: Log an interaction and verify it links correctly."""

    def test_log_interaction_for_contact(
        self, notion_client, notion_db_ids, cleanup_notion_pages,
    ):
        test_ts = int(time.time())

        # Create contact
        contact = notion_client.pages.create(
            parent={"database_id": notion_db_ids["contacts"]},
            properties={
                "Name": {"title": [{"text": {"content": f"E2E Interaction Contact {test_ts}"}}]},
                "Email": {"email": f"pytest-interaction-{test_ts}@example.com"},
                "Status": {"select": {"name": "Lead"}},
            },
        )
        cleanup_notion_pages.append(contact["id"])

        # Log interaction linked to contact
        interaction = notion_client.pages.create(
            parent={"database_id": notion_db_ids["interactions"]},
            properties={
                "Subject": {"title": [{"text": {"content": f"E2E Test Call {test_ts}"}}]},
                "Type": {"select": {"name": "Call"}},
                "Date": {"date": {"start": "2026-02-24"}},
                "Direction": {"select": {"name": "Outbound"}},
                "Contact": {"relation": [{"id": contact["id"]}]},
                "Summary": {"rich_text": [{"text": {"content": "Test interaction for E2E suite"}}]},
            },
        )
        cleanup_notion_pages.append(interaction["id"])

        # Verify interaction links back to contact
        read = notion_client.pages.retrieve(page_id=interaction["id"])
        contact_rel = read["properties"]["Contact"]["relation"]
        assert len(contact_rel) == 1
        assert contact_rel[0]["id"] == contact["id"]


class TestDealPipeline:
    """E2E: Test deal stage progression."""

    def test_deal_stage_progression(
        self, notion_client, notion_db_ids, cleanup_notion_pages,
    ):
        test_ts = int(time.time())
        stages = ["Discovery", "Proposal", "Negotiation", "Closed Won"]

        deal = notion_client.pages.create(
            parent={"database_id": notion_db_ids["deals"]},
            properties={
                "Deal Name": {"title": [{"text": {"content": f"E2E Pipeline {test_ts}"}}]},
                "Stage": {"select": {"name": "Discovery"}},
                "Value": {"number": 5000},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        # Progress through stages
        for stage in stages[1:]:
            notion_client.pages.update(
                page_id=deal["id"],
                properties={"Stage": {"select": {"name": stage}}},
            )
            read = notion_client.pages.retrieve(page_id=deal["id"])
            assert read["properties"]["Stage"]["select"]["name"] == stage

    def test_pacts_rating_transitions(
        self, notion_client, notion_db_ids, cleanup_notion_pages,
    ):
        """Verify PACTS Rating changes as scores are updated."""
        test_ts = int(time.time())

        deal = notion_client.pages.create(
            parent={"database_id": notion_db_ids["deals"]},
            properties={
                "Deal Name": {"title": [{"text": {"content": f"E2E PACTS {test_ts}"}}]},
                "Stage": {"select": {"name": "Discovery"}},
                "PACTS — Pain": {"number": 1},
                "PACTS — Authority": {"number": 1},
                "PACTS — Capacity": {"number": 1},
                "PACTS — Timeline": {"number": 1},
                "PACTS — Strategic Fit": {"number": 1},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        # Score = 5 → DISQUALIFY
        read = notion_client.pages.retrieve(page_id=deal["id"])
        rating = read["properties"]["PACTS Rating"]["formula"]
        if rating["type"] == "string":
            assert "DISQUALIFY" in rating["string"]

        # Upgrade to score = 12 → HOT
        notion_client.pages.update(
            page_id=deal["id"],
            properties={
                "PACTS — Pain": {"number": 3},
                "PACTS — Authority": {"number": 3},
                "PACTS — Capacity": {"number": 2},
                "PACTS — Timeline": {"number": 2},
                "PACTS — Strategic Fit": {"number": 2},
            },
        )
        read = notion_client.pages.retrieve(page_id=deal["id"])
        rating = read["properties"]["PACTS Rating"]["formula"]
        if rating["type"] == "string":
            assert "HOT" in rating["string"]
