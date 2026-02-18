# notion-crm/

Notion CRM setup docs and Claude MCP interaction guides for Alien Intelligence's CRM migration.

## Overview

This directory contains everything needed to set up and operate the Notion CRM stack that replaces Folk CRM.

## Contents

| File | Owner | Status | Description |
|------|-------|--------|-------------|
| `schemas.md` | Session A | ⬜ Pending | Exact Notion property specs for all 4 databases |
| `import-guide.md` | Session A | ⬜ Pending | Step-by-step Folk CSV → Notion import guide |
| `prompt-templates.md` | Session C | ⬜ Pending | Claude prompt templates for common CRM operations |
| `mcp-guide.md` | Session C | ⬜ Pending | How Claude queries and writes to the Notion CRM |

## Database Structure

The Notion CRM consists of 4 linked databases:

```
Contacts ◄──► Companies
    │               │
    └──► Deals ◄────┘
         │
         └──► Interactions
```

- **Contacts** — Individual contacts with PACTS scoring
- **Companies** — Company records linked to contacts and deals
- **Deals / Pipeline** — Sales pipeline with stage tracking
- **Interactions** — Log of all touchpoints (emails, calls, meetings)

## Setup Sequence

1. Read `schemas.md` to understand the full property spec for each DB
2. Create the 4 Notion databases following `schemas.md` exactly
3. Use `import-guide.md` to migrate Folk contacts + companies
4. Use `prompt-templates.md` with Claude (Notion MCP) to operate the CRM
5. Read `mcp-guide.md` for filter patterns and query tips

## Related

- `/Productivity/CRM/ACTION-PLAN.md` — Full migration plan with Appendix A (schema reference)
- `SESSION-COORDINATION.md` — Session A and C delivery status
