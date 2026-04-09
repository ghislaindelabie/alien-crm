# M1 Sprint Plan — Working Demo by Fri Feb 27

> **Status: COMPLETED** — All M1 tasks delivered. This document is historical reference.

**Created:** Feb 24, 2026
**Deadline:** Fri Feb 27, 2026 (Weekly Wrap-up demo)
**Status:** Complete

---

## M1 Definition of Done (from PROGRESS.md)

> All companies + contacts in Notion, Interactions DB live, active deals recreated, PR #5 merged, Lemlist MCP endpoint registered + tested, demo-ready for Weekly Wrap-up.

---

## Current State Assessment

### What's Done

| Item | Status | Date |
|------|--------|------|
| Folk CSV exports (45 companies + 7 contacts) | ✅ | Feb 23 |
| 3 Notion DBs live (Contacts, Companies, Deals) | ✅ | Feb 18 |
| Folk data imported into Notion (companies + contacts + notes) | ✅ | Feb 23 |
| 11 company pages enriched with Folk notes | ✅ | Feb 23 |
| Sessions A/B/C Part 1/D complete (all docs + Lemlist workflow) | ✅ | Feb 18 |
| PR #5 open (Lemlist n8n workflow — 6 ops) | ✅ | Feb 18 |
| Slack announcement (#sales-marketing) | ✅ | Feb 18 |

### What's Remaining

| # | Task | Type | Blocker? | Owner |
|---|------|------|----------|-------|
| **G1** | Verify Interactions DB status (see note below) | Manual | **CRITICAL — gates everything** | Ghislain |
| **G2** | Merge PR #5 (Lemlist workflow) | Manual | Gates Session F | Ghislain |
| **G3** | Register Lemlist MCP endpoint in Claude Code | Manual | Gates Session F | Ghislain |
| **G4** | Recreate active deals/pipeline in Notion | Manual | M1 gate | Ghislain + Olivier |
| **G5** | Reduce Folk to 1–2 seats | Manual | Not M1 blocker | Ghislain |
| **E1** | Replace `{{*_DB_ID}}` placeholders with real IDs | Session E | Needs G1 confirmed | Claude |
| **E2** | Verify Notion MCP access + run live tests | Session E | Needs G1 confirmed | Claude |
| **E3** | Create 5 missing company pages in Notion | Session E | None | Claude |
| **E4** | Update docs, commit, create PR | Session E | None | Claude |
| **F1** | Run Lemlist test checklist (12 tests) | Session F | Needs G2 + G3 | Claude |
| **F2** | Update coverage.md with test results | Session F | Needs F1 | Claude |
| **F3** | Document issues, commit, create PR | Session F | None | Claude |
| **H1** | Update SESSION-COORDINATION.md + clean up worktrees | Housekeeping | After E+F | Claude |

---

## CRITICAL: Interactions DB Discrepancy

**`db-ids.md` (on v0.1.0)** lists the Interactions DB as created:
- DB ID: `da15b9bb-df06-4e67-8dc0-8c35416f0ec3`
- Data Source ID: `517ad4c8-319b-40b2-8d78-5b9d6257b3db`

**But `PROGRESS.md` and `SESSION-COORDINATION.md`** still show task 0.6 as ⬜ Not done.

**Action required (G1):** Ghislain must verify:
1. Does the Interactions DB exist in Notion at the URL above?
2. Does it have the correct properties per `notion-crm/schemas.md`? (Subject, Type, Date, Direction, Contact, Deal, Summary, Priority, Action Type, Next Action, Next Action Date, Sender, Gmail Thread ID, Gmail Message ID)
3. If yes → 0.6 is done, Session E can proceed immediately
4. If no → create it using the schema, then Session E proceeds

---

## Parallel Session Architecture

```
                        ┌─────────────────────────────────────────────┐
                        │         MANUAL TASKS (Ghislain)             │
                        │                                             │
  Day 1 (Mon Feb 24)   │  G1: Verify Interactions DB ◄── FIRST!     │
          │             │  G2: Merge PR #5                            │
          │             │  G3: Register Lemlist MCP endpoint          │
          ▼             └──────────┬──────────────┬───────────────────┘
                                   │              │
              ┌────────────────────┘              └──────────────────┐
              ▼                                                      ▼
  ┌───────────────────────┐                          ┌──────────────────────────┐
  │  SESSION E             │                          │  SESSION F                │
  │  Notion MCP            │                          │  Lemlist MCP              │
  │  Finalization          │                          │  Testing                  │
  │                        │                          │                           │
  │  Prerequisites:        │                          │  Prerequisites:           │
  │  - G1 confirmed ✅     │                          │  - G2 PR #5 merged ✅     │
  │                        │                          │  - G3 MCP registered ✅   │
  │  E1: Replace DB ID     │                          │                           │
  │      placeholders      │                          │  F1: Run 12 test cases    │
  │  E2: Live Notion MCP   │                          │  F2: Update coverage.md   │
  │      tests             │                          │  F3: Document + commit    │
  │  E3: Create 5 missing  │                          │      + PR                 │
  │      company pages     │                          │                           │
  │  E4: Commit + PR       │                          │                           │
  └───────────────────────┘                          └──────────────────────────┘
              │                                                      │
              └──────────────────┬───────────────────────────────────┘
                                 ▼
                    ┌──────────────────────────┐
                    │  HOUSEKEEPING (H1)        │
                    │  Update coordination docs │
                    │  Clean up worktrees       │
                    │  Update PROGRESS.md       │
                    └──────────────────────────┘
                                 │
                                 ▼
                    ┌──────────────────────────┐
                    │  G4: Recreate deals       │
                    │  (Ghislain + Olivier)     │
                    │  Can happen any time      │
                    │  Mon–Wed this week        │
                    └──────────────────────────┘
```

### Parallelization Summary

| Session | Can start when | Independent of | Est. effort |
|---------|---------------|----------------|-------------|
| **E** (Notion MCP) | G1 confirmed | Session F | ~30 min |
| **F** (Lemlist MCP) | G2 + G3 done | Session E | ~30 min |
| **G4** (Deals) | Any time | Sessions E + F | ~1h (manual) |

**Sessions E and F are fully independent** — they can run in parallel once their prerequisites are met.

---

## Session E — Notion MCP Finalization

**Branch:** `feature/phase2-notion-mcp` (resume Session C Part 2)
**Worktree:** `.trees/session-c` (or create new if cleaned up)
**Prerequisites:** G1 confirmed (Interactions DB verified)

### Tasks

**E1 — Replace placeholders** (~5 min)
- In `notion-crm/prompt-templates.md`, replace all `{{*_DB_ID}}` with real IDs from `notion-crm/db-ids.md`:
  - `{{CONTACTS_DB_ID}}` → `1c2d577aa98046a5848287505e8a8757`
  - `{{COMPANIES_DB_ID}}` → `090be07e34f74c30a16af4a737182fa7`
  - `{{DEALS_DB_ID}}` → `219c802cbf014d92871bdcf0127acc35`
  - `{{INTERACTIONS_DB_ID}}` → `da15b9bbdf064e678dc08c35416f0ec3`

**E2 — Live Notion MCP tests** (~15 min)
- Verify Notion MCP is active (`/mcp` or equivalent)
- Query Contacts DB: list all contacts, filter by status "Lead"
- Query Companies DB: list all companies, filter by status "Prospect"
- Query Deals DB: list pipeline (should be empty until G4)
- Query Interactions DB: verify it responds (should be empty)
- Create a test contact → verify → delete
- Document any edge cases or issues in `mcp-guide.md`

**E3 — Create missing company pages** (~10 min)
- Create Notion company pages for 5 remaining Folk companies:
  - JOT Internet Media
  - Refractio
  - TEMS
  - Tessi
  - BnF / Gallica (Companies DB entry — currently only in Projects DB)
- Reference `folk-notes-archive.md` for historical context to populate Notes field
- Francisco Rodriguez is a contact, not a company — skip or add to Contacts DB

**E4 — Commit + PR**
- Commit updated `prompt-templates.md` + any `mcp-guide.md` changes
- If Session C Part 2 PR already exists, update it; otherwise create PR → `v0.1.0`

---

## Session F — Lemlist MCP Testing

**Branch:** `feature/phase1-lemlist-build` (same as PR #5) or new branch
**Prerequisites:** G2 (PR #5 merged) + G3 (MCP endpoint registered)

### Tasks

**F1 — Run test checklist** (~20 min)
- Follow `lemlist-n8n/test-checklist.md` — all 12 test cases:
  - T0: Pre-flight MCP connection check
  - T1: Campaign operations (list all, get stats)
  - T2: Lead operations (get, create test, delete test)
  - T3: Activity operations (by campaign, all)
  - T4: Edge cases (404s, invalid email, empty campaign)
- Record pass/fail for each test

**F2 — Update coverage.md**
- Mark all 6 priority ops as Tested ✅ or note failures
- Update any deferred ops status if relevant

**F3 — Document + commit + PR**
- Add test results summary to `lemlist-n8n/test-checklist.md`
- Commit to new feature branch (since PR #5 will have been merged)
- Create PR → `v0.1.0`

---

## Manual Tasks — Ghislain's Checklist

### G1: Verify Interactions DB (FIRST — gates Session E)
```
1. Open https://www.notion.so/da15b9bbdf064e678dc08c35416f0ec3
2. Check it exists and has correct properties:
   Subject (title), Type (select), Date (date), Direction (select),
   Contact (relation), Deal (relation), Summary (rich_text),
   Priority (select), Action Type (select), Next Action (text),
   Next Action Date (date), Sender (email), Gmail Thread ID (text),
   Gmail Message ID (text)
3. If OK → tell Claude "0.6 confirmed, start Session E"
4. If not → create DB using schema from notion-crm/schemas.md
```

### G2: Merge PR #5
```
gh pr merge 5 --merge
```

### G3: Register Lemlist MCP endpoint
```
claude mcp add lemlist -- npx mcp-remote \
  "https://<your-n8n-instance>/mcp/lemlist-mcp-server/sse" \
  --header "Authorization: Bearer <n8n-bearer-token>"
```
(Get the exact URL from n8n UI → Workflows → lemlist-mcp-server → MCP Server Trigger node)

### G4: Recreate active deals (with Olivier)
- Open deals only — use QUICK-REFERENCE.md for deal context
- Priority deals to create:
  - **BnF / Gallica** — contract near-closing
  - **SAGE Publishing** — 150–200k EUR pilot
  - **Mediawan** — stakeholder meeting to schedule
  - **Legal Data Space** — €5k + 25% rev share (already signed but track in pipeline)
  - **Techniques de l'Ingénieur** — 25k commitment
- Use PACTS scoring from `notion-crm/schemas.md` for each deal

### G5: Reduce Folk seats (not M1 blocker — do this week)
- Keep 1–2 seats as fallback during experiment
- Do NOT cancel until M2 validated

---

## Suggested Timeline

| When | What | Who |
|------|------|-----|
| **Mon Feb 24 AM** | G1: Verify Interactions DB | Ghislain |
| **Mon Feb 24 AM** | G2: Merge PR #5 | Ghislain |
| **Mon Feb 24 AM** | G3: Register Lemlist MCP | Ghislain |
| **Mon Feb 24** | **Session E** (Notion MCP) — runs after G1 | Claude |
| **Mon Feb 24** | **Session F** (Lemlist MCP) — runs after G2+G3 | Claude |
| **Mon–Wed** | G4: Recreate deals with Olivier | Ghislain + Olivier |
| **Wed Feb 26** | H1: Housekeeping — update all tracking docs | Claude |
| **Thu Feb 27** | Final check — all M1 items green | Ghislain |
| **Fri Feb 28** | Demo at Weekly Wrap-up | Ghislain |

---

## Testing Architecture

### Test Pyramid

```
        ┌────────────────┐
        │   E2E (3)      │  Cross-system: Notion + Lemlist together
        │   Coordinator   │  tests/integration/test_e2e_workflows.py
        ├────────────────┤
        │ Integration     │  Live API tests per system
        │ (25+)           │  tests/integration/test_notion_crud.py
        │ Coordinator     │  tests/integration/test_lemlist_api.py
        ├────────────────┤
        │ Unit (39+)      │  Schema/config validation, no API calls
        │ Sessions E+F    │  tests/unit/test_notion_schemas.py
        │                 │  tests/unit/test_lemlist_workflow.py
        └────────────────┘
```

### Running Tests

```bash
# Unit tests only (no credentials needed, fast)
source .venv/bin/activate
pytest tests/unit/ -v

# Integration tests (requires .env with API keys)
pytest tests/integration/ -v -m integration

# E2E tests
pytest tests/integration/test_e2e_workflows.py -v -m e2e

# Everything
pytest tests/ -v --cov

# By system
pytest -m notion -v
pytest -m lemlist -v
```

### Current Coverage (post-infra setup)

| Layer | Tests | Status | Owner |
|-------|-------|--------|-------|
| Unit — Notion schemas | 19 | ✅ 19 passed | Coordinator |
| Unit — Lemlist workflow | 20 | ⏳ Skipped (needs PR #5 merge) | Coordinator |
| Integration — Notion CRUD | 18 | ⬜ Needs .env | Coordinator |
| Integration — Lemlist API | 10 | ⬜ Needs .env | Coordinator |
| E2E — Cross-system | 4 | ⬜ Needs both | Coordinator |

### Session Test Requirements

**Session E must:**
- Extend `tests/unit/test_notion_schemas.py` with prompt template validation
- Add unit tests verifying placeholders are replaced (after E1)
- Run `pytest tests/ -m notion -v` and report results
- All unit tests must pass before PR

**Session F must:**
- Extend `tests/unit/test_lemlist_workflow.py` if additional checks needed
- Run `pytest tests/ -m lemlist -v` and report results
- All unit tests must pass before PR (workflow.json must be on branch)

---

## Post-M1: Phase 3 Readiness

Once M1 is complete, Phase 3 (n8n sync workflows) can start immediately:
- 3.1: Lemlist reply → update Notion + Slack alert (Priority #1)
- 3.2: Lemlist bounce/unsub → mark in Notion
- 3.3: New deal in Notion → trigger Lemlist sequence (Priority #2)

These all require working Notion MCP + Lemlist MCP, which M1 delivers.
