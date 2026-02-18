# SESSION-COORDINATION.md — Parallel Session Orchestration

**Maintained by**: Orchestrator session
**Last updated**: Feb 18, 2026
**Overall status**: 🟡 Sessions A/B/C Part 1 complete — Session D planned (n8n workflow build) — 3/4 Notion DB IDs known

---

## Session Registry

| Session | Phase | Branch | Worktree | Status |
|---------|-------|--------|----------|--------|
| **A** | Phase 0 — Notion CRM Setup | `feature/phase0-notion-setup` | `.trees/session-a` | ✅ Done — Feb 18 |
| **B** | Phase 1 — Lemlist MCP via n8n | `feature/phase1-lemlist-mcp` | `.trees/session-b` | ✅ Done — Feb 18 |
| **C Part 1** | Phase 2 — Notion MCP (docs/templates) | `feature/phase2-notion-mcp` | `.trees/session-c` | ✅ Done — Feb 18 |
| **C Part 2** | Phase 2 — Notion MCP (live tests) | `feature/phase2-notion-mcp` | `.trees/session-c` | 🟡 3/4 DB IDs available — awaiting Interactions DB creation (task 0.6) |
| **D** | Phase 1 — Build Lemlist n8n workflow | `feature/phase1-lemlist-build` | `.trees/session-d` | ⬜ Planned — gated on n8n API key + Lemlist credential in n8n |

---

## File Ownership Table

No two sessions may write to the same file. The orchestrator manages everything not listed here.

| File | Owner | Notes |
|------|-------|-------|
| `notion-crm/README.md` | Session A | Overview of Notion CRM setup |
| `notion-crm/schemas.md` | Session A | Exact Notion DB property specs |
| `notion-crm/import-guide.md` | Session A | Folk CSV → Notion import guide |
| `notion-crm/prompt-templates.md` | Session C | MCP prompt templates (uses {{DB_ID}} placeholders until gate) |
| `notion-crm/mcp-guide.md` | Session C | How Claude queries the Notion CRM |
| `lemlist-n8n/test-checklist.md` | Orchestrator | Test cases for Lemlist MCP (6 priority ops) |
| `lemlist-n8n/coverage.md` | Orchestrator | Appendix B: 6 priority ops + expansion plan |
| `lemlist-n8n/README.md` | Orchestrator | Setup guide for custom workflow |
| `lemlist-n8n/workflow.json` | Session D | Exported n8n workflow (built during Session D) |
| `CLAUDE.md` | Orchestrator | ← do not edit |
| `README.md` | Orchestrator | ← do not edit |
| `SESSION-COORDINATION.md` | Orchestrator + sessions (status column only) | Sessions update their own row only |

---

## Session A — Brief (Phase 0: Notion CRM Setup)

**Branch**: `feature/phase0-notion-setup`
**Context files to read**: `SESSION-COORDINATION.md`, `/Productivity/CRM/ACTION-PLAN.md` (Appendix A — Notion DB schemas)

**Goal**: Produce docs that enable Ghislain to create Notion DBs with zero ambiguity, and provide a field mapping guide for Folk CSV → Notion import.

**Deliverables** (all in `notion-crm/`):

1. `schemas.md` — Exact Notion property specs for all 4 databases:
   - **Contacts**: Name (title), Email (email), Company (relation→Companies), Status (select: Lead/Prospect/Active/Churned/Archived), PACTS score (formula or number), Source (select), Phone (phone), LinkedIn (url), Last contact (date), Notes (text)
   - **Companies**: Company name (title), Industry (select), Size (select: 1–10/11–50/51–200/200+), Website (url), Country (select), Contacts (relation→Contacts), Active deals (relation→Deals), Notes (text)
   - **Deals / Pipeline**: Deal name (title), Company (relation→Companies), Contact (relation→Contacts), Stage (select: Discovery/Proposal/Negotiation/Won/Lost), Value (number, €), Probability % (number), Expected close (date), Interactions (relation→Interactions), Notes (text)
   - **Interactions**: Title (title), Type (select: Email/Call/Meeting/LinkedIn/Other), Date (date), Contact (relation→Contacts), Deal (relation→Deals), Direction (select: Inbound/Outbound), Summary (text), Next action (text), Next action date (date)
   - Include: PACTS formula logic (if formula-based), select option colors/order recommendations

2. `import-guide.md` — Step-by-step Folk CSV export → Notion import:
   - Export steps from Folk UI
   - Field mapping table: Folk column → Notion property (+ transformation notes)
   - Data cleaning checklist (duplicates, empty emails, company normalization)
   - Notion CSV import steps
   - Post-import verification checklist

3. `README.md` — Overview of the Notion CRM setup (purpose, 4 DB structure, how to navigate)

