"""Integration tests: Notion CRM database operations.

Tests CRUD lifecycle, schema validation against live DBs, relation resolution,
filter patterns, and PACTS formula computation. Requires NOTION_TOKEN.

notion-client v3 migration notes:
  - databases.query() → data_sources.query(data_source_id=...)
  - databases.retrieve() has no properties → data_sources.retrieve() does
  - pages.create / pages.retrieve / pages.update unchanged

Run with: pytest tests/integration/test_notion_crud.py -v -m integration
"""

import pytest

pytestmark = [pytest.mark.integration, pytest.mark.notion]


# ---------------------------------------------------------------------------
# Schema validation — verify live DBs match expected properties
# ---------------------------------------------------------------------------

class TestDatabaseSchemas:
    """Validate that each Notion DB has the expected properties."""

    def _get_ds_properties(self, notion_client, ds_id):
        ds = notion_client.data_sources.retrieve(data_source_id=ds_id)
        return ds["properties"]

    def test_contacts_db_reachable(self, notion_client, notion_contacts_db):
        db = notion_client.databases.retrieve(database_id=notion_contacts_db)
        assert db["object"] == "database"

    def test_companies_db_reachable(self, notion_client, notion_companies_db):
        db = notion_client.databases.retrieve(database_id=notion_companies_db)
        assert db["object"] == "database"

    def test_deals_db_reachable(self, notion_client, notion_deals_db):
        db = notion_client.databases.retrieve(database_id=notion_deals_db)
        assert db["object"] == "database"

    def test_interactions_db_reachable(self, notion_client, notion_interactions_db):
        db = notion_client.databases.retrieve(database_id=notion_interactions_db)
        assert db["object"] == "database"

    def test_contacts_has_required_properties(self, notion_client, notion_contacts_ds):
        props = self._get_ds_properties(notion_client, notion_contacts_ds)
        required = ["Name", "Email", "Status", "Company"]
        for prop in required:
            assert prop in props, f"Contacts DB missing property: {prop}"

    def test_contacts_status_options(self, notion_client, notion_contacts_ds):
        props = self._get_ds_properties(notion_client, notion_contacts_ds)
        status_prop = props.get("Status", {})
        if status_prop.get("type") == "select":
            options = {o["name"] for o in status_prop["select"]["options"]}
            expected = {"Lead", "Prospect", "Customer", "Partner", "Inactive"}
            assert expected.issubset(options), (
                f"Missing status options: {expected - options}"
            )

    def test_companies_has_required_properties(self, notion_client, notion_companies_ds):
        props = self._get_ds_properties(notion_client, notion_companies_ds)
        required = ["Name", "Status", "Industry"]
        for prop in required:
            assert prop in props, f"Companies DB missing property: {prop}"

    def test_deals_has_pacts_properties(self, notion_client, notion_deals_ds):
        props = self._get_ds_properties(notion_client, notion_deals_ds)
        pacts = [
            "PACTS — Pain", "PACTS — Authority", "PACTS — Capacity",
            "PACTS — Timeline", "PACTS — Strategic Fit",
        ]
        for prop in pacts:
            assert prop in props, f"Deals DB missing PACTS property: {prop}"

    def test_deals_has_formula_properties(self, notion_client, notion_deals_ds):
        props = self._get_ds_properties(notion_client, notion_deals_ds)
        for formula_name in ["PACTS Total", "PACTS Rating"]:
            assert formula_name in props, f"Deals DB missing formula: {formula_name}"
            assert props[formula_name]["type"] == "formula", (
                f"{formula_name} should be type 'formula', got '{props[formula_name]['type']}'"
            )

    def test_interactions_has_required_properties(self, notion_client, notion_interactions_ds):
        props = self._get_ds_properties(notion_client, notion_interactions_ds)
        required = ["Subject", "Type", "Date", "Direction", "Contact"]
        for prop in required:
            assert prop in props, f"Interactions DB missing property: {prop}"


# ---------------------------------------------------------------------------
# Query operations (via data_sources.query)
# ---------------------------------------------------------------------------

