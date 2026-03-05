# Notion CRM — Database IDs

> Generated: Feb 18, 2026 | Updated: March 5, 2026 | Last verified: March 5, 2026
> Used by: prompt-templates.md, mcp-guide.md, tests/conftest.py, n8n sync workflows (Phase 3+)

## Database IDs

| Database | ID (no dashes) | ID (UUID format) |
|----------|---------------|------------------|
| **Companies** | `090be07e34f74c30a16af4a737182fa7` | `090be07e-34f7-4c30-a16a-f4a737182fa7` |
| **Contacts** | `1c2d577aa98046a5848287505e8a8757` | `1c2d577a-a980-46a5-8482-87505e8a8757` |
| **Deals** | `219c802cbf014d92871bdcf0127acc35` | `219c802c-bf01-4d92-871b-dcf0127acc35` |
| **Interactions** | `da15b9bbdf064e678dc08c35416f0ec3` | `da15b9bb-df06-4e67-8dc0-8c35416f0ec3` |

## Data Source IDs (collection://)

Used by the Notion MCP for queries and updates:

| Database | Data Source ID |
|----------|---------------|
| **Companies** | `cf5e0abc-392f-4add-9317-10bc200be5e0` |
| **Contacts** | `025f013a-0d20-44b3-9252-4898df6b98e6` |
| **Deals** | `da8ad8bf-9dd4-4f17-8c2f-14c531da6236` |
| **Interactions** | `517ad4c8-319b-40b2-8d78-5b9d6257b3db` |

## Notion URLs

| Database | URL |
|----------|-----|
| **Companies** | https://www.notion.so/090be07e34f74c30a16af4a737182fa7 |
| **Contacts** | https://www.notion.so/1c2d577aa98046a5848287505e8a8757 |
| **Deals** | https://www.notion.so/219c802cbf014d92871bdcf0127acc35 |
| **Interactions** | https://www.notion.so/da15b9bbdf064e678dc08c35416f0ec3 |

## Implementation Notes

- All 4 databases created under parent page: CRM Alien (`30bee0eb36408024b5e0f379651d8cf8`)
- All cross-DB relations created as `dual_property` — synced back-properties exist on both sides
- PACTS Rating formula uses plain text labels (`HOT` / `WARM` / `COOL` / `DISQUALIFY`) — emoji caused API validation errors; update to emoji labels manually in Notion UI if desired
- PACTS Rating formula inlines the sum (does not reference PACTS Total) due to formula-referencing-formula limitation in the MCP API at creation time
