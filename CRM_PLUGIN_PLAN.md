# CRM Plugin Blueprint — Making the CRM Intuitive for the Team

**Created:** February 24, 2026
**Goal:** Make the Alien Intelligence CRM usable by any team member through Claude — primarily via Claude Projects/Cowork (non-technical) and Claude Code (technical).

---

## Executive Summary

The CRM is built on Notion (4 databases) + Lemlist (outreach via n8n). Today only Ghislain operates it through Claude Code. The goal is to make it accessible to the whole team with minimal friction.

**Revised approach — 2 phases:**

| Phase | What | Who benefits | Effort | Timeline |
|-------|------|-------------|--------|----------|
| **1** | Claude Project + Skills | Everyone (web + CLI) | Small | 1–2 days |
| **2** | Plugin + Private Marketplace | Organization-wide distribution | Small–Medium | 1–2 days after Phase 1 |

Skills instruct Claude to use the **existing** Notion MCP and Lemlist MCP (via n8n). No custom MCP server needed — the skills contain the business logic as instructions, and Claude executes via the native MCPs.

### Why no custom MCP server?

A custom MCP adds a Python code layer between Claude and Notion/Lemlist. For our case, this is over-engineering:

| Custom MCP server | Skills + native MCPs |
|-------------------|---------------------|
| Business logic in Python code | Business logic in skill instructions |
| Deterministic (same input → same output) | Claude interprets instructions (works well with good schemas) |
| Requires building, testing, maintaining a server | Just markdown files committed to git |
| One tool call per operation | Claude reasons about filters/IDs (but skills give exact IDs) |
| Separate dependency (mcp[cli], notion-client) | No extra dependencies |

The CRM has 4 well-documented databases with stable schemas. Skills that embed the exact data source IDs, property names, and query patterns are sufficient. Claude handles the Notion MCP calls reliably with good instructions.

**Revisit a custom MCP only if:**
- Skills prove unreliable for complex multi-step queries
- You need headless/automated CRM operations (CI, cron jobs)
- You want to expose CRM tools to non-Claude clients

---

## Decisions (from user input)

| Question | Decision |
|----------|----------|
| Claude Team plan | Yes — team has it |
| Notion auth | Internal Integration (API key) when needed |
| Skill naming | "Alien CRM" as brand — `/crm-*` prefix |
| Lemlist | Prerequisite for Ghislain only — outreach skill calls n8n MCP directly |
| Skill priority | To be decided after testing |

---

## Research Findings

### What's available today (Feb 2026)

| Channel | Best for | CRM viability | Setup effort |
|---------|----------|---------------|-------------|
| **Claude Projects** (claude.ai) | Non-technical team, shared knowledge | High — upload docs + Notion connector + custom instructions | Low |
| **Claude Code** (CLI) | Ghislain, developers | High — skills + existing MCPs + full automation | Low |
| **Claude Cowork** (Desktop agent) | Knowledge workers | Medium — connectors work, but sessions not shareable yet | Medium |
| **Plugin + Marketplace** | Team distribution for Claude Code | High — one-command install, bundled skills | Low–Medium |

### Key constraints

1. **Claude Projects** is the most accessible channel — web-based, team-shareable, no terminal
2. **Cowork sessions cannot be shared** (Feb 2026) — each user runs their own
3. **Notion MCP** is OAuth-based — each user authenticates once; works in both Code and Desktop
4. **Skills only work in Claude Code** — not in Projects or Cowork
5. **Plugins** are a Claude Code feature — packages skills for one-command distribution
6. **Private marketplace** setup is lightweight — just a git repo with a manifest

---

## Phase 1: Claude Project + Claude Code Skills

### 1A. Shared Claude Project (non-technical team)

**What:** A Claude Project on claude.ai that any team member opens and uses as their CRM assistant. Natural language in, CRM results out.

**Setup (manual, done by Ghislain):**

