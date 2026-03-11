"""Pure logic for revenue KPI computation.

No I/O — only data transformation and aggregation.
"""

from dataclasses import dataclass
from datetime import datetime

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

STAGE_WEIGHTS: dict[str, float] = {
    "Discovery": 0.10,
    "Proposal": 0.40,
    "Negotiation": 0.70,
    "Closed Won": 1.00,
    "Closed Lost": 0.00,
}

ARR_TARGET_2026 = 200_000  # €
ARR_TARGET_2027 = 1_000_000  # €

VALID_DEAL_TYPES = {"Project", "ARR"}
VALID_CLIENT_ROLES = {"Content Owner", "AI Consumer", "Both"}


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class DealData:
    """A deal record extracted from Notion for KPI computation."""

    name: str
    stage: str
    deal_type: str  # Project or ARR
    client_role: str  # Content Owner, AI Consumer, Both
    acv_2026: float
    acv_2027: float
    project_budget: float
    tcv: float
    value: float
    pacts_rating: str  # HOT, WARM, COOL, DISQUALIFY, or empty
    created_at: str  # ISO date
    last_edited: str  # ISO date


@dataclass
class KPIReport:
    """Computed KPIs for the dashboard."""

    # Revenue - ARR
    arr_2026_closed: float
    arr_2026_pipeline_raw: float
    arr_2026_pipeline_weighted: float
    arr_2027_closed: float
    arr_2027_pipeline_raw: float
    arr_2027_pipeline_weighted: float

    # Revenue - Projects
    project_revenue_closed: float
    project_pipeline_raw: float
    project_pipeline_weighted: float

    # Coverage
    raw_coverage_2026: float  # ratio
    weighted_coverage_2026: float  # ratio
    raw_coverage_2027: float
    weighted_coverage_2027: float
    gap_to_target_2026: float  # €
    gap_to_target_2027: float  # €

    # Pipeline health
    deals_by_stage: dict[str, int]
    revenue_by_stage: dict[str, float]  # total value per stage
    arr_by_client_role: dict[str, float]  # ACV 2026+2027 by role
    stale_deals: list[str]  # names of stale deals
    pacts_distribution: dict[str, int]  # rating → count
    total_deals: int
    open_deals: int
    win_rate: float  # 0-1

    # Metadata
    timestamp: str


# ---------------------------------------------------------------------------
# Computation
# ---------------------------------------------------------------------------


def stage_weight(stage: str) -> float:
    """Get the pipeline weight for a deal stage."""
    return STAGE_WEIGHTS.get(stage, 0.0)


def is_open(stage: str) -> bool:
    """Check if a deal stage is open (not closed)."""
    return stage not in ("Closed Won", "Closed Lost")


