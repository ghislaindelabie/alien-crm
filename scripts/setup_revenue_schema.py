#!/usr/bin/env python3
"""One-time setup: add revenue properties to Deals DB and create dashboard page.

Usage:
    python scripts/setup_revenue_schema.py              # Dry run
    python scripts/setup_revenue_schema.py --execute    # Execute
"""

import argparse
import os
import sys
import time

from dotenv import load_dotenv
from notion_client import Client

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.revenue_mappings import INITIAL_DEAL_CLASSIFICATION

RATE_LIMIT_DELAY = 0.35


def get_config() -> dict:
    load_dotenv()
    token = os.environ.get("NOTION_TOKEN")
    deals_db = os.environ.get("NOTION_DEALS_DB_ID")
    if not all([token, deals_db]):
        print("ERROR: Missing NOTION_TOKEN or NOTION_DEALS_DB_ID")
        sys.exit(1)
    return {"token": token, "deals_db_id": deals_db}


# ---------------------------------------------------------------------------
# Phase 1: Add properties to Deals DB
# ---------------------------------------------------------------------------

NEW_PROPERTIES = {
    "Deal Type": {"select": {"options": [{"name": "Project"}, {"name": "ARR"}]}},
    "Client Role": {
        "select": {
            "options": [
                {"name": "Content Owner"},
                {"name": "AI Consumer"},
                {"name": "Both"},
            ]
        }
    },
    "Start Date": {"date": {}},
    "End Date": {"date": {}},
    "Project Budget": {"number": {"format": "euro"}},
    "ACV 2026": {"number": {"format": "euro"}},
    "ACV 2027": {"number": {"format": "euro"}},
    "TCV": {"number": {"format": "euro"}},
}


def add_deals_properties(notion: Client, deals_db_id: str, execute: bool) -> None:
    """Add new revenue properties to the Deals DB.

    Uses data_sources.update (not databases.update) per notion-client v3.
    """
    print("\n" + "=" * 60)
    print("PHASE 1: Add Properties to Deals DB")
    print("=" * 60)

    if not execute:
        print("[DRY RUN] Would add these properties:")
        for name, config in NEW_PROPERTIES.items():
            prop_type = list(config.keys())[0]
            print(f"  {name} ({prop_type})")
        return

    # Get data source ID (v3 API — properties live on data sources)
    db = notion.databases.retrieve(database_id=deals_db_id)
    ds_id = db["data_sources"][0]["id"]

    # Check existing properties to avoid duplicates
    ds = notion.data_sources.retrieve(data_source_id=ds_id)
    existing = set(ds.get("properties", {}).keys())

    to_add = {}
    for name, config in NEW_PROPERTIES.items():
        if name in existing:
            print(f"  SKIP (exists): {name}")
        else:
            to_add[name] = config
            print(f"  ADD: {name}")

    if to_add:
        notion.data_sources.update(data_source_id=ds_id, properties=to_add)
        print(f"\nAdded {len(to_add)} properties")
    else:
        print("\nAll properties already exist")


# ---------------------------------------------------------------------------
# Phase 2: Create dashboard page
# ---------------------------------------------------------------------------

CRM_PARENT_PAGE_ID = "30bee0eb36408024b5e0f379651d8cf8"