1. Create project on claude.ai → **"Alien CRM"**
2. Set visibility: shared with organization
3. Upload knowledge files:
   - `OPERATIONS.md` — day-to-day CRM usage
   - `notion-crm/schemas.md` — exact property specs for all 4 databases
   - `notion-crm/db-ids.md` — database IDs and data source IDs
   - `notion-crm/mcp-guide.md` — query patterns and gotchas
4. Connect Notion integration (native connector)
5. Set custom instructions (see below)

**Custom instructions for the project:**

```
You are the CRM assistant for Alien Intelligence.

## Your role
Help team members manage the Notion CRM: look up contacts, check the
pipeline, log interactions, update deals, and prepare meeting briefings.

## CRM Architecture
The CRM consists of 4 linked Notion databases:
- Companies (data source: cf5e0abc-392f-4add-9317-10bc200be5e0)
- Contacts (data source: 025f013a-0d20-44b3-9252-4898df6b98e6)
- Deals (data source: da8ad8bf-9dd4-4f17-8c2f-14c531da6236)
- Interactions (data source: 517ad4c8-319b-40b2-8d78-5b9d6257b3db)

## Key rules
- When looking up contacts by company: two-step lookup — find company
  page ID first, then filter contacts by that relation
- PACTS Total and PACTS Rating are formula fields — read-only.
  Set the 5 individual PACTS scores instead.
- Contact statuses: Lead → Prospect → Customer / Partner / Inactive
- Deal stages: Discovery → Proposal → Negotiation → Closed Won / Closed Lost
- PACTS ratings: 12–15 = HOT, 9–11 = WARM, 6–8 = COOL, ≤5 = DISQUALIFY
- Always confirm before creating or updating records
- Respect contact/company names as they appear in Notion

## Common operations
Refer to the uploaded OPERATIONS.md for detailed instructions on:
- Looking up contacts and companies
- Checking the pipeline
- Adding contacts and logging interactions
- PACTS scoring
- Weekly digest and meeting prep

## Response style
- Concise and actionable
- Show results as tables when listing multiple records
- Key fields: Name, Email, Status, Company (contacts);
  Deal Name, Stage, Value, PACTS Rating (deals)
- Confirm all fields before creating or updating records
```

**What team members can do:**
- "Find all contacts at BnF" → Claude queries Notion, returns results
- "Show me the active pipeline" → Claude queries Deals, groups by stage
- "Add Marie Martin, marie@example.com, from LinkedIn" → Claude creates the record
- "Prepare a briefing for my meeting with Sébastien" → multi-step: contact + company + deals + interactions

**Limitations:**
- No Lemlist access (n8n MCP is not a native connector — Ghislain only)
- Each team member connects their own Notion account once
- No slash commands — just natural language

### 1B. Claude Code Skills (technical users)

**What:** `/crm-*` slash commands committed to the repo. Each skill instructs Claude to use the existing Notion MCP (and optionally Lemlist MCP) with exact data source IDs, property names, and query patterns.

**Directory structure:**

```
.claude/skills/
├── crm-lookup/SKILL.md          — /crm-lookup [name or email]
├── crm-pipeline/SKILL.md        — /crm-pipeline [filter]
├── crm-add-contact/SKILL.md     — /crm-add-contact [details]
├── crm-log/SKILL.md             — /crm-log [interaction details]
├── crm-score/SKILL.md           — /crm-score [deal] [P A C T S]
├── crm-digest/SKILL.md          — /crm-digest
├── crm-briefing/SKILL.md        — /crm-briefing [contact name]
└── crm-outreach/SKILL.md        — /crm-outreach [action] [details]
```

**How skills work with existing MCPs:**

```
User: /crm-lookup Jean Dupont
  ↓
Skill loads instructions (data source IDs, property names, query patterns)
  ↓
Claude calls Notion MCP: notion.search / notion.data_sources.query
  ↓
Claude formats results per skill instructions
  ↓
User sees: table with Name, Email, Company, Status, Last Interaction
```

