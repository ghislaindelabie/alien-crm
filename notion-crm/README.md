# Notion CRM

Notion CRM setup documentation and Claude MCP interaction guides for Alien Intelligence's CRM stack (replacing Folk CRM).

---

## Purpose

This directory contains everything needed to set up and operate the Notion CRM:

| Document | Purpose |
|----------|---------|
| `schemas.md` | Exact property specs for all 4 databases |
| `db-ids.md` | Database IDs, data source IDs, and Notion URLs |
| `import-guide.md` | Folk CSV → Notion import guide |
| `prompt-templates.md` | Ready-to-use Claude prompts for CRM operations |
| `mcp-guide.md` | Filter patterns, pagination, and query guide for Claude |

---

## Database Structure

Four linked Notion databases with cross-DB relations:

```
Companies ◄────────── Contacts
    │                     │
    │                     │
    └──────► Deals ◄──────┘
                 │
                 ▼
           Interactions
```

| Database | Title property | Purpose |
|----------|---------------|---------|
| **Contacts** | `Name` | People — status, source, owner, Lemlist campaign |
| **Companies** | `Name` | Organizations — linked to contacts and deals |
| **Deals/Pipeline** | `Deal Name` | Sales pipeline — stages, PACTS scoring, close dates |
| **Interactions** | `Subject` | Touchpoint log — emails, calls, meetings |

All 4 databases are live. IDs in `db-ids.md`.

---

## PACTS Qualification Framework

Deals use the PACTS framework for objective qualification:

| Letter | Dimension | Scale |
|--------|-----------|-------|
| P | Pain | 1–3 |
| A | Authority | 1–3 |
| C | Capacity (budget) | 1–3 |
| T | Timeline | 1–3 |
| S | Strategic Fit | 1–3 |

**Total**: 5–15 → Rating: HOT (12–15) / WARM (9–11) / COOL (6–8) / DISQUALIFY (≤5)

`PACTS Total` and `PACTS Rating` are **formula properties** (read-only). Set individual dimension scores; formulas recalculate automatically.

Full scoring rubric in `schemas.md`.

---

## Setup Sequence

### 1. Create databases (if not done)

1. Read `schemas.md` — understand all 4 DB property specs
2. Create in order: **Companies → Contacts → Deals → Interactions** (relations require target DB to exist first)
3. Follow `import-guide.md` to export from Folk and import into Notion

### 2. Operate via Claude

1. Verify Notion MCP is active: `/mcp` in Claude Code
2. Use `prompt-templates.md` for common CRM operations
3. Read `mcp-guide.md` for filter syntax, pagination, and gotchas

---

## Key Technical Notes

- **notion-client v3**: queries use `data_sources.query(data_source_id=...)` not `databases.query()`. Data source IDs are in `db-ids.md`.
- **Formula fields are read-only**: `PACTS Total` and `PACTS Rating` cannot be set via API. Set individual PACTS scores instead.
- **Relation filters require two steps**: query the related DB for a page ID first, then filter by that ID.
- **Title property name varies by DB**: Contacts/Companies use `Name`, Deals use `Deal Name`, Interactions use `Subject`.
