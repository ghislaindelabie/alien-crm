"""Pure logic for Folk CRM → Notion CRM data mapping.

No I/O — only data transformation, dedup, and mapping functions.
"""

import csv
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path


# ---------------------------------------------------------------------------
# Status mappings
# ---------------------------------------------------------------------------

COMPANY_STATUS_MAP: dict[str, str] = {
    # Active
    "fully on-boarded": "Active",
    "close-won": "Active",
    "deal closing": "Active",
    # Partner
    "partnership closed - won": "Partner",
    # Prospect (default / catch-all for pipeline statuses)
    "qualified": "Prospect",
    "follow-up": "Prospect",
    "lead": "Prospect",
    "vip to hunt": "Prospect",
    "proposal / scoping note": "Prospect",
    "on hold": "Prospect",
    "": "Prospect",
    # Churned
    "closed-lost": "Churned",
    "closed-lost (no further followup)": "Churned",
    "dormant / cold leads": "Churned",
}

DEAL_STAGE_MAP: dict[str, str] = {
    "deal closing": "Negotiation",
    "opportunities": "Discovery",
    "qualified": "Discovery",
    "follow-up": "Proposal",
    "closed-lost": "Closed Lost",
    "closed-won": "Closed Won",
}

# Priority order for dedup: lower index = higher priority
LIST_PRIORITY = ["ai-clients", "data-partners", "airm-leads"]

VALID_NOTION_COMPANY_STATUSES = {"Prospect", "Active", "Partner", "Churned"}
VALID_NOTION_DEAL_STAGES = {
    "Discovery",
    "Proposal",
    "Negotiation",
    "Closed Won",
    "Closed Lost",
}


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class CompanyRecord:
    """A company record from a Folk CSV."""

    name: str
    folk_status: str
    website: str
    description: str
    industry: str
    source_list: str  # ai-clients, data-partners, airm-leads
    raw_row: dict = field(default_factory=dict, repr=False)


@dataclass
class NoteRecord:
    """A note from a Folk CSV."""

    contact_name: str
    content: str
    author: str
    created_at: str


@dataclass
class DealRecord:
    """A deal from a Folk CSV."""

    name: str
    companies: list[str]
    folk_status: str
    source_list: str  # projects, innovation-calls
    raw_row: dict = field(default_factory=dict, repr=False)


@dataclass
class MergedCompany:
    """A deduplicated company ready for Notion import."""

    name: str
    notion_status: str
    website: str
    description: str
    industry: str
    source_list: str
    notes: list[NoteRecord] = field(default_factory=list)


@dataclass
class MergedDeal:
    """A deal ready for Notion import."""

    name: str
    company_names: list[str]
    notion_stage: str
    source_list: str
    notes: list[NoteRecord] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Normalization
# ---------------------------------------------------------------------------


def normalize_name(name: str) -> str:
    """Normalize a company name for dedup matching."""
    return name.strip().lower()


def map_company_status(folk_status: str) -> str:
    """Map a Folk company status to a Notion status."""
    key = folk_status.strip().lower()
    return COMPANY_STATUS_MAP.get(key, "Prospect")


def map_deal_stage(folk_status: str) -> str:
    """Map a Folk deal status to a Notion deal stage."""
    key = folk_status.strip().lower()
    return DEAL_STAGE_MAP.get(key, "Discovery")


# ---------------------------------------------------------------------------
# CSV loading
# ---------------------------------------------------------------------------


def load_companies(csv_path: Path, source_list: str) -> list[CompanyRecord]:
    """Load company records from a Folk CSV."""
    records = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("name", "").strip()
            if not name:
                continue
            records.append(
                CompanyRecord(
                    name=name,
                    folk_status=row.get("Status", "").strip(),
                    website=row.get("favoriteUrl", "").strip(),
                    description=row.get("description", "").strip(),
                    industry=row.get("industry", "").strip(),
                    source_list=source_list,
                    raw_row=dict(row),
                )
            )
    return records


def load_notes(csv_path: Path) -> list[NoteRecord]:
    """Load notes from a Folk CSV (company or deal notes)."""
    records = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Company notes use contactName, deal notes use dealName
            contact_name = (
                row.get("contactName", "") or row.get("dealName", "")
            ).strip()
            content = row.get("noteContent", "").strip()
            if not content:
                continue
            records.append(
                NoteRecord(
                    contact_name=contact_name,
                    content=content,
                    author=row.get("author", "").strip(),
                    created_at=row.get("createdAt", "").strip(),
                )
            )
    return records


