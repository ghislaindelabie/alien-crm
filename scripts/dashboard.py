#!/usr/bin/env python3
"""Revenue dashboard: query deals, compute KPIs, update Notion.

Usage:
    python scripts/dashboard.py              # Print KPI report to terminal
    python scripts/dashboard.py --notion     # Update Notion dashboard page
    python scripts/dashboard.py --json       # JSON output
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime

from dotenv import load_dotenv
from notion_client import Client

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.revenue_mappings import (
    DealData,
    build_dashboard_blocks,
    compute_kpis,
    format_terminal_report,
)


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


def get_config() -> dict:
    load_dotenv()
    token = os.environ.get("NOTION_TOKEN")
    deals_db = os.environ.get("NOTION_DEALS_DB_ID")
    if not all([token, deals_db]):
        print("ERROR: Missing NOTION_TOKEN or NOTION_DEALS_DB_ID")
        sys.exit(1)
    return {"token": token, "deals_db_id": deals_db}


CRM_PARENT_PAGE_ID = "30bee0eb36408024b5e0f379651d8cf8"


# ---------------------------------------------------------------------------
# Notion data extraction
# ---------------------------------------------------------------------------


def extract_deals(notion: Client, deals_db_id: str) -> list[DealData]:
    """Query all deals from Notion and convert to DealData."""
    db = notion.databases.retrieve(database_id=deals_db_id)
    ds_id = db["data_sources"][0]["id"]

    pages = []
    has_more = True
    start_cursor = None
    while has_more:
        kwargs = {"data_source_id": ds_id, "page_size": 100}
        if start_cursor:
            kwargs["start_cursor"] = start_cursor
        result = notion.data_sources.query(**kwargs)
        pages.extend(result["results"])
        has_more = result.get("has_more", False)
        start_cursor = result.get("next_cursor")

    deals = []
    for page in pages:
        props = page.get("properties", {})
        deals.append(
            DealData(
                name=_get_title(props, "Deal Name"),
                stage=_get_select(props, "Stage"),
                deal_type=_get_select(props, "Deal Type"),
                client_role=_get_select(props, "Client Role"),
                acv_2026=_get_number(props, "ACV 2026"),
                acv_2027=_get_number(props, "ACV 2027"),
                project_budget=_get_number(props, "Project Budget"),
                tcv=_get_number(props, "TCV"),
                value=_get_number(props, "Value"),
                pacts_rating=_get_formula_text(props, "PACTS Rating"),
                created_at=page.get("created_time", ""),
                last_edited=page.get("last_edited_time", ""),
            )
        )

    return deals


def _get_title(props: dict, key: str) -> str:
    prop = props.get(key, {})
    items = prop.get("title", [])
    if items:
        return items[0].get("text", {}).get("content", "")
    return ""


def _get_select(props: dict, key: str) -> str:
    prop = props.get(key, {})
    select = prop.get("select")
    if select:
        return select.get("name", "")
    return ""


def _get_number(props: dict, key: str) -> float:
    prop = props.get(key, {})
    val = prop.get("number")
    return float(val) if val is not None else 0.0


def _get_formula_text(props: dict, key: str) -> str:
    prop = props.get(key, {})
    formula = prop.get("formula", {})
    if formula.get("type") == "string":
        return formula.get("string", "")
    if formula.get("type") == "number":
        return str(formula.get("number", ""))
    return ""


# ---------------------------------------------------------------------------
# Notion dashboard update
# ---------------------------------------------------------------------------


def find_dashboard_page(notion: Client) -> str | None:
    """Find the Revenue Dashboard page under CRM parent."""
    children = notion.blocks.children.list(block_id=CRM_PARENT_PAGE_ID)
    for block in children["results"]:
        if block["type"] == "child_page":
            title = block.get("child_page", {}).get("title", "")
            if "Revenue Dashboard" in title:
                return block["id"]
    return None


def update_dashboard_callout(
    notion: Client,
    dashboard_page_id: str,
    report,
) -> None:
    """Find and update the 🔄 callout block on the dashboard page."""
    children = notion.blocks.children.list(block_id=dashboard_page_id)

    callout_block_id = None
    for block in children["results"]:
        if block["type"] == "callout":
            icon = block.get("callout", {}).get("icon", {})
            if icon.get("type") == "emoji" and icon.get("emoji") == "🔄":
                callout_block_id = block["id"]
                break

    if not callout_block_id:
        print("  WARNING: Could not find 🔄 callout block on dashboard page")
        print("  Creating new callout block...")
        new_blocks = build_dashboard_blocks(report)
        notion.blocks.children.append(
            block_id=dashboard_page_id,
            children=new_blocks,
            after=children["results"][0]["id"] if children["results"] else None,
        )
        return

    # Update existing callout
    from scripts.revenue_mappings import format_notion_callout

    callout_text = format_notion_callout(report)
    notion.blocks.update(
        block_id=callout_block_id,
        callout={
            "icon": {"type": "emoji", "emoji": "🔄"},
            "rich_text": [
                {"type": "text", "text": {"content": callout_text}},
            ],
            "color": "blue_background",
        },
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description="Revenue dashboard KPI generator")
    parser.add_argument(
        "--notion",
        action="store_true",
        help="Update the Notion dashboard page",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output KPIs as JSON",
    )
    args = parser.parse_args()

    config = get_config()
    notion = Client(auth=config["token"])

    # Extract deals
    print("Querying Notion Deals DB...")
    deals = extract_deals(notion, config["deals_db_id"])
    print(f"Found {len(deals)} deals")

    # Compute KPIs
    report = compute_kpis(deals)

    # Output
    if args.json:
        # Serialize KPIReport to JSON
        import dataclasses

        print(json.dumps(dataclasses.asdict(report), indent=2, default=str))
    elif args.notion:
        # Update Notion dashboard
        print("\nUpdating Notion dashboard...")
        dashboard_id = find_dashboard_page(notion)
        if not dashboard_id:
            print("ERROR: Revenue Dashboard page not found under CRM parent")
            print("Run: python scripts/setup_revenue_schema.py --execute  first")
            sys.exit(1)
        update_dashboard_callout(notion, dashboard_id, report)
        print(f"Dashboard updated: {dashboard_id}")
        # Also print terminal report
        print()
        print(format_terminal_report(report))
    else:
        # Terminal output
        print()
        print(format_terminal_report(report))


if __name__ == "__main__":
    main()