No custom MCP needed — the skill tells Claude exactly which MCP tools to call and how.

**Example skill — `/crm-lookup`:**

```yaml
---
name: crm-lookup
description: >
  Look up a contact or company in the Notion CRM.
  Use when the user asks to find, search, or look up a person or company.
argument-hint: "[name, email, or company]"
---

# CRM Lookup

Search the Alien Intelligence CRM for: $ARGUMENTS

## Instructions

1. Determine whether the target is a **contact** or a **company**
2. Query the Notion MCP using the appropriate data source:
   - Contacts: `025f013a-0d20-44b3-9252-4898df6b98e6`
   - Companies: `cf5e0abc-392f-4add-9317-10bc200be5e0`
3. Search by name (title contains the search term)
4. If searching contacts at a company:
   - First find the company page ID in Companies
   - Then filter Contacts by Company relation = that page ID
5. Present results as a table:
   - Contacts: Name, Email, Company, Status, Last Interaction, Tags
   - Companies: Name, Industry, Size, Status, Website

## Reference

Refer to @notion-crm/schemas.md for property names.
Refer to @notion-crm/mcp-guide.md for filter patterns.
Refer to @notion-crm/db-ids.md for all database and data source IDs.

## Edge cases
- Multiple matches → show all, ask user to clarify
- No match → suggest checking spelling or trying email search
- Company lookup → also show count of linked contacts and deals
```

**Example skill — `/crm-digest`:**

```yaml
---
name: crm-digest
description: >
  Generate a weekly CRM digest with pipeline status, upcoming closes,
  recent interactions, and new leads.
---

# Weekly CRM Digest

Generate a CRM digest covering the last 7 days.

## Steps

1. **Pipeline overview**: Query Deals (`da8ad8bf-9dd4-4f17-8c2f-14c531da6236`)
   - Filter: Stage not in [Closed Won, Closed Lost]
   - Group by Stage → count + total value per stage
   - Show overall pipeline value

2. **Closing soon**: Filter Deals where Close Date ≤ 14 days from now
   - Show: Deal Name, Company, Value, Stage, PACTS Rating, Close Date
   - Flag HOT deals closing this week

3. **Recent interactions**: Query Interactions (`517ad4c8-319b-40b2-8d78-5b9d6257b3db`)
   - Filter: Date within last 7 days
   - Show: Subject, Contact, Type, Date, Summary

4. **New leads**: Query Contacts (`025f013a-0d20-44b3-9252-4898df6b98e6`)
   - Filter: Status = Lead
   - Show: Name, Email, Company, Source, Tags

5. **Format** as structured digest with clear sections

## Reference
@notion-crm/schemas.md — property names
@notion-crm/db-ids.md — data source IDs
```

**Example skill — `/crm-score`:**

```yaml
---
name: crm-score
description: >
  Score a deal using the PACTS framework (Pain, Authority, Capacity,
  Timeline, Strategic Fit). Each dimension 1–3.
argument-hint: "[deal name] [Pain] [Authority] [Capacity] [Timeline] [Strategic Fit]"
disable-model-invocation: true
---

# PACTS Deal Scoring

Score a deal: $ARGUMENTS

## Instructions

1. Parse arguments: deal name + 5 PACTS scores (each 1–3)
   - If scores not provided, ask the user for each dimension
2. Find the deal in Deals (`da8ad8bf-9dd4-4f17-8c2f-14c531da6236`)
3. Update the 5 PACTS properties:
   - `PACTS — Pain`, `PACTS — Authority`, `PACTS — Capacity`,
     `PACTS — Timeline`, `PACTS — Strategic Fit`
4. Read back the deal to get the computed `PACTS Total` and `PACTS Rating`
5. Present the result:
   - Deal name, Company, Stage, Value
   - PACTS breakdown (5 scores)
   - PACTS Total and Rating

## PACTS Rating scale
- 12–15 = HOT — strong qualification, prioritize
- 9–11 = WARM — good potential, nurture
- 6–8 = COOL — uncertain, monitor
- ≤5 = DISQUALIFY — poor fit, deprioritize

## Important
- PACTS Total and PACTS Rating are **formula fields** (read-only)
- Only set the 5 individual dimension scores
- The formulas auto-compute Total and Rating

## Reference
@notion-crm/schemas.md — PACTS field names and formula spec
```

