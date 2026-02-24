"""Unit tests: validate Notion CRM schemas and configuration files.

These tests verify that the documentation and config files are internally
consistent — no API calls required. Session E should expand these.
"""

import os
import re
import pytest

pytestmark = [pytest.mark.unit, pytest.mark.notion]

# ---------------------------------------------------------------------------
# Expected schema definitions (source of truth from schemas.md)
# ---------------------------------------------------------------------------

COMPANIES_PROPERTIES = {
    "Name": "title",
    "Website": "url",
    "Industry": "select",
    "Size": "select",
    "Status": "select",
    "Notes": "rich_text",
}

CONTACTS_PROPERTIES = {
    "Name": "title",
    "Email": "email",
    "Phone": "phone_number",
    "LinkedIn": "url",
    "Company": "relation",
    "Status": "select",
    "Source": "select",
    "Owner": "people",
    "Last Interaction": "date",
    "Lemlist Campaign": "rich_text",
    "Tags": "multi_select",
    "Notes": "rich_text",
}

DEALS_PROPERTIES = {
    "Deal Name": "title",
    "Company": "relation",
    "Contact": "relation",
    "Stage": "select",
    "Value": "number",
    "Close Date": "date",
    "Owner": "people",
    "Priority": "select",
    "Account Tier": "select",
    "Source": "select",
    "Notes": "rich_text",
    "PACTS — Pain": "number",
    "PACTS — Authority": "number",
    "PACTS — Capacity": "number",
    "PACTS — Timeline": "number",
    "PACTS — Strategic Fit": "number",
    "PACTS Total": "formula",
    "PACTS Rating": "formula",
}

INTERACTIONS_PROPERTIES = {
    "Subject": "title",
    "Type": "select",
    "Date": "date",
    "Direction": "select",
    "Contact": "relation",
    "Deal": "relation",
    "Summary": "rich_text",
    "Priority": "select",
    "Action Type": "select",
    "Next Action": "rich_text",
    "Next Action Date": "date",
    "Sender": "email",
    "Gmail Thread ID": "rich_text",
    "Gmail Message ID": "rich_text",
}

COMPANY_STATUSES = {"Prospect", "Active", "Partner", "Churned"}
CONTACT_STATUSES = {"Lead", "Prospect", "Customer", "Partner", "Inactive"}
DEAL_STAGES = {"Discovery", "Proposal", "Negotiation", "Closed Won", "Closed Lost"}
INTERACTION_TYPES = {"Email", "Call", "Meeting", "LinkedIn", "Other"}
INTERACTION_DIRECTIONS = {"Inbound", "Outbound"}


# ---------------------------------------------------------------------------
# Schema file presence and structure
# ---------------------------------------------------------------------------

class TestSchemaFilePresence:
    def test_schemas_file_exists(self, notion_schemas_path):
        assert os.path.exists(notion_schemas_path), "notion-crm/schemas.md missing"

    def test_db_ids_file_exists(self, db_ids_path):
        assert os.path.exists(db_ids_path), "notion-crm/db-ids.md missing"

    def test_prompt_templates_file_exists(self, prompt_templates_path):
        assert os.path.exists(prompt_templates_path), "notion-crm/prompt-templates.md missing"


class TestSchemaCompleteness:
    """Verify schemas.md documents all expected properties for each DB."""

    def test_companies_properties_documented(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for prop_name in COMPANIES_PROPERTIES:
            assert prop_name in content, (
                f"Companies property '{prop_name}' not in schemas.md"
            )

    def test_contacts_properties_documented(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for prop_name in CONTACTS_PROPERTIES:
            assert prop_name in content, (
                f"Contacts property '{prop_name}' not in schemas.md"
            )

    def test_deals_properties_documented(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for prop_name in DEALS_PROPERTIES:
            assert prop_name in content, (
                f"Deals property '{prop_name}' not in schemas.md"
            )

    def test_interactions_properties_documented(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for prop_name in INTERACTIONS_PROPERTIES:
            assert prop_name in content, (
                f"Interactions property '{prop_name}' not in schemas.md"
            )


class TestDbIds:
    """Verify db-ids.md has all 4 DB IDs in valid UUID format."""

    UUID_PATTERN = re.compile(
        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
    )

    def test_four_db_ids_present(self, db_ids_path):
        content = open(db_ids_path).read()
        uuids = self.UUID_PATTERN.findall(content)
        # 4 DBs × at least 1 UUID each (some listed twice)
        assert len(set(uuids)) >= 4, (
            f"Expected ≥4 unique UUIDs in db-ids.md, found {len(set(uuids))}"
        )

    def test_companies_id_present(self, db_ids_path):
        content = open(db_ids_path).read()
        assert "090be07e-34f7-4c30-a16a-f4a737182fa7" in content

    def test_contacts_id_present(self, db_ids_path):
        content = open(db_ids_path).read()
        assert "1c2d577a-a980-46a5-8482-87505e8a8757" in content

    def test_deals_id_present(self, db_ids_path):
        content = open(db_ids_path).read()
        assert "219c802c-bf01-4d92-871b-dcf0127acc35" in content

    def test_interactions_id_present(self, db_ids_path):
        content = open(db_ids_path).read()
        assert "da15b9bb-df06-4e67-8dc0-8c35416f0ec3" in content


class TestSelectOptions:
    """Verify schemas.md documents expected select options."""

    def test_company_statuses(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for status in COMPANY_STATUSES:
            assert status in content, f"Company status '{status}' not documented"

    def test_contact_statuses(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for status in CONTACT_STATUSES:
            assert status in content, f"Contact status '{status}' not documented"

    def test_deal_stages(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for stage in DEAL_STAGES:
            assert stage in content, f"Deal stage '{stage}' not documented"

    def test_interaction_types(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for itype in INTERACTION_TYPES:
            assert itype in content, f"Interaction type '{itype}' not documented"


class TestPactsFramework:
    """Verify PACTS scoring is properly documented."""

    PACTS_DIMENSIONS = ["Pain", "Authority", "Capacity", "Timeline", "Strategic Fit"]

    def test_all_dimensions_present(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        for dim in self.PACTS_DIMENSIONS:
            assert dim in content, f"PACTS dimension '{dim}' not documented"

    def test_rating_formula_present(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        assert "PACTS Rating" in content
        assert "HOT" in content
        assert "WARM" in content
        assert "COOL" in content
        assert "DISQUALIFY" in content

    def test_score_range_documented(self, notion_schemas_path):
        content = open(notion_schemas_path).read()
        assert "1–3" in content or "1-3" in content, "PACTS 1-3 scale not documented"
        assert "5–15" in content or "5-15" in content, "PACTS total range not documented"