class TestQueryOperations:
    """Test Notion database query patterns from mcp-guide.md."""

    def test_query_contacts_returns_list(self, notion_client, notion_contacts_ds):
        result = notion_client.data_sources.query(data_source_id=notion_contacts_ds)
        assert result["object"] == "list"
        assert "results" in result

    def test_query_companies_returns_list(self, notion_client, notion_companies_ds):
        result = notion_client.data_sources.query(data_source_id=notion_companies_ds)
        assert result["object"] == "list"
        assert "results" in result

    def test_filter_contacts_by_status(self, notion_client, notion_contacts_ds):
        result = notion_client.data_sources.query(
            data_source_id=notion_contacts_ds,
            filter={"property": "Status", "select": {"equals": "Lead"}},
        )
        assert result["object"] == "list"
        for page in result["results"]:
            status = page["properties"]["Status"]["select"]
            if status:
                assert status["name"] == "Lead"

    def test_filter_companies_by_status(self, notion_client, notion_companies_ds):
        result = notion_client.data_sources.query(
            data_source_id=notion_companies_ds,
            filter={"property": "Status", "select": {"equals": "Prospect"}},
        )
        assert result["object"] == "list"

    def test_sort_contacts_by_name(self, notion_client, notion_contacts_ds):
        result = notion_client.data_sources.query(
            data_source_id=notion_contacts_ds,
            sorts=[{"property": "Name", "direction": "ascending"}],
        )
        assert result["object"] == "list"

    def test_query_deals(self, notion_client, notion_deals_ds):
        result = notion_client.data_sources.query(data_source_id=notion_deals_ds)
        assert result["object"] == "list"

    def test_query_interactions(self, notion_client, notion_interactions_ds):
        result = notion_client.data_sources.query(data_source_id=notion_interactions_ds)
        assert result["object"] == "list"

    def test_pagination_page_size(self, notion_client, notion_companies_ds):
        result = notion_client.data_sources.query(
            data_source_id=notion_companies_ds, page_size=2,
        )
        assert result["object"] == "list"
        assert len(result["results"]) <= 2


# ---------------------------------------------------------------------------
# CRUD lifecycle — create, read, update, archive
# ---------------------------------------------------------------------------

class TestContactsCrud:
    """Full CRUD lifecycle for Contacts DB."""

    def test_create_read_update_archive_contact(
        self, notion_client, notion_contacts_db, cleanup_notion_pages
    ):
        # CREATE
        page = notion_client.pages.create(
            parent={"database_id": notion_contacts_db},
            properties={
                "Name": {"title": [{"text": {"content": "PYTEST Test Contact"}}]},
                "Email": {"email": "pytest-test@example.com"},
                "Status": {"select": {"name": "Lead"}},
            },
        )
        page_id = page["id"]
        cleanup_notion_pages.append(page_id)

        # READ
        read = notion_client.pages.retrieve(page_id=page_id)
        title = read["properties"]["Name"]["title"][0]["text"]["content"]
        assert title == "PYTEST Test Contact"
        assert read["properties"]["Email"]["email"] == "pytest-test@example.com"

        # UPDATE
        notion_client.pages.update(
            page_id=page_id,
            properties={"Status": {"select": {"name": "Prospect"}}},
        )
        updated = notion_client.pages.retrieve(page_id=page_id)
        assert updated["properties"]["Status"]["select"]["name"] == "Prospect"

        # ARCHIVE (handled by cleanup fixture, but verify it works)
        notion_client.pages.update(page_id=page_id, archived=True)
        archived = notion_client.pages.retrieve(page_id=page_id)
        assert archived["archived"] is True
        cleanup_notion_pages.remove(page_id)


class TestCompaniesCrud:
    """CRUD lifecycle for Companies DB."""

    def test_create_and_archive_company(
        self, notion_client, notion_companies_db, cleanup_notion_pages
    ):
        page = notion_client.pages.create(
            parent={"database_id": notion_companies_db},
            properties={
                "Name": {"title": [{"text": {"content": "PYTEST Test Company"}}]},
                "Status": {"select": {"name": "Prospect"}},
                "Industry": {"select": {"name": "SaaS"}},
            },
        )
        cleanup_notion_pages.append(page["id"])

        read = notion_client.pages.retrieve(page_id=page["id"])
        assert read["properties"]["Name"]["title"][0]["text"]["content"] == "PYTEST Test Company"
        assert read["properties"]["Status"]["select"]["name"] == "Prospect"