def compute_kpis(
    deals: list[DealData],
    now: datetime | None = None,
    stale_threshold_days: int = 30,
) -> KPIReport:
    """Compute all KPIs from a list of deals."""
    if now is None:
        now = datetime.now()

    # ARR aggregates
    arr_2026_closed = 0.0
    arr_2026_pipeline_raw = 0.0
    arr_2026_pipeline_weighted = 0.0
    arr_2027_closed = 0.0
    arr_2027_pipeline_raw = 0.0
    arr_2027_pipeline_weighted = 0.0

    # Project aggregates
    project_revenue_closed = 0.0
    project_pipeline_raw = 0.0
    project_pipeline_weighted = 0.0

    # Pipeline health
    deals_by_stage: dict[str, int] = {}
    revenue_by_stage: dict[str, float] = {}
    arr_by_client_role: dict[str, float] = {}
    stale_deals: list[str] = []
    pacts_distribution: dict[str, int] = {}
    closed_won = 0
    closed_lost = 0

    for deal in deals:
        weight = stage_weight(deal.stage)

        # Stage counts
        deals_by_stage[deal.stage] = deals_by_stage.get(deal.stage, 0) + 1

        # Win/loss tracking
        if deal.stage == "Closed Won":
            closed_won += 1
        elif deal.stage == "Closed Lost":
            closed_lost += 1

        # PACTS
        if deal.pacts_rating:
            # Strip emoji prefix if present (e.g., "🔴 HOT" → "HOT")
            rating = deal.pacts_rating.split()[-1] if deal.pacts_rating else ""
            if rating:
                pacts_distribution[rating] = pacts_distribution.get(rating, 0) + 1

        # Revenue by stage (use the most relevant value)
        deal_value = _deal_headline_value(deal)
        revenue_by_stage[deal.stage] = revenue_by_stage.get(deal.stage, 0) + deal_value

        # ARR deals
        if deal.deal_type == "ARR":
            # ACV by client role
            role_acv = deal.acv_2026 + deal.acv_2027
            if deal.client_role:
                arr_by_client_role[deal.client_role] = (
                    arr_by_client_role.get(deal.client_role, 0) + role_acv
                )

            if deal.stage == "Closed Won":
                arr_2026_closed += deal.acv_2026
                arr_2027_closed += deal.acv_2027
            elif is_open(deal.stage):
                arr_2026_pipeline_raw += deal.acv_2026
                arr_2026_pipeline_weighted += deal.acv_2026 * weight
                arr_2027_pipeline_raw += deal.acv_2027
                arr_2027_pipeline_weighted += deal.acv_2027 * weight

        # Project deals
        elif deal.deal_type == "Project":
            if deal.stage == "Closed Won":
                project_revenue_closed += deal.project_budget
            elif is_open(deal.stage):
                project_pipeline_raw += deal.project_budget
                project_pipeline_weighted += deal.project_budget * weight

        # Stale deal detection
        if is_open(deal.stage) and deal.last_edited:
            try:
                last_edit = datetime.fromisoformat(
                    deal.last_edited.replace("Z", "+00:00")
                )
                days_since = (now - last_edit.replace(tzinfo=None)).days
                if days_since > stale_threshold_days:
                    stale_deals.append(deal.name)
            except (ValueError, TypeError):
                pass

    # Coverage ratios
    remaining_2026 = max(ARR_TARGET_2026 - arr_2026_closed, 1)
    remaining_2027 = max(ARR_TARGET_2027 - arr_2027_closed, 1)

    raw_coverage_2026 = arr_2026_pipeline_raw / remaining_2026
    weighted_coverage_2026 = arr_2026_pipeline_weighted / remaining_2026
    raw_coverage_2027 = arr_2027_pipeline_raw / remaining_2027
    weighted_coverage_2027 = arr_2027_pipeline_weighted / remaining_2027

    # Win rate
    total_closed = closed_won + closed_lost
    win_rate = closed_won / total_closed if total_closed > 0 else 0.0

    return KPIReport(
        arr_2026_closed=arr_2026_closed,
        arr_2026_pipeline_raw=arr_2026_pipeline_raw,
        arr_2026_pipeline_weighted=arr_2026_pipeline_weighted,
        arr_2027_closed=arr_2027_closed,
        arr_2027_pipeline_raw=arr_2027_pipeline_raw,
        arr_2027_pipeline_weighted=arr_2027_pipeline_weighted,
        project_revenue_closed=project_revenue_closed,
        project_pipeline_raw=project_pipeline_raw,
        project_pipeline_weighted=project_pipeline_weighted,
        raw_coverage_2026=raw_coverage_2026,
        weighted_coverage_2026=weighted_coverage_2026,
        raw_coverage_2027=raw_coverage_2027,
        weighted_coverage_2027=weighted_coverage_2027,
        gap_to_target_2026=ARR_TARGET_2026 - arr_2026_closed,
        gap_to_target_2027=ARR_TARGET_2027 - arr_2027_closed,
        deals_by_stage=deals_by_stage,
        revenue_by_stage=revenue_by_stage,
        arr_by_client_role=arr_by_client_role,
        stale_deals=stale_deals,
        pacts_distribution=pacts_distribution,
        total_deals=len(deals),
        open_deals=sum(1 for d in deals if is_open(d.stage)),
        win_rate=win_rate,
        timestamp=now.strftime("%Y-%m-%d %H:%M"),
    )


