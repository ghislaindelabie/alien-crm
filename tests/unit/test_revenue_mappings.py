"""Unit tests for revenue KPI computation logic."""

import sys
import os
from datetime import datetime

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from scripts.revenue_mappings import (
    ARR_TARGET_2026,
    ARR_TARGET_2027,
    STAGE_WEIGHTS,
    DealData,
    compute_kpis,
    format_eur,
    format_notion_callout,
    format_ratio,
    format_terminal_report,
    is_open,
    stage_weight,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_deal(
    name="Test Deal",
    stage="Discovery",
    deal_type="ARR",
    client_role="Content Owner",
    acv_2026=0,
    acv_2027=0,
    project_budget=0,
    tcv=0,
    value=0,
    pacts_rating="",
    created_at="2026-01-01T00:00:00Z",
    last_edited="2026-03-01T00:00:00Z",
):
    return DealData(
        name=name,
        stage=stage,
        deal_type=deal_type,
        client_role=client_role,
        acv_2026=acv_2026,
        acv_2027=acv_2027,
        project_budget=project_budget,
        tcv=tcv,
        value=value,
        pacts_rating=pacts_rating,
        created_at=created_at,
        last_edited=last_edited,
    )


NOW = datetime(2026, 3, 11)


# ---------------------------------------------------------------------------
# Stage weights
# ---------------------------------------------------------------------------


class TestStageWeights:
    def test_all_stages_defined(self):
        expected = {"Discovery", "Proposal", "Negotiation", "Closed Won", "Closed Lost"}
        assert set(STAGE_WEIGHTS.keys()) == expected

    def test_discovery_weight(self):
        assert stage_weight("Discovery") == 0.10

    def test_proposal_weight(self):
        assert stage_weight("Proposal") == 0.40

    def test_negotiation_weight(self):
        assert stage_weight("Negotiation") == 0.70

    def test_closed_won_weight(self):
        assert stage_weight("Closed Won") == 1.00

    def test_closed_lost_weight(self):
        assert stage_weight("Closed Lost") == 0.00

    def test_unknown_stage_returns_zero(self):
        assert stage_weight("Unknown") == 0.0

    def test_is_open(self):
        assert is_open("Discovery") is True
        assert is_open("Proposal") is True
        assert is_open("Negotiation") is True
        assert is_open("Closed Won") is False
        assert is_open("Closed Lost") is False


# ---------------------------------------------------------------------------
# ARR KPIs
# ---------------------------------------------------------------------------


class TestARRComputation:
    def test_closed_arr_sums_correctly(self):
        deals = [
            _make_deal(stage="Closed Won", acv_2026=50_000, acv_2027=80_000),
            _make_deal(stage="Closed Won", acv_2026=30_000, acv_2027=40_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2026_closed == 80_000
        assert report.arr_2027_closed == 120_000

    def test_pipeline_raw_excludes_closed(self):
        deals = [
            _make_deal(stage="Closed Won", acv_2026=50_000),
            _make_deal(stage="Discovery", acv_2026=100_000),
            _make_deal(stage="Closed Lost", acv_2026=200_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2026_pipeline_raw == 100_000

    def test_pipeline_weighted(self):
        deals = [
            _make_deal(stage="Discovery", acv_2026=100_000),  # 10%
            _make_deal(stage="Negotiation", acv_2026=100_000),  # 70%
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2026_pipeline_weighted == pytest.approx(80_000)

    def test_arr_2027(self):
        deals = [
            _make_deal(stage="Proposal", acv_2027=200_000),  # 40%
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2027_pipeline_raw == 200_000
        assert report.arr_2027_pipeline_weighted == pytest.approx(80_000)


# ---------------------------------------------------------------------------
# Project KPIs
# ---------------------------------------------------------------------------


class TestProjectComputation:
    def test_closed_project_revenue(self):
        deals = [
            _make_deal(stage="Closed Won", deal_type="Project", project_budget=25_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.project_revenue_closed == 25_000

    def test_project_pipeline_weighted(self):
        deals = [
            _make_deal(stage="Proposal", deal_type="Project", project_budget=50_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.project_pipeline_raw == 50_000
        assert report.project_pipeline_weighted == pytest.approx(20_000)

    def test_project_deals_dont_affect_arr(self):
        deals = [
            _make_deal(stage="Discovery", deal_type="Project", project_budget=100_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2026_pipeline_raw == 0
        assert report.arr_2027_pipeline_raw == 0


# ---------------------------------------------------------------------------
# Coverage KPIs
# ---------------------------------------------------------------------------


class TestCoverage:
    def test_raw_coverage_2026(self):
        deals = [
            _make_deal(stage="Discovery", acv_2026=600_000),
        ]
        report = compute_kpis(deals, now=NOW)
        # 600k / 200k = 3.0x
        assert report.raw_coverage_2026 == pytest.approx(3.0)

    def test_coverage_accounts_for_closed(self):
        deals = [
            _make_deal(stage="Closed Won", acv_2026=100_000),
            _make_deal(stage="Discovery", acv_2026=200_000),
        ]
        report = compute_kpis(deals, now=NOW)
        # remaining = 200k - 100k = 100k; pipeline = 200k; coverage = 2.0x
        assert report.raw_coverage_2026 == pytest.approx(2.0)

    def test_gap_to_target(self):
        deals = [
            _make_deal(stage="Closed Won", acv_2026=50_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.gap_to_target_2026 == 150_000
        assert report.gap_to_target_2027 == ARR_TARGET_2027

    def test_coverage_2027(self):
        deals = [
            _make_deal(stage="Negotiation", acv_2027=500_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.raw_coverage_2027 == pytest.approx(0.5)
        assert report.weighted_coverage_2027 == pytest.approx(0.35)


# ---------------------------------------------------------------------------
# Pipeline health
# ---------------------------------------------------------------------------


class TestPipelineHealth:
    def test_deals_by_stage(self):
        deals = [
            _make_deal(stage="Discovery"),
            _make_deal(stage="Discovery"),
            _make_deal(stage="Proposal"),
            _make_deal(stage="Closed Won"),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.deals_by_stage == {
            "Discovery": 2,
            "Proposal": 1,
            "Closed Won": 1,
        }

    def test_win_rate(self):
        deals = [
            _make_deal(stage="Closed Won"),
            _make_deal(stage="Closed Won"),
            _make_deal(stage="Closed Lost"),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.win_rate == pytest.approx(2 / 3)

    def test_win_rate_no_closed_deals(self):
        deals = [_make_deal(stage="Discovery")]
        report = compute_kpis(deals, now=NOW)
        assert report.win_rate == 0.0

    def test_open_deals_count(self):
        deals = [
            _make_deal(stage="Discovery"),
            _make_deal(stage="Closed Won"),
            _make_deal(stage="Closed Lost"),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.open_deals == 1
        assert report.total_deals == 3

    def test_stale_deal_detection(self):
        deals = [
            _make_deal(
                name="Fresh",
                stage="Discovery",
                last_edited="2026-03-10T00:00:00Z",
            ),
            _make_deal(
                name="Stale",
                stage="Discovery",
                last_edited="2026-01-01T00:00:00Z",
            ),
        ]
        report = compute_kpis(deals, now=NOW, stale_threshold_days=30)
        assert report.stale_deals == ["Stale"]

    def test_closed_deals_not_stale(self):
        deals = [
            _make_deal(
                stage="Closed Won",
                last_edited="2025-01-01T00:00:00Z",
            ),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.stale_deals == []

    def test_pacts_distribution(self):
        deals = [
            _make_deal(pacts_rating="🔴 HOT"),
            _make_deal(pacts_rating="🟡 WARM"),
            _make_deal(pacts_rating="🟡 WARM"),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.pacts_distribution == {"HOT": 1, "WARM": 2}

    def test_arr_by_client_role(self):
        deals = [
            _make_deal(client_role="Content Owner", acv_2026=50_000, acv_2027=80_000),
            _make_deal(client_role="AI Consumer", acv_2026=30_000, acv_2027=40_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_by_client_role["Content Owner"] == 130_000
        assert report.arr_by_client_role["AI Consumer"] == 70_000


# ---------------------------------------------------------------------------
# Empty / edge cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    def test_empty_deals(self):
        report = compute_kpis([], now=NOW)
        assert report.total_deals == 0
        assert report.arr_2026_closed == 0
        assert report.gap_to_target_2026 == ARR_TARGET_2026

    def test_mixed_deal_types(self):
        deals = [
            _make_deal(deal_type="ARR", stage="Closed Won", acv_2026=100_000),
            _make_deal(deal_type="Project", stage="Closed Won", project_budget=50_000),
        ]
        report = compute_kpis(deals, now=NOW)
        assert report.arr_2026_closed == 100_000
        assert report.project_revenue_closed == 50_000


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------


class TestFormatting:
    def test_format_eur_millions(self):
        assert format_eur(1_500_000) == "€1.5M"

    def test_format_eur_thousands(self):
        assert format_eur(200_000) == "€200k"

    def test_format_eur_small(self):
        assert format_eur(500) == "€500"

    def test_format_ratio(self):
        assert format_ratio(3.0) == "3.0×"
        assert format_ratio(0.5) == "0.5×"

    def test_terminal_report_contains_key_sections(self):
        deals = [
            _make_deal(stage="Closed Won", acv_2026=100_000, acv_2027=150_000),
            _make_deal(stage="Discovery", deal_type="Project", project_budget=25_000),
        ]
        report = compute_kpis(deals, now=NOW)
        text = format_terminal_report(report)
        assert "ARR 2026" in text
        assert "ARR 2027" in text
        assert "Projects" in text
        assert "Pipeline Health" in text
        assert "€100k" in text

    def test_notion_callout_format(self):
        report = compute_kpis([], now=NOW)
        text = format_notion_callout(report)
        assert "Last updated:" in text
        assert "ARR 2026" in text
        assert "ARR 2027" in text