def load_deals(csv_path: Path, source_list: str) -> list[DealRecord]:
    """Load deal records from a Folk CSV."""
    records = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("name", "").strip()
            if not name:
                continue
            companies_raw = row.get("companies", "").strip()
            companies = [
                c.strip() for c in companies_raw.split(",") if c.strip()
            ]
            records.append(
                DealRecord(
                    name=name,
                    companies=companies,
                    folk_status=row.get("Status", "").strip(),
                    source_list=source_list,
                    raw_row=dict(row),
                )
            )
    return records


# ---------------------------------------------------------------------------
# Dedup & merge
# ---------------------------------------------------------------------------


def dedup_companies(
    all_records: list[CompanyRecord],
) -> list[MergedCompany]:
    """Deduplicate companies across lists by normalized name.

    Priority: ai-clients > data-partners > airm-leads.
    When a company appears in multiple lists, keep the record from the
    highest-priority list (name, website, description from that source).
    Status is taken from the highest-priority source.
    """
    # Group by normalized name
    by_name: dict[str, list[CompanyRecord]] = defaultdict(list)
    for rec in all_records:
        key = normalize_name(rec.name)
        by_name[key].append(rec)

    merged = []
    for _key, records in by_name.items():
        # Sort by priority (lower index = higher priority)
        records.sort(key=lambda r: LIST_PRIORITY.index(r.source_list))
        winner = records[0]
        merged.append(
            MergedCompany(
                name=winner.name,
                notion_status=map_company_status(winner.folk_status),
                website=winner.website,
                description=winner.description,
                industry=winner.industry,
                source_list=winner.source_list,
            )
        )

    # Sort alphabetically for deterministic output
    merged.sort(key=lambda c: normalize_name(c.name))
    return merged


def attach_notes_to_companies(
    companies: list[MergedCompany],
    all_notes: list[NoteRecord],
) -> None:
    """Attach notes to companies by matching contact name.

    Notes from all lists are merged, sorted chronologically.
    """
    # Build lookup: normalized name → company
    by_name: dict[str, MergedCompany] = {}
    for company in companies:
        by_name[normalize_name(company.name)] = company

    for note in all_notes:
        key = normalize_name(note.contact_name)
        if key in by_name:
            by_name[key].notes.append(note)

    # Sort notes chronologically within each company
    for company in companies:
        company.notes.sort(key=lambda n: n.created_at)


def resolve_deal_companies(
    companies: list[MergedCompany],
) -> dict[str, str]:
    """Build a lookup for fuzzy company name matching in deals.

    Returns: {normalized_company_name: original_name}
    """
    return {normalize_name(c.name): c.name for c in companies}


def match_company_name(
    deal_company: str,
    known_companies: dict[str, str],
) -> str | None:
    """Fuzzy-match a deal's company name against known companies.

    Uses containment check: if one name contains the other (normalized).
    Returns the canonical company name or None if no match.
    """
    deal_norm = normalize_name(deal_company)
    if not deal_norm:
        return None

    # Exact match first
    if deal_norm in known_companies:
        return known_companies[deal_norm]

    # Containment: deal name contains company name or vice versa
    for known_norm, known_original in known_companies.items():
        if known_norm in deal_norm or deal_norm in known_norm:
            return known_original

    return None


def prepare_deals(
    deal_records: list[DealRecord],
    known_companies: dict[str, str],
) -> tuple[list[MergedDeal], list[str]]:
    """Prepare deals for import, resolving company names.

    Returns: (deals, unresolved_company_names)
    """
    deals = []
    unresolved: list[str] = []

    for rec in deal_records:
        resolved_names = []
        for company_name in rec.companies:
            matched = match_company_name(company_name, known_companies)
            if matched:
                resolved_names.append(matched)
            else:
                unresolved.append(company_name)
                resolved_names.append(company_name)

        deals.append(
            MergedDeal(
                name=rec.name,
                company_names=resolved_names,
                notion_stage=map_deal_stage(rec.folk_status),
                source_list=rec.source_list,
            )
        )

    return deals, unresolved


def attach_notes_to_deals(
    deals: list[MergedDeal],
    all_notes: list[NoteRecord],
) -> None:
    """Attach notes to deals by matching deal name."""
    by_name: dict[str, MergedDeal] = {}
    for deal in deals:
        by_name[normalize_name(deal.name)] = deal

    for note in all_notes:
        key = normalize_name(note.contact_name)
        if key in by_name:
            by_name[key].notes.append(note)

    for deal in deals:
        deal.notes.sort(key=lambda n: n.created_at)


# ---------------------------------------------------------------------------
# Companies only referenced in deals (not in any company list)
# ---------------------------------------------------------------------------