def create_dashboard_page(notion: Client, execute: bool) -> str | None:
    """Create the Revenue Dashboard page under the CRM parent."""
    print("\n" + "=" * 60)
    print("PHASE 2: Create Dashboard Page")
    print("=" * 60)

    if not execute:
        print("[DRY RUN] Would create 'Revenue Dashboard' page under CRM parent")
        return None

    # Check if dashboard page already exists
    children = notion.blocks.children.list(block_id=CRM_PARENT_PAGE_ID)
    for block in children["results"]:
        if block["type"] == "child_page":
            title = block.get("child_page", {}).get("title", "")
            if "Revenue Dashboard" in title:
                print(f"  Dashboard page already exists: {block['id']}")
                return block["id"]

    # Create the page with initial structure
    page = notion.pages.create(
        parent={"page_id": CRM_PARENT_PAGE_ID},
        properties={
            "title": {
                "title": [{"text": {"content": "Revenue Dashboard"}}]
            }
        },
        children=[
            # Intro
            {
                "object": "block",
                "type": "callout",
                "callout": {
                    "icon": {"type": "emoji", "emoji": "📊"},
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Revenue Dashboard — Alien Intelligence CRM\n\n"
                                "This page combines live Notion views with computed KPIs.\n"
                                "• Live views (below) update automatically as deals change\n"
                                "• Computed KPIs (callout below) are updated by running:\n"
                                "  python scripts/dashboard.py --notion",
                            },
                        }
                    ],
                    "color": "gray_background",
                },
            },
            # Computed KPIs placeholder
            {
                "object": "block",
                "type": "callout",
                "callout": {
                    "icon": {"type": "emoji", "emoji": "🔄"},
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Computed KPIs — not yet generated.\n"
                                "Run: python scripts/dashboard.py --notion",
                            },
                        }
                    ],
                    "color": "blue_background",
                },
            },
            # Divider
            {"object": "block", "type": "divider", "divider": {}},
            # Section headers for linked views (user adds views manually)
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "ARR Pipeline 2026"}}]
                },
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Add a linked view of Deals DB here → filter: Deal Type = ARR, Stage ≠ Closed Lost. Show ACV 2026, Stage, Client Role, Company.",
                            },
                        }
                    ],
                },
            },
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "ARR Pipeline 2027"}}]
                },
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Add a linked view of Deals DB here → filter: Deal Type = ARR, Stage ≠ Closed Lost. Show ACV 2027, Stage, Client Role, Company.",
                            },
                        }
                    ],
                },
            },
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "Projects Pipeline"}}]
                },
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Add a linked view of Deals DB here → filter: Deal Type = Project, Stage ≠ Closed Lost. Show Project Budget, Stage, Start Date, End Date, Company.",
                            },
                        }
                    ],
                },
            },
            {
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "Pipeline Board"}}]
                },
            },
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {
                            "type": "text",
                            "text": {
                                "content": "Add a linked board view of Deals DB here → group by Stage.",
                            },
                        }
                    ],
                },
            },
        ],
    )

    page_id = page["id"]
    print(f"  Created dashboard page: {page_id}")
    return page_id


# ---------------------------------------------------------------------------
# Phase 3: Classify existing deals
# ---------------------------------------------------------------------------


def classify_existing_deals(
    notion: Client,
    deals_db_id: str,
    execute: bool,
) -> None:
    """Set Deal Type and Client Role on existing deals."""
    print("\n" + "=" * 60)
    print("PHASE 3: Classify Existing Deals")
    print("=" * 60)

    if not execute:
        print("[DRY RUN] Would classify these deals:")
        for name, attrs in INITIAL_DEAL_CLASSIFICATION.items():
            print(f"  {name}: {attrs['deal_type']} / {attrs['client_role']}")
        return

    # Get data source ID for queries
    db = notion.databases.retrieve(database_id=deals_db_id)
    ds_id = db["data_sources"][0]["id"]

    # Query all deals
    result = notion.data_sources.query(data_source_id=ds_id, page_size=100)
    deals = result["results"]

    classified = 0
    for page in deals:
        # Extract deal name
        title_prop = page.get("properties", {}).get("Deal Name", {})
        title_items = title_prop.get("title", [])
        if not title_items:
            continue
        deal_name = title_items[0].get("text", {}).get("content", "")

        if deal_name in INITIAL_DEAL_CLASSIFICATION:
            attrs = INITIAL_DEAL_CLASSIFICATION[deal_name]
            properties = {
                "Deal Type": {"select": {"name": attrs["deal_type"]}},
                "Client Role": {"select": {"name": attrs["client_role"]}},
            }
            notion.pages.update(page_id=page["id"], properties=properties)
            print(f"  {deal_name}: {attrs['deal_type']} / {attrs['client_role']}")
            classified += 1
            time.sleep(RATE_LIMIT_DELAY)
        else:
            print(f"  SKIP (no classification): {deal_name}")

    print(f"\nClassified {classified} deals")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(
        description="One-time setup: revenue properties and dashboard page"
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Execute (default is dry run)",
    )
    args = parser.parse_args()

    config = get_config() if args.execute else {"token": "", "deals_db_id": ""}
    notion = Client(auth=config["token"]) if args.execute else None

    add_deals_properties(notion, config["deals_db_id"], args.execute)
    create_dashboard_page(notion, args.execute)
    classify_existing_deals(notion, config["deals_db_id"], args.execute)

    print("\n" + "=" * 60)
    if args.execute:
        print("SETUP COMPLETE")
        print("\nNext steps:")
        print("1. Open the Revenue Dashboard page in Notion")
        print("2. Replace placeholder text with linked DB views (instructions on the page)")
        print("3. Run: python scripts/dashboard.py --notion  to populate KPIs")
    else:
        print("[DRY RUN COMPLETE — pass --execute to apply]")
    print("=" * 60)


if __name__ == "__main__":
    main()