**Example skill — `/crm-outreach`:**

```yaml
---
name: crm-outreach
description: >
  Manage Lemlist outreach — list campaigns, add leads, check activities.
  Requires Lemlist MCP (via n8n) to be registered.
argument-hint: "[list-campaigns | add-lead | get-stats | activities]"
disable-model-invocation: true
---

# Lemlist Outreach

$ARGUMENTS

## Available operations

### list-campaigns
Call `list_campaigns` via Lemlist MCP. Show: campaign name, status, ID.

### add-lead [campaign] [email] [first_name] [last_name] [company]
Call `create_lead` with campaign ID, email, firstName, lastName, companyName.
Note: Lemlist returns HTTP 200 (not 201) for successful creation.

### get-stats [campaign]
Call `get_campaign_stats` with campaign ID. Show send/open/click/reply rates.

### activities
Call `get_activities`. Show recent events: sent, opened, clicked, replied, bounced.

## API quirks (important)
- Missing resource returns HTTP 200 with empty body (not 404)
- Lead creation returns HTTP 200 (not 201)
- GET existing lead may return empty body — use create_lead response as source of truth
- Invalid email returns HTTP 405

## Reference
@lemlist-n8n/N8N_API_LEARNINGS.md — full API behavior documentation
@lemlist-n8n/coverage.md — available operations (6/6)
```

### Phase 1 — Task List

| # | Task | Size | Dependencies | Files |
|---|------|------|-------------|-------|
| 1.1 | Create Claude Project "Alien CRM" on claude.ai | S | None | Manual (no code) |
| 1.2 | Upload knowledge files + set custom instructions | S | 1.1 | Manual |
| 1.3 | Create `/crm-lookup` skill | S | None | `.claude/skills/crm-lookup/SKILL.md` |
| 1.4 | Create `/crm-pipeline` skill | S | None | `.claude/skills/crm-pipeline/SKILL.md` |
| 1.5 | Create `/crm-add-contact` skill | S | None | `.claude/skills/crm-add-contact/SKILL.md` |
| 1.6 | Create `/crm-log` skill | S | None | `.claude/skills/crm-log/SKILL.md` |
| 1.7 | Create `/crm-score` skill | S | None | `.claude/skills/crm-score/SKILL.md` |
| 1.8 | Create `/crm-digest` skill | S | None | `.claude/skills/crm-digest/SKILL.md` |
| 1.9 | Create `/crm-briefing` skill | S | None | `.claude/skills/crm-briefing/SKILL.md` |
| 1.10 | Create `/crm-outreach` skill | S | None | `.claude/skills/crm-outreach/SKILL.md` |
| 1.11 | Test skills in Claude Code with live Notion MCP | M | 1.3–1.10 | — |
| 1.12 | Update OPERATIONS.md with skill reference | S | 1.11 | `OPERATIONS.md` |

**Estimated effort:** 1–2 days
**Branch:** `feature/crm-skills`

---

## Phase 2: Plugin + Private Marketplace

### Why go straight to a plugin?

A plugin is just **skills bundled into a distributable package**. Since we're not building a custom MCP server, the plugin is literally the skills from Phase 1 packaged with a `plugin.json` manifest. Minimal extra work.

**Benefits over bare `.claude/skills/`:**
- **One-command install** for team members: `/plugin install alien-crm`
- **Versioned** — pin to a release, update centrally
- **Portable** — usable across any Alien project, not just alien-crm
- **Discoverable** — team members browse the marketplace to find available tools
- **Decoupled** — plugin lives in its own repo, not mixed with CRM config/tests