def _deal_headline_value(deal: DealData) -> float:
    """Get the most relevant single value for a deal."""
    if deal.value:
        return deal.value
    if deal.deal_type == "ARR":
        return max(deal.acv_2026, deal.acv_2027)
    if deal.deal_type == "Project":
        return deal.project_budget
    return 0.0


# ---------------------------------------------------------------------------
# Formatting
# ---------------------------------------------------------------------------


def format_eur(amount: float) -> str:
    """Format a number as EUR currency."""
    if amount >= 1_000_000:
        return f"€{amount / 1_000_000:.1f}M"
    if amount >= 1_000:
        return f"€{amount / 1_000:.0f}k"
    return f"€{amount:.0f}"


def format_ratio(ratio: float) -> str:
    """Format a coverage ratio."""
    return f"{ratio:.1f}×"


def format_pct(ratio: float) -> str:
    """Format a ratio as percentage."""
    return f"{ratio * 100:.0f}%"


def format_terminal_report(report: KPIReport) -> str:
    """Format a KPI report for terminal output."""
    lines = []
    lines.append("=" * 60)
    lines.append("REVENUE DASHBOARD")
    lines.append(f"Generated: {report.timestamp}")
    lines.append("=" * 60)

    # ARR 2026
    lines.append("")
    lines.append("--- ARR 2026 (target: €200k) ---")
    lines.append(f"  Closed:              {format_eur(report.arr_2026_closed)}")
    lines.append(f"  Pipeline (raw):      {format_eur(report.arr_2026_pipeline_raw)}")
    lines.append(f"  Pipeline (weighted): {format_eur(report.arr_2026_pipeline_weighted)}")
    lines.append(f"  Gap to target:       {format_eur(report.gap_to_target_2026)}")
    lines.append(f"  Raw coverage:        {format_ratio(report.raw_coverage_2026)}")
    lines.append(f"  Weighted coverage:   {format_ratio(report.weighted_coverage_2026)}")

    # ARR 2027
    lines.append("")
    lines.append("--- ARR 2027 (target: €1M) ---")
    lines.append(f"  Closed:              {format_eur(report.arr_2027_closed)}")
    lines.append(f"  Pipeline (raw):      {format_eur(report.arr_2027_pipeline_raw)}")
    lines.append(f"  Pipeline (weighted): {format_eur(report.arr_2027_pipeline_weighted)}")
    lines.append(f"  Gap to target:       {format_eur(report.gap_to_target_2027)}")
    lines.append(f"  Raw coverage:        {format_ratio(report.raw_coverage_2027)}")
    lines.append(f"  Weighted coverage:   {format_ratio(report.weighted_coverage_2027)}")

    # Projects
    lines.append("")
    lines.append("--- Projects ---")
    lines.append(f"  Closed revenue:      {format_eur(report.project_revenue_closed)}")
    lines.append(f"  Pipeline (raw):      {format_eur(report.project_pipeline_raw)}")
    lines.append(f"  Pipeline (weighted): {format_eur(report.project_pipeline_weighted)}")

    # Pipeline health
    lines.append("")
    lines.append("--- Pipeline Health ---")
    lines.append(f"  Total deals:   {report.total_deals}")
    lines.append(f"  Open deals:    {report.open_deals}")
    lines.append(f"  Win rate:      {format_pct(report.win_rate)}")

    if report.deals_by_stage:
        lines.append("  Deals by stage:")
        for stage in ["Discovery", "Proposal", "Negotiation", "Closed Won", "Closed Lost"]:
            count = report.deals_by_stage.get(stage, 0)
            rev = report.revenue_by_stage.get(stage, 0)
            if count > 0:
                lines.append(f"    {stage:15s}  {count:2d} deals  {format_eur(rev):>8s}")

    if report.arr_by_client_role:
        lines.append("  ARR by client role:")
        for role, amount in sorted(report.arr_by_client_role.items()):
            lines.append(f"    {role:15s}  {format_eur(amount)}")

    if report.pacts_distribution:
        lines.append("  PACTS distribution:")
        for rating in ["HOT", "WARM", "COOL", "DISQUALIFY"]:
            count = report.pacts_distribution.get(rating, 0)
            if count > 0:
                lines.append(f"    {rating:12s}  {count}")

    if report.stale_deals:
        lines.append(f"  Stale deals (>{30} days):")
        for name in report.stale_deals:
            lines.append(f"    - {name}")

    lines.append("")
    lines.append("=" * 60)
    return "\n".join(lines)