**Commit messages**: use `docs:` prefix. Create PR to `v0.1.0` when done.

**Completion signal**: Update Session A row in this file to ✅ and add date.

---

## Session B — Brief (Phase 1: Lemlist MCP via n8n)

**Branch**: `feature/phase1-lemlist-mcp`
**Context files to read**: `SESSION-COORDINATION.md`, `lemlist-n8n/README.md`, `lemlist-n8n/setup.sh`, `/Productivity/CRM/ACTION-PLAN.md` (Phase 1 + Appendix B)

**Goal**: Ensure `lemlist-n8n/` docs are complete and production-ready. Add test checklist and coverage template.

**Deliverables** (in `lemlist-n8n/`):

1. Verify/update `README.md` — check for gaps, outdated steps, or missing info. Minor edits only; do not restructure.

2. `test-checklist.md` — Concrete test cases for after MCP registration in Claude Code:
   - Pre-flight: verify MCP connection (`list_campaigns` returns data)
   - Campaign operations: list, get details, get stats
   - Lead operations: search, add, update status, unsubscribe
   - Sequence operations: list, get schedule
   - Edge cases: empty campaign, invalid lead email, rate limiting behavior
   - Each test case: action / expected result / pass criteria

3. `coverage.md` — Appendix B template: 15 Lemlist operations × columns:
   - Operation name | Available via n8n MCP | Tested | Notes
   - Pre-filled operation list from Lemlist API: campaigns CRUD, leads CRUD, sequences, stats, webhooks, etc.

**Security reminder**: Document that bearer token (n8n MCP endpoint auth) belongs in Claude Code config, never in any file in this repo.

**Commit messages**: use `docs:` prefix. Create PR to `v0.1.0` when done.

**Completion signal**: Update Session B row in this file to ✅ and add date.

---

## Session C — Brief (Phase 2: Notion MCP)

**Branch**: `feature/phase2-notion-mcp`
**Context files to read**: `SESSION-COORDINATION.md`, `notion-crm/schemas.md` (from Session A — read after A completes, or use schema details from ACTION-PLAN Appendix A in the meantime), `/Productivity/CRM/ACTION-PLAN.md` (Phase 2)

**Goal**: Write Claude-ready prompt templates and interaction guide for the Notion CRM. Two sub-phases with a gate.

### Part 1 — Parallel (start immediately, no prerequisites)

1. `prompt-templates.md` — Claude prompt templates for common CRM operations:
   - Query contacts: filter by status, search by name/company
   - Create new contact (with company lookup)
   - Log interaction (link to contact + deal)
   - Update deal stage
   - Get pipeline overview (by stage, by probability)
   - Weekly digest prompt
   - Use `{{CONTACTS_DB_ID}}`, `{{COMPANIES_DB_ID}}`, `{{DEALS_DB_ID}}`, `{{INTERACTIONS_DB_ID}}` as placeholders

2. `mcp-guide.md` — Guide for how Claude should interact with Notion CRM:
   - DB structure overview (4 DBs, their relations)
   - Property names (exact, case-sensitive — copy from schemas.md)
   - Filter patterns for Notion MCP (filter by select, relation, date, text)
   - Pagination and sort patterns
   - Common gotchas (relation field lookups, formula fields are read-only, etc.)

**Part 1 completion signal**: Update "C Part 1" row to ✅ and commit Part 1 to branch.

### Part 2 — GATED (wait for Ghislain to confirm Notion DBs are live)

**Gate**: Orchestrator will signal Ghislain to provide DB IDs once Phase 0 databases are created (tasks 0.3–0.6 in PROGRESS.md). Ghislain passes DB IDs to Session C.

Once DB IDs received:
- Replace all `{{*_DB_ID}}` placeholders with real Notion DB IDs
- Run live tests via Notion MCP: query Contacts, create test contact, query Pipeline
- Document verified query patterns and any edge cases discovered
- Final commit + PR to `v0.1.0`

**Part 2 completion signal**: Update "C Part 2" row to ✅.

---

## Session D — Brief (Phase 1: Build Lemlist n8n Workflow)

**Branch**: `feature/phase1-lemlist-build`
**Worktree**: `.trees/session-d`

**Goal**: Build a custom n8n workflow that exposes 6 Lemlist operations as MCP tools, replacing the paid template #5233.

**Prerequisites** (must be met before Session D starts):
1. n8n API key generated (n8n Settings > API > Create API key)
2. Lemlist credentials created in n8n (n8n Credentials > Add Credential > Lemlist)
3. n8n Workflow Builder MCP registered in Claude Code (Option A), or n8n REST API URL/key available (Option B)