### Plugin structure

```
alien-crm-plugin/                      (separate git repo)
├── .claude-plugin/
│   └── plugin.json                    ← manifest
├── skills/
│   ├── crm-lookup/SKILL.md
│   ├── crm-pipeline/SKILL.md
│   ├── crm-add-contact/SKILL.md
│   ├── crm-log/SKILL.md
│   ├── crm-score/SKILL.md
│   ├── crm-digest/SKILL.md
│   ├── crm-briefing/SKILL.md
│   └── crm-outreach/SKILL.md
├── reference/                          ← bundled knowledge files
│   ├── schemas.md                      ← copy of notion-crm/schemas.md
│   ├── db-ids.md                       ← copy of notion-crm/db-ids.md
│   ├── mcp-guide.md                    ← copy of notion-crm/mcp-guide.md
│   └── api-quirks.md                   ← copy of lemlist-n8n/N8N_API_LEARNINGS.md
└── README.md                           ← installation + usage guide
```

**plugin.json:**

```json
{
  "name": "alien-crm",
  "version": "1.0.0",
  "description": "Alien Intelligence CRM — query contacts, manage pipeline, log interactions, run outreach via Notion + Lemlist",
  "author": {
    "name": "Alien Intelligence"
  }
}
```

Note: no `mcpServers` section needed. The plugin relies on the user having Notion MCP (native OAuth) and optionally Lemlist MCP (via n8n) already registered. The skills instruct Claude to use those existing MCPs.

### Private marketplace

```
alien-claude-plugins/                   (separate git repo)
├── .claude-plugin/
│   └── marketplace.json
└── plugins/
    └── alien-crm → ../alien-crm-plugin (git submodule or copy)
```

**marketplace.json:**

```json
{
  "name": "Alien Intelligence Plugins",
  "description": "Internal Claude plugins for the Alien Intelligence team",
  "plugins": [
    {
      "name": "alien-crm",
      "description": "CRM assistant — Notion + Lemlist integration",
      "source": {
        "source": "github",
        "repo": "alien-intelligence/alien-crm-plugin"
      }
    }
  ]
}
```

**Team members install (one time):**

```bash
# Add the marketplace
/plugin marketplace add https://github.com/alien-intelligence/claude-plugins.git

# Install the CRM plugin
/plugin install alien-crm@alien-plugins
```

After that, `/crm-lookup`, `/crm-pipeline`, etc. are available in any Claude Code session.

### Prerequisites for team members

| Prerequisite | How | One-time? |
|-------------|-----|-----------|
| Notion MCP registered | `claude mcp add --transport http notion https://mcp.notion.com/mcp` + OAuth | Yes |
| Lemlist MCP registered (optional) | `claude mcp add lemlist -- npx mcp-remote "<URL>"` | Yes |
| Plugin marketplace added | `/plugin marketplace add <repo-url>` | Yes |
| CRM plugin installed | `/plugin install alien-crm@alien-plugins` | Yes (auto-updates on plugin update) |

### Phase 2 — Task List

| # | Task | Size | Dependencies | Files |
|---|------|------|-------------|-------|
| 2.1 | Create `alien-crm-plugin` repo on GitHub | S | None | New repo |
| 2.2 | Write `plugin.json` manifest | S | 2.1 | `.claude-plugin/plugin.json` |
| 2.3 | Copy skills from Phase 1 into plugin `skills/` | S | Phase 1 | `skills/*.md` |
| 2.4 | Update skill `@` references to use plugin-relative paths | S | 2.3 | `skills/*.md` |
| 2.5 | Bundle reference docs (schemas, db-ids, mcp-guide) | S | 2.3 | `reference/` |
| 2.6 | Write plugin README (install + usage) | S | 2.5 | `README.md` |
| 2.7 | Create `alien-claude-plugins` marketplace repo | S | 2.1 | New repo |
| 2.8 | Write `marketplace.json` manifest | S | 2.7 | `.claude-plugin/marketplace.json` |
| 2.9 | Test end-to-end: marketplace add → plugin install → use skills | M | 2.6, 2.8 | — |
| 2.10 | Document team onboarding in OPERATIONS.md | S | 2.9 | `OPERATIONS.md` |