def format_notion_callout(report: KPIReport) -> str:
    """Format KPIs as text for the Notion dashboard callout block."""
    lines = []
    lines.append(f"Last updated: {report.timestamp}")
    lines.append("")

    # ARR summary table
    lines.append("ARR 2026 (target €200k)")
    lines.append(f"  Closed: {format_eur(report.arr_2026_closed)} | "
                 f"Pipeline: {format_eur(report.arr_2026_pipeline_raw)} | "
                 f"Weighted: {format_eur(report.arr_2026_pipeline_weighted)} | "
                 f"Coverage: {format_ratio(report.raw_coverage_2026)} raw / "
                 f"{format_ratio(report.weighted_coverage_2026)} weighted | "
                 f"Gap: {format_eur(report.gap_to_target_2026)}")
    lines.append("")
    lines.append("ARR 2027 (target €1M)")
    lines.append(f"  Closed: {format_eur(report.arr_2027_closed)} | "
                 f"Pipeline: {format_eur(report.arr_2027_pipeline_raw)} | "
                 f"Weighted: {format_eur(report.arr_2027_pipeline_weighted)} | "
                 f"Coverage: {format_ratio(report.raw_coverage_2027)} raw / "
                 f"{format_ratio(report.weighted_coverage_2027)} weighted | "
                 f"Gap: {format_eur(report.gap_to_target_2027)}")
    lines.append("")
    lines.append("Projects")
    lines.append(f"  Closed: {format_eur(report.project_revenue_closed)} | "
                 f"Pipeline: {format_eur(report.project_pipeline_raw)} | "
                 f"Weighted: {format_eur(report.project_pipeline_weighted)}")
    lines.append("")
    lines.append(f"Pipeline: {report.open_deals} open / {report.total_deals} total | "
                 f"Win rate: {format_pct(report.win_rate)}")

    if report.stale_deals:
        lines.append(f"Stale deals: {', '.join(report.stale_deals)}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Notion block helpers for dashboard page
# ---------------------------------------------------------------------------


def build_dashboard_blocks(report: KPIReport) -> list[dict]:
    """Build Notion blocks for the computed KPIs callout."""
    callout_text = format_notion_callout(report)

    return [
        {
            "object": "block",
            "type": "callout",
            "callout": {
                "icon": {"type": "emoji", "emoji": "🔄"},
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": callout_text},
                    }
                ],
                "color": "blue_background",
            },
        },
    ]


# ---------------------------------------------------------------------------
# Deal classification for initial import
# ---------------------------------------------------------------------------

INITIAL_DEAL_CLASSIFICATION: dict[str, dict] = {
    "LDS pilot Q1 26": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "Media dataspace integration": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "POC Democracy dataspace": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "Datastreaming service @TI - RUN": {
        "deal_type": "ARR",
        "client_role": "Content Owner",
    },
    "POC data streaming phase 2": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "POC data streaming phase 1": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "POC streaming + deepsearch @TI": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "LDS - EU compliance": {
        "deal_type": "Project",
        "client_role": "Content Owner",
    },
    "AI pioneers - Phase 1": {
        "deal_type": "Project",
        "client_role": "Both",
    },
    "F2030 - Culture & IA": {
        "deal_type": "Project",
        "client_role": "Both",
    },
    "French Tech 2030 - 2025": {
        "deal_type": "Project",
        "client_role": "Both",
    },
}
