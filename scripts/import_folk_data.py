#!/usr/bin/env python3
"""Import Folk CRM data into Notion CRM.

Usage:
    python scripts/import_folk_data.py              # Dry run (default)
    python scripts/import_folk_data.py --execute    # Execute for real
"""

import argparse
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from notion_client import Client

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.folk_mappings import (
    MergedCompany,
    MergedDeal,
    load_all_data,
    normalize_name,
    notes_to_blocks,
)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

FOLK_DIR = Path("/tmp/folk-extract")
RATE_LIMIT_DELAY = 0.35  # seconds between API calls


def get_config() -> dict:
    """Load configuration from environment."""
    load_dotenv()
    token = os.environ.get("NOTION_TOKEN")
    companies_db = os.environ.get("NOTION_COMPANIES_DB_ID")
    deals_db = os.environ.get("NOTION_DEALS_DB_ID")

    if not all([token, companies_db, deals_db]):
        missing = []
        if not token:
            missing.append("NOTION_TOKEN")
        if not companies_db:
            missing.append("NOTION_COMPANIES_DB_ID")
        if not deals_db:
            missing.append("NOTION_DEALS_DB_ID")
        print(f"ERROR: Missing environment variables: {', '.join(missing)}")
        print("Set them in .env file")
        sys.exit(1)

    return {
        "token": token,
        "companies_db_id": companies_db,
        "deals_db_id": deals_db,
    }


# ---------------------------------------------------------------------------
# Notion helpers
# ---------------------------------------------------------------------------


def get_data_source_id(notion: Client, database_id: str) -> str:
    """Get the data source ID for a Notion database (v3 API)."""
    db = notion.databases.retrieve(database_id=database_id)
    return db["data_sources"][0]["id"]


def query_all_pages(notion: Client, data_source_id: str) -> list[dict]:
    """Query all pages from a Notion data source."""
    pages = []
    has_more = True
    start_cursor = None

    while has_more:
        kwargs = {"data_source_id": data_source_id, "page_size": 100}
        if start_cursor:
            kwargs["start_cursor"] = start_cursor
        result = notion.data_sources.query(**kwargs)
        pages.extend(result["results"])
        has_more = result.get("has_more", False)
        start_cursor = result.get("next_cursor")

    return pages


def archive_page(notion: Client, page_id: str) -> None:
    """Archive a Notion page."""
    notion.pages.update(page_id=page_id, archived=True)


def create_company_page(
    notion: Client,
    db_id: str,
    company: MergedCompany,
) -> dict:
    """Create a company page in Notion."""
    properties: dict = {
        "Name": {"title": [{"text": {"content": company.name}}]},
        "Status": {"select": {"name": company.notion_status}},
    }

    if company.website:
        # Ensure URL has protocol
        url = company.website
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"
        properties["Website"] = {"url": url}

    # Build page content from notes
    children = notes_to_blocks(company.notes)

    # Notion API limits children to 100 blocks per request
    kwargs = {
        "parent": {"database_id": db_id},
        "properties": properties,
    }
    if children:
        kwargs["children"] = children[:100]

    page = notion.pages.create(**kwargs)

    # If more than 100 blocks, append the rest
    if len(children) > 100:
        for i in range(100, len(children), 100):
            batch = children[i : i + 100]
            notion.blocks.children.append(block_id=page["id"], children=batch)
            time.sleep(RATE_LIMIT_DELAY)

    return page


def create_deal_page(
    notion: Client,
    db_id: str,
    deal: MergedDeal,
    company_id_map: dict[str, str],
) -> dict:
    """Create a deal page in Notion."""
    properties: dict = {
        "Deal Name": {"title": [{"text": {"content": deal.name}}]},
        "Stage": {"select": {"name": deal.notion_stage}},
    }

    # Resolve company relations
    relations = []
    for company_name in deal.company_names:
        norm = normalize_name(company_name)
        if norm in company_id_map:
            relations.append({"id": company_id_map[norm]})
    if relations:
        properties["Company"] = {"relation": relations}

    # Build page content from notes
    children = notes_to_blocks(deal.notes)

    kwargs = {
        "parent": {"database_id": db_id},
        "properties": properties,
    }
    if children:
        kwargs["children"] = children[:100]

    return notion.pages.create(**kwargs)


