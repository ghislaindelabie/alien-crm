"""Unit tests for Folk CRM → Notion mapping logic."""

import pytest
import sys
import os

# Add project root to path so we can import scripts module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from scripts.folk_mappings import (
    COMPANY_STATUS_MAP,
    DEAL_STAGE_MAP,
    VALID_NOTION_COMPANY_STATUSES,
    VALID_NOTION_DEAL_STAGES,
    CompanyRecord,
    DealRecord,
    MergedCompany,
    MergedDeal,
    NoteRecord,
    attach_notes_to_companies,
    attach_notes_to_deals,
    dedup_companies,
    find_deal_only_companies,
    map_company_status,
    map_deal_stage,
    match_company_name,
    normalize_name,
    notes_to_blocks,
    prepare_deals,
    resolve_deal_companies,
    _split_text,
)


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


class TestNormalizeName:
    def test_basic(self):
        assert normalize_name("  Opscidia  ") == "opscidia"

    def test_mixed_case(self):
        assert normalize_name("Le Monde") == "le monde"

    def test_empty(self):
        assert normalize_name("") == ""

    def test_preserves_special_chars(self):
        assert normalize_name("Startin'blox") == "startin'blox"


# ---------------------------------------------------------------------------
# Status mapping
# ---------------------------------------------------------------------------


class TestCompanyStatusMapping:
    def test_all_folk_statuses_map_to_valid_notion_status(self):
        """Every value in the mapping produces a valid Notion status."""
        for folk_status, notion_status in COMPANY_STATUS_MAP.items():
            assert notion_status in VALID_NOTION_COMPANY_STATUSES, (
                f"Folk status {folk_status!r} maps to invalid {notion_status!r}"
            )

    def test_active_statuses(self):
        assert map_company_status("Fully on-boarded") == "Active"
        assert map_company_status("Close-won") == "Active"
        assert map_company_status("Deal closing") == "Active"

    def test_partner_status(self):
        assert map_company_status("Partnership closed - won") == "Partner"

    def test_prospect_statuses(self):
        assert map_company_status("Qualified") == "Prospect"
        assert map_company_status("Follow-up") == "Prospect"
        assert map_company_status("Lead") == "Prospect"
        assert map_company_status("VIP to hunt") == "Prospect"
        assert map_company_status("Proposal / scoping note") == "Prospect"
        assert map_company_status("On Hold") == "Prospect"
        assert map_company_status("") == "Prospect"

    def test_churned_statuses(self):
        assert map_company_status("Closed-lost") == "Churned"
        assert map_company_status("Closed-lost (no further followup)") == "Churned"
        assert map_company_status("Dormant / cold leads") == "Churned"

    def test_unknown_defaults_to_prospect(self):
        assert map_company_status("some random status") == "Prospect"

    def test_case_insensitive(self):
        assert map_company_status("FULLY ON-BOARDED") == "Active"
        assert map_company_status("lead") == "Prospect"


class TestDealStageMapping:
    def test_all_deal_statuses_map_to_valid_notion_stage(self):
        for folk_status, notion_stage in DEAL_STAGE_MAP.items():
            assert notion_stage in VALID_NOTION_DEAL_STAGES, (
                f"Folk deal status {folk_status!r} maps to invalid {notion_stage!r}"
            )

    def test_deal_closing(self):
        assert map_deal_stage("Deal closing") == "Negotiation"

    def test_opportunities(self):
        assert map_deal_stage("Opportunities") == "Discovery"

    def test_qualified(self):
        assert map_deal_stage("Qualified") == "Discovery"

    def test_follow_up(self):
        assert map_deal_stage("Follow-up") == "Proposal"

    def test_closed_statuses(self):
        assert map_deal_stage("Closed-lost") == "Closed Lost"
        assert map_deal_stage("Closed-won") == "Closed Won"

    def test_unknown_defaults_to_discovery(self):
        assert map_deal_stage("unknown") == "Discovery"


# ---------------------------------------------------------------------------
# Dedup
# ---------------------------------------------------------------------------


def _make_company(name, status="", source="ai-clients", website="", description=""):
    return CompanyRecord(
        name=name,
        folk_status=status,
        website=website,
        description=description,
        industry="",
        source_list=source,
    )