**Approach**: Test-driven, step-by-step. Each operation follows: create node > activate workflow > test via MCP > verify > document > next.

**Operations to build** (in order):
1. `list_campaigns` — `GET /api/campaigns`
2. `get_campaign_stats` — `GET /api/campaigns/{id}`
3. `create_lead` — `POST /api/campaigns/{id}/leads/{email}`
4. `get_lead` — `GET /api/campaigns/{id}/leads/{email}`
5. `delete_lead` — `DELETE /api/campaigns/{id}/leads/{email}`
6. `get_activities` — `GET /api/activities`

**Deliverables**:
- `lemlist-n8n/workflow.json` — Exported n8n workflow
- Updated `lemlist-n8n/coverage.md` — All 6 ops marked ✅ Tested

**Commit messages**: use `feat:` prefix. Create PR to `v0.1.0` when done.

**Completion signal**: Update Session D row in this file to ✅ and add date.

---

## Dependency Map

```
Session A ──── ✅ Done ─────────────────────────────────┐
                                                         ▼
Session B ──── ✅ Done ─────────────────────────────► Orchestrator syncs PROGRESS.md
                                                         ▲
Session C Part 1 ── ✅ Done ───────────────────────────┤
                                                         │
[Gate: Ghislain creates Notion DBs + provides IDs]      │
                                                         │
Session C Part 2 ── 🟡 Awaiting Interactions DB ───────┘

[Gate: n8n API key + Lemlist credential in n8n]
                         │
                         ▼
Session D ── ⬜ Planned ── Build Lemlist n8n workflow (6 ops)
                         │
                         ▼
Task 3 (manual) ── Register Lemlist MCP + run full test checklist
```

Sessions A, B, C Part 1 are complete.

Session C Part 2 depends on: Ghislain completing task 0.6 (Interactions DB created) AND providing DB ID.

Session D depends on: n8n API key generated + Lemlist credential created in n8n + builder MCP or REST access configured.

---

## Sync Protocol

Each session signals completion by editing **only its own status row** in the Session Registry table above:
- Change `⬜ Not started` to `✅ Done — Feb XX`
- Commit the change to the session's own feature branch

The orchestrator (this session) monitors the SESSION-COORDINATION.md file and:
1. Detects when sessions complete (via status rows)
2. Updates `/Productivity/CRM/PROGRESS.md` accordingly
3. Signals Ghislain when Phase 0 gate is ready for Session C Part 2

---

## Blocker Escalation

If a session encounters a blocker (missing info, ambiguous spec, external dependency):

1. Add a row to the Blockers table below
2. Commit the updated SESSION-COORDINATION.md to own branch
3. Do NOT stall — continue with any unblocked sub-tasks

### Active Blockers

| Date | Session | Blocker | Affects | Status |
|------|---------|---------|---------|--------|
| — | — | — | — | — |

---

## Orchestrator Notes

- Only the orchestrator writes to `PROGRESS.md` (at `/Productivity/CRM/PROGRESS.md`)
- Orchestrator checks SESSION-COORDINATION.md to track parallel session progress
- Phase 3 planning begins after all sessions signal complete and Ghislain validates Phase 0/1/2 outputs

## Worktree Infrastructure

All parallel sessions now run in isolated git worktrees. See `CLAUDE.md` for full setup instructions.

| Directory | Branch | Purpose |
|-----------|--------|---------|
| `.` (repo root) | `v0.1.0` | Orchestrator — coordination files only |
| `.trees/session-a` | `feature/phase0-notion-setup` | Session A workspace |
| `.trees/session-b` | `feature/phase1-lemlist-mcp` | Session B workspace |
| `.trees/session-c` | `feature/phase2-notion-mcp` | Session C workspace |
| `.trees/session-d` | `feature/phase1-lemlist-build` | Session D workspace (create when prerequisites met) |

**To resume Session C Part 2**: `cd .trees/session-c && claude` — provide the DB IDs below and ask it to replace placeholders and run live tests.

## Known Notion DB IDs

Collected Feb 18 via direct Notion MCP fetch. Use these to replace `{{*_DB_ID}}` placeholders in `notion-crm/prompt-templates.md`.

| Database | Notion DB ID | Status |
|----------|-------------|--------|
| Companies | `090be07e-34f7-4c30-a16a-f4a737182fa7` | ✅ Live |
| Contacts | `1c2d577a-a980-46a5-8482-87505e8a8757` | ✅ Live |
| Deals | `219c802c-bf01-4d92-871b-dcf0127acc35` | ✅ Live |
| Interactions | *(not created yet — task 0.6)* | ⬜ Pending |

Once Ghislain creates the Interactions DB, add its ID here and signal Session C to start Part 2.