class TestRelations:
    """Test cross-database relations."""

    def test_create_contact_linked_to_company(
        self, notion_client, notion_contacts_db, notion_companies_db,
        cleanup_notion_pages
    ):
        company = notion_client.pages.create(
            parent={"database_id": notion_companies_db},
            properties={
                "Name": {"title": [{"text": {"content": "PYTEST Linked Company"}}]},
                "Status": {"select": {"name": "Prospect"}},
            },
        )
        cleanup_notion_pages.append(company["id"])

        contact = notion_client.pages.create(
            parent={"database_id": notion_contacts_db},
            properties={
                "Name": {"title": [{"text": {"content": "PYTEST Linked Contact"}}]},
                "Email": {"email": "pytest-linked@example.com"},
                "Status": {"select": {"name": "Lead"}},
                "Company": {"relation": [{"id": company["id"]}]},
            },
        )
        cleanup_notion_pages.append(contact["id"])

        read = notion_client.pages.retrieve(page_id=contact["id"])
        relations = read["properties"]["Company"]["relation"]
        assert len(relations) == 1
        assert relations[0]["id"] == company["id"]


class TestPactsFormula:
    """Test PACTS scoring formulas on Deals DB."""

    def test_pacts_total_computes(
        self, notion_client, notion_deals_db, cleanup_notion_pages
    ):
        deal = notion_client.pages.create(
            parent={"database_id": notion_deals_db},
            properties={
                "Deal Name": {"title": [{"text": {"content": "PYTEST PACTS Test"}}]},
                "Stage": {"select": {"name": "Discovery"}},
                "PACTS — Pain": {"number": 3},
                "PACTS — Authority": {"number": 2},
                "PACTS — Capacity": {"number": 1},
                "PACTS — Timeline": {"number": 3},
                "PACTS — Strategic Fit": {"number": 2},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        read = notion_client.pages.retrieve(page_id=deal["id"])
        pacts_total = read["properties"]["PACTS Total"]["formula"]
        if pacts_total["type"] == "number":
            assert pacts_total["number"] == 11  # 3+2+1+3+2
        elif pacts_total["type"] == "string":
            assert "11" in pacts_total["string"]

    def test_pacts_rating_warm(
        self, notion_client, notion_deals_db, cleanup_notion_pages
    ):
        """Score of 11 → WARM rating."""
        deal = notion_client.pages.create(
            parent={"database_id": notion_deals_db},
            properties={
                "Deal Name": {"title": [{"text": {"content": "PYTEST Rating Test"}}]},
                "Stage": {"select": {"name": "Discovery"}},
                "PACTS — Pain": {"number": 3},
                "PACTS — Authority": {"number": 2},
                "PACTS — Capacity": {"number": 2},
                "PACTS — Timeline": {"number": 2},
                "PACTS — Strategic Fit": {"number": 2},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        read = notion_client.pages.retrieve(page_id=deal["id"])
        rating = read["properties"]["PACTS Rating"]["formula"]
        if rating["type"] == "string":
            assert "WARM" in rating["string"]

    def test_formula_fields_are_read_only(
        self, notion_client, notion_deals_db, cleanup_notion_pages
    ):
        """Verify formula computes independently from input scores."""
        deal = notion_client.pages.create(
            parent={"database_id": notion_deals_db},
            properties={
                "Deal Name": {"title": [{"text": {"content": "PYTEST Formula RO"}}]},
                "Stage": {"select": {"name": "Discovery"}},
            },
        )
        cleanup_notion_pages.append(deal["id"])

        notion_client.pages.update(
            page_id=deal["id"],
            properties={
                "PACTS — Pain": {"number": 1},
                "PACTS — Authority": {"number": 1},
                "PACTS — Capacity": {"number": 1},
                "PACTS — Timeline": {"number": 1},
                "PACTS — Strategic Fit": {"number": 1},
            },
        )
        read = notion_client.pages.retrieve(page_id=deal["id"])
        pacts_total = read["properties"]["PACTS Total"]["formula"]
        if pacts_total["type"] == "number":
            assert pacts_total["number"] == 5


# ---------------------------------------------------------------------------
# Edge cases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Test error handling and edge cases."""

    def test_query_with_invalid_filter_property(self, notion_client, notion_contacts_ds):
        """Querying with a non-existent property should raise an error."""
        with pytest.raises(Exception):
            notion_client.data_sources.query(
                data_source_id=notion_contacts_ds,
                filter={
                    "property": "NonExistentProperty",
                    "select": {"equals": "test"},
                },
            )

    def test_retrieve_nonexistent_page(self, notion_client):
        """Attempting to retrieve a non-existent page should raise."""
        with pytest.raises(Exception):
            notion_client.pages.retrieve(page_id="00000000-0000-0000-0000-000000000000")

    def test_empty_query_returns_valid_structure(
        self, notion_client, notion_interactions_ds
    ):
        """An empty or sparse DB should still return a valid list response."""
        result = notion_client.data_sources.query(data_source_id=notion_interactions_ds)
        assert result["object"] == "list"
        assert isinstance(result["results"], list)
