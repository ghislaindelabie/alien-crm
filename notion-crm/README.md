# Notion CRM

Notion CRM setup docs and Claude MCP interaction guides for Alien Intelligence's CRM stack (replacing Folk).

---

## Purpose

This directory contains everything needed to set up and operate the Notion CRM:

- **schemas.md** — Exact property specs for all 4 databases (create these in Notion)
- **import-guide.md** — Step-by-step Folk CSV → Notion import guide
- **prompt-templates.md** — Claude prompt templates for common CRM operations *(Session C)*
- **mcp-guide.md** — How Claude queries and writes to the Notion CRM via MCP *(Session C)*

---

## Database Structure

The CRM is built on 4 linked Notion databases:

```
Companies ◄────────── Contacts
    │                     │
    │                     │
    └──────► Deals ◄──────┘
                 │
                 ▼
           Interactions
```

| Database | Purpose |
|----------|---------|
| **Contacts** | Individual contacts — status, source, owner, Lemlist campaign |
| **Companies** | Company records — linked to contacts and deals |
| **Deals** | Sales pipeline — stages, PACTS scoring, close dates |
| **Interactions** | Touchpoint log — emails, calls, meetings; auto-populated by n8n (Phase 4) |

---

## Setup Sequence

### Phase 0 — Build the CRM (tasks 0.3–0.9)

1. Read `schemas.md` — understand all 4 DB property specs
2. Create databases in this order: **Companies → Contacts → Deals → Interactions** (relations require target DB to exist first)
3. Follow `import-guide.md` to export from Folk and import into Notion

### Phase 2 — Connect Claude (task 2.1–2.3)

4. Verify Notion MCP is active in Claude Code config
5. Use `prompt-templates.md` to operate the CRM via Claude
6. Read `mcp-guide.md` for filter patterns and query tips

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

**Total**: 5–15 → Rating: 🔴 HOT (12–15) / 🟡 WARM (9–11) / 🔵 COOL (6–8) / ⚫ DISQUALIFY (≤5)

Full scoring rubric in `schemas.md`.

---

## Related

| Document | Location | Purpose |
|----------|----------|---------|
| Migration plan | `/Productivity/CRM/ACTION-PLAN.md` | Full plan, Appendix A (schema reference), timeline |
| Progress tracker | `/Productivity/CRM/PROGRESS.md` | Live task status |
| Session coordination | `SESSION-COORDINATION.md` | Parallel session status (A/B/C) |
