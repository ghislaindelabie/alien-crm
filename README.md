# alien-crm

Integration hub for Alien Intelligence's CRM and outreach stack. Claude Code operates as the CRM orchestrator — querying contacts, managing pipeline, logging interactions, and triggering outreach sequences.

## Stack

| Tool | Role | Access method |
|------|------|--------------|
| **Notion** | CRM: Contacts, Companies, Deals/Pipeline, Interactions | Native Notion MCP (OAuth) |
| **Lemlist** | Outreach engine (email sequences, lead management) | n8n MCP Server via `mcp-remote` |
| **n8n** | Automation layer: hosts Lemlist MCP endpoint | Cloud instance |

## Architecture

```
Claude Code
├── Notion MCP (native OAuth)
│       └── 4 Notion databases (Contacts, Companies, Deals, Interactions)
│
└── Lemlist MCP (via mcp-remote → n8n SSE)
        └── n8n MCP Server Trigger
                └── 6 HTTP Request tool nodes → Lemlist API
```

### Notion CRM

Four linked databases with cross-DB relations:

```
Companies ◄──────── Contacts
    │                    │
    ▼                    ▼
Deals/Pipeline ◄── Interactions
```

- **PACTS scoring** on Deals: 5-dimension qualification (Pain, Authority, Capacity, Timeline, Strategic Fit), formula-computed ratings (HOT / WARM / COOL / DISQUALIFY)
- Full property specs in `notion-crm/schemas.md`, query patterns in `notion-crm/mcp-guide.md`
- Prompt templates for common operations in `notion-crm/prompt-templates.md`

### Lemlist MCP (6 operations)

Custom n8n workflow exposing Lemlist API via MCP Server Trigger:

| Operation | Endpoint | Tool name |
|-----------|----------|-----------|
| List campaigns | `GET /api/campaigns` | `list_campaigns` |
| Get campaign stats | `GET /api/campaigns/{id}` | `get_campaign_stats` |
| Create lead | `POST /api/campaigns/{id}/leads/{email}` | `create_lead` |
| Get lead | `GET /api/campaigns/{id}/leads/{email}` | `get_lead` |
| Delete lead | `DELETE /api/campaigns/{id}/leads/{email}` | `delete_lead` |
| Get activities | `GET /api/activities` | `get_activities` |

Setup guide in `lemlist-n8n/README.md`. API behavior quirks documented in `lemlist-n8n/N8N_API_LEARNINGS.md`.

## Project Structure

```
alien-crm/
├── README.md                              ← this file
├── OPERATIONS.md                          ← operational manual (day-to-day usage)
├── CLAUDE.md                              ← Claude Code session config
├── pyproject.toml                         ← project config + test dependencies
├── .github/workflows/tests.yml            ← CI: unit tests on PRs, integration on demand
│
├── notion-crm/                            ← Notion CRM documentation
│   ├── README.md                          ← overview + setup sequence
│   ├── schemas.md                         ← exact DB property specs (all 4 databases)
│   ├── db-ids.md                          ← database + data source IDs
│   ├── import-guide.md                    ← Folk CSV → Notion migration guide
│   ├── prompt-templates.md                ← ready-to-use Claude prompts for CRM ops
│   └── mcp-guide.md                       ← filter patterns, pagination, gotchas
│
├── lemlist-n8n/                           ← Lemlist MCP via n8n
│   ├── README.md                          ← setup guide (import workflow, register MCP)
│   ├── workflow.json                      ← n8n workflow export (6 tool nodes)
│   ├── setup.sh                           ← helper script for Claude Code MCP config
│   ├── test-checklist.md                  ← manual verification checklist
│   ├── coverage.md                        ← operation coverage tracker (6/6 tested)
│   ├── N8N_API_LEARNINGS.md               ← Lemlist API behavior documentation
│   └── BUILD_PLAN.md                      ← workflow build plan (historical)
│
├── tests/                                 ← automated test suite
│   ├── conftest.py                        ← shared fixtures (Notion client, Lemlist session)
│   ├── unit/                              ← no external deps required
│   │   ├── test_notion_schemas.py         ← schema doc validation (19 tests)
│   │   ├── test_lemlist_workflow.py        ← workflow.json structure (25 tests)
│   │   └── test_prompt_templates.py       ← DB ID placeholder validation (16 tests)
│   └── integration/                       ← requires API credentials
│       ├── test_notion_crud.py            ← Notion CRUD + schema + PACTS (27 tests)
│       ├── test_lemlist_api.py            ← Lemlist API operations (11 tests)
│       └── test_e2e_workflows.py          ← cross-system workflows (4 tests)
│
├── SESSION-COORDINATION.md                ← parallel session orchestration (historical)
└── M1_SPRINT_PLAN.md                      ← M1 milestone sprint plan (historical)
```