def find_deal_only_companies(
    deals: list[MergedDeal],
    known_companies: dict[str, str],
) -> list[MergedCompany]:
    """Find companies referenced in deals but not in any company list.

    Creates minimal Prospect entries for them.
    """
    known_norm = set(known_companies.keys())
    seen: set[str] = set()
    extras: list[MergedCompany] = []

    for deal in deals:
        for company_name in deal.company_names:
            norm = normalize_name(company_name)
            if norm not in known_norm and norm not in seen:
                seen.add(norm)
                extras.append(
                    MergedCompany(
                        name=company_name,
                        notion_status="Prospect",
                        website="",
                        description="",
                        industry="",
                        source_list="deals",
                    )
                )

    extras.sort(key=lambda c: normalize_name(c.name))
    return extras


# ---------------------------------------------------------------------------
# Notion block helpers
# ---------------------------------------------------------------------------

NOTION_BLOCK_TEXT_LIMIT = 2000


def notes_to_blocks(notes: list[NoteRecord]) -> list[dict]:
    """Convert Folk notes to Notion page content blocks.

    Each note becomes a heading (author + date) + paragraph(s).
    Long content is split at the 2000-char Notion limit.
    """
    blocks: list[dict] = []
    for note in notes:
        # Header: "Author — Date"
        date_str = note.created_at[:10] if note.created_at else "unknown date"
        author_str = note.author or "Unknown"
        header_text = f"{author_str} — {date_str}"

        blocks.append(
            {
                "object": "block",
                "type": "heading_3",
                "heading_3": {
                    "rich_text": [{"type": "text", "text": {"content": header_text}}]
                },
            }
        )

        # Content: split into chunks if needed
        content = note.content
        chunks = _split_text(content, NOTION_BLOCK_TEXT_LIMIT)
        for chunk in chunks:
            blocks.append(
                {
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [
                            {"type": "text", "text": {"content": chunk}}
                        ]
                    },
                }
            )

    return blocks


def _split_text(text: str, max_len: int) -> list[str]:
    """Split text into chunks of at most max_len characters."""
    if len(text) <= max_len:
        return [text]
    chunks = []
    while text:
        if len(text) <= max_len:
            chunks.append(text)
            break
        # Try to split at last newline before limit
        split_at = text.rfind("\n", 0, max_len)
        if split_at == -1:
            # No newline found, split at space
            split_at = text.rfind(" ", 0, max_len)
        if split_at == -1:
            # No space found, hard split
            split_at = max_len
        chunks.append(text[:split_at])
        text = text[split_at:].lstrip("\n")
    return chunks


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------


def load_all_data(
    folk_dir: Path,
    filter_airm_empty_status: bool = True,
) -> tuple[list[MergedCompany], list[MergedDeal], list[str]]:
    """Load and process all Folk data.

    Returns: (companies, deals, unresolved_company_names)
    """
    # Load companies from 3 lists
    ai_companies = load_companies(folk_dir / "ai-clients" / "companies.csv", "ai-clients")
    dp_companies = load_companies(folk_dir / "data-partners" / "companies.csv", "data-partners")
    airm_companies = load_companies(folk_dir / "airm-leads" / "companies.csv", "airm-leads")

    # Filter AIRM to status-only records
    if filter_airm_empty_status:
        airm_companies = [c for c in airm_companies if c.folk_status]

    all_companies = ai_companies + dp_companies + airm_companies

    # Dedup
    companies = dedup_companies(all_companies)

    # Load and attach company notes
    all_notes: list[NoteRecord] = []
    for subdir in ["ai-clients", "data-partners", "airm-leads"]:
        notes_path = folk_dir / subdir / "notes.csv"
        if notes_path.exists():
            all_notes.extend(load_notes(notes_path))

    attach_notes_to_companies(companies, all_notes)

    # Load deals
    deal_records: list[DealRecord] = []
    for subdir in ["projects", "innovation-calls"]:
        deals_path = folk_dir / subdir / "deals.csv"
        if deals_path.exists():
            deal_records.extend(load_deals(deals_path, subdir))

    # Resolve deal company names
    company_lookup = resolve_deal_companies(companies)
    deals, unresolved = prepare_deals(deal_records, company_lookup)

    # Find companies only in deals, add them
    extra_companies = find_deal_only_companies(deals, company_lookup)
    if extra_companies:
        companies.extend(extra_companies)
        # Update lookup with extras
        for c in extra_companies:
            company_lookup[normalize_name(c.name)] = c.name

    # Load and attach deal notes
    deal_notes: list[NoteRecord] = []
    for subdir in ["projects", "innovation-calls"]:
        notes_path = folk_dir / subdir / "notes.csv"
        if notes_path.exists():
            deal_notes.extend(load_notes(notes_path))

    attach_notes_to_deals(deals, deal_notes)

    return companies, deals, unresolved