class TestDedupCompanies:
    def test_no_duplicates(self):
        records = [
            _make_company("Opscidia", source="ai-clients"),
            _make_company("Le Monde", source="data-partners"),
        ]
        result = dedup_companies(records)
        assert len(result) == 2

    def test_dedup_same_name_keeps_highest_priority(self):
        """AI Clients > Data Partners > AIRM Leads."""
        records = [
            _make_company("Opscidia", status="Lead", source="airm-leads"),
            _make_company("Opscidia", status="Fully on-boarded", source="ai-clients"),
        ]
        result = dedup_companies(records)
        assert len(result) == 1
        assert result[0].name == "Opscidia"
        assert result[0].notion_status == "Active"  # From ai-clients "Fully on-boarded"
        assert result[0].source_list == "ai-clients"

    def test_dedup_case_insensitive(self):
        records = [
            _make_company("le monde", source="airm-leads"),
            _make_company("Le Monde", source="data-partners"),
        ]
        result = dedup_companies(records)
        assert len(result) == 1
        # Keeps name from higher-priority source (data-partners)
        assert result[0].name == "Le Monde"

    def test_dedup_three_lists(self):
        records = [
            _make_company("Asteria", source="airm-leads", status="Qualified"),
            _make_company("Asteria", source="ai-clients", status="Follow-up"),
            _make_company("Asteria", source="data-partners", status="Lead"),
        ]
        result = dedup_companies(records)
        assert len(result) == 1
        assert result[0].source_list == "ai-clients"

    def test_result_sorted_alphabetically(self):
        records = [
            _make_company("Zebra", source="ai-clients"),
            _make_company("Alpha", source="ai-clients"),
            _make_company("Middle", source="ai-clients"),
        ]
        result = dedup_companies(records)
        names = [c.name for c in result]
        assert names == ["Alpha", "Middle", "Zebra"]

    def test_preserves_website_from_winner(self):
        records = [
            _make_company("Foo", source="airm-leads", website="airm.com"),
            _make_company("Foo", source="data-partners", website="dp.com"),
        ]
        result = dedup_companies(records)
        assert result[0].website == "dp.com"  # data-partners wins


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------


class TestAttachNotes:
    def test_notes_attached_by_name(self):
        companies = [
            MergedCompany("Opscidia", "Active", "", "", "", "ai-clients"),
            MergedCompany("Le Monde", "Prospect", "", "", "", "data-partners"),
        ]
        notes = [
            NoteRecord("Opscidia", "Note 1", "Author", "2026-01-01T00:00:00Z"),
            NoteRecord("Le Monde", "Note 2", "Author", "2026-01-02T00:00:00Z"),
            NoteRecord("Unknown Co", "Note 3", "Author", "2026-01-03T00:00:00Z"),
        ]
        attach_notes_to_companies(companies, notes)
        assert len(companies[0].notes) == 1
        assert companies[0].notes[0].content == "Note 1"
        assert len(companies[1].notes) == 1

    def test_notes_sorted_chronologically(self):
        companies = [MergedCompany("Opscidia", "Active", "", "", "", "ai-clients")]
        notes = [
            NoteRecord("Opscidia", "Later", "A", "2026-02-01T00:00:00Z"),
            NoteRecord("Opscidia", "Earlier", "A", "2026-01-01T00:00:00Z"),
        ]
        attach_notes_to_companies(companies, notes)
        assert companies[0].notes[0].content == "Earlier"
        assert companies[0].notes[1].content == "Later"

    def test_case_insensitive_matching(self):
        companies = [MergedCompany("Le Monde", "Prospect", "", "", "", "dp")]
        notes = [NoteRecord("le monde", "Note", "A", "2026-01-01T00:00:00Z")]
        attach_notes_to_companies(companies, notes)
        assert len(companies[0].notes) == 1


# ---------------------------------------------------------------------------
# Company name matching for deals
# ---------------------------------------------------------------------------


class TestMatchCompanyName:
    def setup_method(self):
        self.known = {
            "cms": "CMS",
            "legal data space": "Legal Data Space",
            "opscidia": "Opscidia",
            "techniques de l'ingénieur": "Techniques de l'Ingénieur",
        }

    def test_exact_match(self):
        assert match_company_name("Opscidia", self.known) == "Opscidia"

    def test_containment_deal_contains_company(self):
        # "CMS Francis Lefebvre Avocats" contains "cms"
        assert match_company_name("CMS Francis Lefebvre Avocats", self.known) == "CMS"

    def test_containment_company_contains_deal(self):
        # "Legal Data Space" contains "legal data"
        assert match_company_name("Legal Data", self.known) == "Legal Data Space"

    def test_no_match(self):
        assert match_company_name("Totally Unknown", self.known) is None

    def test_empty_string(self):
        assert match_company_name("", self.known) is None

    def test_case_insensitive(self):
        assert match_company_name("OPSCIDIA", self.known) == "Opscidia"