**Estimated effort:** 1–2 days after Phase 1
**Repos:** `alien-intelligence/alien-crm-plugin` + `alien-intelligence/claude-plugins`

---

## Architecture Overview

```
Team member (non-technical)              Ghislain / developers
         │                                        │
    Claude Project                           Claude Code
    (claude.ai)                              (CLI)
         │                                        │
    Uploaded docs                         Plugin: alien-crm
    + Notion connector                    (8 skills)
         │                                        │
         ▼                                        ▼
    Notion MCP (OAuth)                   Notion MCP + Lemlist MCP
         │                                        │
         ▼                                        ▼
    ┌─────────────────────────────────────────────┐
    │            Notion CRM (4 databases)          │
    │  Companies ◄── Contacts                      │
    │      │              │                        │
    │      ▼              ▼                        │
    │  Deals ◄──── Interactions                    │
    └─────────────────────────────────────────────┘
                          │
                    Lemlist (via n8n)
                    [Ghislain only]
```

**No custom MCP server.** Skills contain the business logic (data source IDs, property names, query patterns). Claude executes via native Notion MCP and Lemlist MCP.

---

## Comparison: Phase 1 vs Phase 1+2

| Capability | Phase 1 only (Skills in repo) | Phase 1+2 (Plugin + Marketplace) |
|-----------|------------------------------|----------------------------------|
| Works in Claude Code | Yes (`.claude/skills/`) | Yes (plugin auto-discovered) |
| Works in other Alien projects | No (skills tied to alien-crm repo) | **Yes** (plugin installable anywhere) |
| One-command team install | No (clone repo + navigate to dir) | **Yes** (`/plugin install alien-crm`) |
| Version management | Git commits | **Plugin versions** (tag releases) |
| Updateable | `git pull` | **`/plugin update alien-crm`** |
| Skill discovery | Manual (read docs) | **Browsable** (`/plugin list`) |
| Non-technical team (web) | Claude Project (both phases) | Claude Project (both phases) |
| Extra effort | — | ~1 day |

---

## What about a custom MCP later?

If you later find that skills aren't reliable enough for complex operations, or you need headless/automated CRM access, building a custom MCP becomes the right move. At that point:

1. Build a Python FastMCP server (`alien-crm-mcp`)
2. Add it to the plugin's `plugin.json` under `mcpServers`
3. Plugin users get the MCP automatically
4. Skills can then call the custom MCP tools instead of native Notion MCP

This is an incremental upgrade — the plugin structure already supports it.

---

## Open Questions (Resolved)

| Question | Answer |
|----------|--------|
| ~~Claude Team plan?~~ | Yes |
| ~~Notion auth?~~ | Internal Integration (API key) if needed |
| ~~Skill naming?~~ | "Alien CRM" brand, `/crm-*` prefix |
| ~~Lemlist in Phase 1?~~ | Yes, `/crm-outreach` calls n8n MCP directly (Ghislain only) |
| Skill priority? | **To be decided** — build all 8, test, then decide ordering |
| Plugin repo location? | **To decide** — `alien-intelligence` org on GitHub? Or Ghislain's personal? |

---

## Execution Strategy

**Linear execution** for both phases. Tasks are small, share patterns, and benefit from consistency.

**Phase 1:** Build all 8 skills in one session → test → commit.
**Phase 2:** Package into plugin + marketplace → test install → document.

**Suggested start:**
```
/dev Create CRM skills for Claude Code (Phase 1, tasks 1.3–1.10)
```