# ---------------------------------------------------------------------------
# Phases
# ---------------------------------------------------------------------------


def phase1_load(folk_dir: Path) -> tuple:
    """Phase 1: Load & deduplicate Folk data."""
    print("=" * 60)
    print("PHASE 1: Load & Deduplicate")
    print("=" * 60)

    companies, deals, unresolved = load_all_data(folk_dir)

    # Stats
    with_notes = sum(1 for c in companies if c.notes)
    total_notes = sum(len(c.notes) for c in companies)
    deal_notes = sum(len(d.notes) for d in deals)

    print(f"\nCompanies: {len(companies)} unique")
    print(f"  - With notes: {with_notes}")
    print(f"  - Total company notes: {total_notes}")

    # Status breakdown
    status_counts: dict[str, int] = {}
    for c in companies:
        status_counts[c.notion_status] = status_counts.get(c.notion_status, 0) + 1
    print(f"  - Status breakdown:")
    for status, count in sorted(status_counts.items()):
        print(f"    {status}: {count}")

    print(f"\nDeals: {len(deals)}")
    print(f"  - Deal notes: {deal_notes}")
    if unresolved:
        print(f"  - Unresolved company refs: {unresolved}")

    # Stage breakdown
    stage_counts: dict[str, int] = {}
    for d in deals:
        stage_counts[d.notion_stage] = stage_counts.get(d.notion_stage, 0) + 1
    print(f"  - Stage breakdown:")
    for stage, count in sorted(stage_counts.items()):
        print(f"    {stage}: {count}")

    print(f"\nCompany list:")
    for c in companies:
        note_info = f" ({len(c.notes)} notes)" if c.notes else ""
        print(f"  [{c.notion_status:8s}] {c.name}{note_info}")

    print(f"\nDeal list:")
    for d in deals:
        companies_str = ", ".join(d.company_names) or "(none)"
        note_info = f" ({len(d.notes)} notes)" if d.notes else ""
        print(f"  [{d.notion_stage:12s}] {d.name} → {companies_str}{note_info}")

    return companies, deals


def phase2_clear(notion: Client | None, companies_ds_id: str | None, execute: bool) -> None:
    """Phase 2: Archive all existing companies."""
    print("\n" + "=" * 60)
    print("PHASE 2: Clear Existing Companies")
    print("=" * 60)

    if not execute:
        print("[DRY RUN] Would archive all existing company pages")
        return

    pages = query_all_pages(notion, companies_ds_id)
    print(f"Found {len(pages)} existing company pages")

    for page in pages:
        name = "(unnamed)"
        title_prop = page.get("properties", {}).get("Name", {})
        title_items = title_prop.get("title", [])
        if title_items:
            name = title_items[0].get("text", {}).get("content", "(unnamed)")
        print(f"  Archiving: {name}")
        archive_page(notion, page["id"])
        time.sleep(RATE_LIMIT_DELAY)

    print(f"Archived {len(pages)} pages")


def phase3_create_companies(
    notion: Client,
    db_id: str,
    companies: list[MergedCompany],
    execute: bool,
) -> dict[str, str]:
    """Phase 3: Create company pages. Returns {normalized_name: page_id}."""
    print("\n" + "=" * 60)
    print("PHASE 3: Create Companies")
    print("=" * 60)

    company_id_map: dict[str, str] = {}

    if not execute:
        print(f"[DRY RUN] Would create {len(companies)} company pages")
        return company_id_map

    created = 0
    errors = 0
    for company in companies:
        try:
            page = create_company_page(notion, db_id, company)
            company_id_map[normalize_name(company.name)] = page["id"]
            note_info = f" ({len(company.notes)} notes)" if company.notes else ""
            print(f"  Created: {company.name} [{company.notion_status}]{note_info}")
            created += 1
            time.sleep(RATE_LIMIT_DELAY)
        except Exception as e:
            print(f"  ERROR creating {company.name}: {e}")
            errors += 1

    print(f"\nCreated: {created}, Errors: {errors}")
    return company_id_map