# ---------------------------------------------------------------------------
# Deal preparation
# ---------------------------------------------------------------------------


class TestPreparDeals:
    def test_resolves_known_companies(self):
        records = [
            DealRecord("Deal 1", ["Opscidia"], "Deal closing", "projects"),
        ]
        known = {"opscidia": "Opscidia"}
        deals, unresolved = prepare_deals(records, known)
        assert len(deals) == 1
        assert deals[0].company_names == ["Opscidia"]
        assert deals[0].notion_stage == "Negotiation"
        assert unresolved == []

    def test_tracks_unresolved(self):
        records = [
            DealRecord("Deal 1", ["Unknown Corp"], "Opportunities", "projects"),
        ]
        deals, unresolved = prepare_deals(records, {})
        assert len(deals) == 1
        assert "Unknown Corp" in unresolved

    def test_multiple_companies_per_deal(self):
        records = [
            DealRecord("Big Deal", ["Opscidia", "Unknown"], "Follow-up", "projects"),
        ]
        known = {"opscidia": "Opscidia"}
        deals, unresolved = prepare_deals(records, known)
        assert deals[0].company_names == ["Opscidia", "Unknown"]
        assert unresolved == ["Unknown"]


# ---------------------------------------------------------------------------
# Deal-only companies
# ---------------------------------------------------------------------------


class TestFindDealOnlyCompanies:
    def test_finds_missing_companies(self):
        known = {"opscidia": "Opscidia"}
        deals = [
            MergedDeal("Deal", ["Opscidia", "New Corp"], "Discovery", "projects"),
        ]
        extras = find_deal_only_companies(deals, known)
        assert len(extras) == 1
        assert extras[0].name == "New Corp"
        assert extras[0].notion_status == "Prospect"

    def test_no_duplicates_in_extras(self):
        known = {}
        deals = [
            MergedDeal("Deal 1", ["New Corp"], "Discovery", "p"),
            MergedDeal("Deal 2", ["New Corp"], "Discovery", "p"),
        ]
        extras = find_deal_only_companies(deals, known)
        assert len(extras) == 1


# ---------------------------------------------------------------------------
# Notion blocks
# ---------------------------------------------------------------------------


class TestNotesToBlocks:
    def test_basic_note(self):
        notes = [NoteRecord("Co", "Hello world", "Alice", "2026-01-15T10:00:00Z")]
        blocks = notes_to_blocks(notes)
        assert len(blocks) == 2  # heading + paragraph
        assert blocks[0]["type"] == "heading_3"
        assert "Alice — 2026-01-15" in blocks[0]["heading_3"]["rich_text"][0]["text"]["content"]
        assert blocks[1]["type"] == "paragraph"
        assert blocks[1]["paragraph"]["rich_text"][0]["text"]["content"] == "Hello world"

    def test_long_note_split(self):
        long_text = "A" * 3000
        notes = [NoteRecord("Co", long_text, "Alice", "2026-01-01T00:00:00Z")]
        blocks = notes_to_blocks(notes)
        # heading + 2 paragraphs (split at 2000)
        paragraphs = [b for b in blocks if b["type"] == "paragraph"]
        assert len(paragraphs) == 2
        total_len = sum(
            len(b["paragraph"]["rich_text"][0]["text"]["content"]) for b in paragraphs
        )
        assert total_len == 3000

    def test_empty_notes(self):
        assert notes_to_blocks([]) == []

    def test_missing_author_and_date(self):
        notes = [NoteRecord("Co", "Content", "", "")]
        blocks = notes_to_blocks(notes)
        header = blocks[0]["heading_3"]["rich_text"][0]["text"]["content"]
        assert "Unknown — unknown date" == header


class TestSplitText:
    def test_short_text(self):
        assert _split_text("hello", 2000) == ["hello"]

    def test_splits_at_newline(self):
        text = "A" * 1500 + "\n" + "B" * 1500
        chunks = _split_text(text, 2000)
        assert len(chunks) == 2
        assert chunks[0] == "A" * 1500

    def test_splits_at_space(self):
        text = "word " * 500  # 2500 chars
        chunks = _split_text(text, 2000)
        assert len(chunks) == 2
        assert all(len(c) <= 2000 for c in chunks)

    def test_hard_split_no_separator(self):
        text = "A" * 3000
        chunks = _split_text(text, 2000)
        assert len(chunks) == 2
        assert len(chunks[0]) == 2000
        assert len(chunks[1]) == 1000