## Setup

### Prerequisites

- Python >= 3.11 (tested with 3.12)
- Claude Code with Notion MCP enabled (native OAuth)
- n8n cloud instance with Lemlist credentials
- Node.js (for `mcp-remote`)

### 1. Notion MCP

Available natively in Claude Code via OAuth. Verify:
```
/mcp
```

Database IDs and data source IDs are documented in `notion-crm/db-ids.md`.

### 2. Lemlist MCP via n8n

See `lemlist-n8n/README.md` for step-by-step setup:
1. Import `lemlist-n8n/workflow.json` into n8n
2. Configure Lemlist API credentials in n8n
3. Activate the workflow, copy the MCP endpoint URL
4. Register in Claude Code:
   ```bash
   claude mcp add lemlist -- npx mcp-remote "<MCP_URL>" --header "Authorization: Bearer <TOKEN>"
   ```

### 3. Test suite

```bash
# Create virtual environment and install test dependencies
uv venv .venv && source .venv/bin/activate
uv pip install -e ".[test]"

# Copy .env.example, fill in credentials
cp .env.example .env

# Run unit tests (no credentials needed)
python -m pytest tests/unit/ -v

# Run full suite (requires .env with API credentials)
python -m pytest tests/ -v
```

## Testing

### Test pyramid

| Layer | Tests | What it covers | Credentials needed |
|-------|-------|---------------|-------------------|
| **Unit** | 60 | Schema docs, workflow.json structure, DB ID validation | No |
| **Integration** | 42 | Live Notion CRUD, Lemlist API, PACTS formulas | Yes |
| **E2E** | 4 | Cross-system workflows (prospect lifecycle, deal pipeline) | Yes |

### CI (GitHub Actions)

- **Automatic**: unit tests run on every PR to `v0.1.0` and `main`
- **Manual**: integration tests via Actions > Tests > Run workflow (requires repo secrets)

### Running tests

```bash
python -m pytest tests/unit/ -v              # unit only (fast, no API)
python -m pytest tests/integration/ -v       # integration only
python -m pytest tests/ -v                   # full suite
python -m pytest tests/ -v -m notion         # Notion tests only
python -m pytest tests/ -v -m lemlist        # Lemlist tests only
```

## Technical Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | >= 8.0 | Test framework |
| `python-dotenv` | >= 1.0 | Load .env for test credentials |
| `notion-client` | >= 2.0 | Notion API client (v3 uses `data_sources.query()`) |
| `requests` | >= 2.31 | HTTP client for Lemlist API |
| `responses` | >= 0.25 | HTTP mocking for unit tests |
| `jsonschema` | >= 4.20 | Schema validation |

## Branch Strategy

```
main (protected)
  └── v0.1.0 (version branch)
        └── feature/* (PRs target v0.1.0)
```

All PRs target `v0.1.0`. Ghislain reviews and merges manually.

## Security

Credentials are **never** committed to the repository.

| Secret | Storage location |
|--------|-----------------|
| Notion API token (`ntn_*`) | `.env` (gitignored) + Claude Code OAuth |
| Lemlist API key | n8n Credentials store + `.env` (gitignored) |
| n8n MCP bearer token | Claude Code config (`claude mcp add`) |
| n8n MCP URL | Claude Code config |