def phase4_create_deals(
    notion: Client,
    db_id: str,
    deals: list[MergedDeal],
    company_id_map: dict[str, str],
    execute: bool,
) -> None:
    """Phase 4: Create deal pages."""
    print("\n" + "=" * 60)
    print("PHASE 4: Create Deals")
    print("=" * 60)

    if not execute:
        print(f"[DRY RUN] Would create {len(deals)} deal pages")
        # Check which companies would be unresolved
        for deal in deals:
            for name in deal.company_names:
                if normalize_name(name) not in company_id_map:
                    print(f"  [WARN] No company page for: {name} (in deal: {deal.name})")
        return

    created = 0
    errors = 0
    unresolved_refs = []

    for deal in deals:
        # Check for unresolved companies
        for name in deal.company_names:
            if normalize_name(name) not in company_id_map:
                unresolved_refs.append(f"{name} (in {deal.name})")

        try:
            page = create_deal_page(notion, db_id, deal, company_id_map)
            linked = sum(
                1
                for n in deal.company_names
                if normalize_name(n) in company_id_map
            )
            note_info = f" ({len(deal.notes)} notes)" if deal.notes else ""
            print(
                f"  Created: {deal.name} [{deal.notion_stage}]"
                f" ({linked}/{len(deal.company_names)} companies linked){note_info}"
            )
            created += 1
            time.sleep(RATE_LIMIT_DELAY)
        except Exception as e:
            print(f"  ERROR creating {deal.name}: {e}")
            errors += 1

    print(f"\nCreated: {created}, Errors: {errors}")
    if unresolved_refs:
        print(f"Unresolved company references:")
        for ref in unresolved_refs:
            print(f"  - {ref}")


def phase5_report(
    companies: list[MergedCompany],
    deals: list[MergedDeal],
    execute: bool,
) -> None:
    """Phase 5: Summary report."""
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    mode = "EXECUTED" if execute else "DRY RUN"
    print(f"Mode: {mode}")
    print(f"Companies: {len(companies)}")
    print(f"  With notes: {sum(1 for c in companies if c.notes)}")
    print(f"Deals: {len(deals)}")
    print(f"  With notes: {sum(1 for d in deals if d.notes)}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Import Folk CRM data into Notion")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute the import (default is dry run)",
    )
    parser.add_argument(
        "--folk-dir",
        type=Path,
        default=FOLK_DIR,
        help=f"Path to Folk extract directory (default: {FOLK_DIR})",
    )
    args = parser.parse_args()

    if not args.folk_dir.exists():
        print(f"ERROR: Folk data directory not found: {args.folk_dir}")
        sys.exit(1)

    # Phase 1: Load data (no API needed)
    companies, deals = phase1_load(args.folk_dir)

    if args.execute:
        config = get_config()
        notion = Client(auth=config["token"])

        # Get data source ID for queries
        companies_ds_id = get_data_source_id(notion, config["companies_db_id"])

        # Phase 2: Clear existing
        phase2_clear(notion, companies_ds_id, execute=True)

        # Phase 3: Create companies
        company_id_map = phase3_create_companies(
            notion, config["companies_db_id"], companies, execute=True
        )

        # Phase 4: Create deals
        phase4_create_deals(
            notion, config["deals_db_id"], deals, company_id_map, execute=True
        )
    else:
        print("\n[DRY RUN MODE — pass --execute to write to Notion]")
        phase2_clear(None, None, execute=False)
        phase3_create_companies(None, None, companies, execute=False)
        phase4_create_deals(None, None, deals, {}, execute=False)

    # Phase 5: Report
    phase5_report(companies, deals, args.execute)


if __name__ == "__main__":
    main()
