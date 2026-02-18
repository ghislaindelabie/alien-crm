# mcp-crm-integrations

MCP integration hub for Alien Intelligence's CRM and outreach stack.

## Stack

| Tool | Role | MCP Access |
|------|------|-----------|
| **Notion** | CRM (Contacts, Companies, Deals, Interactions) | Native Notion MCP in Claude Code |
| **Lemlist** | Outreach engine (email sequences, leads) | n8n MCP Server Trigger (`lemlist-n8n/`) |
| **n8n** | Automation layer: MCP server + sync workflows | Hosts Lemlist MCP endpoint |

## Architecture

```
Claude Code
├── Notion MCP (native)  →  Notion CRM databases
└── n8n MCP (via mcp-remote)
        └── Lemlist MCP Server Trigger
                └── Lemlist API
```

Claude operates as CRM orchestrator: querying contacts, logging interactions, managing pipeline, and triggering outreach sequences — all from the same Claude Code session.

## Directory Structure

```
mcp-crm-integrations/
├── CLAUDE.md                    # Session permissions & project context
├── SESSION-COORDINATION.md      # Parallel session orchestration state
├── lemlist-n8n/
│   ├── README.md                # Setup: import n8n template, register MCP in Claude Code
│   ├── setup.sh                 # Helper script for Claude Code config
│   ├── test-checklist.md        # Test cases after MCP registration
│   └── coverage.md              # Lemlist operations coverage tracker
└── notion-crm/
    ├── README.md                # Notion CRM overview
    ├── schemas.md               # Exact DB property specs (all 4 databases)
    ├── import-guide.md          # Folk CSV → Notion import guide
    ├── prompt-templates.md      # Claude prompt templates for CRM operations
    └── mcp-guide.md             # Filter patterns and query guide for Claude
```

## Setup

### 1. Notion MCP

Notion MCP is available natively in Claude Code when logged into the Notion workspace. Verify with:

```
/mcp
```

### 2. Lemlist MCP via n8n

See `lemlist-n8n/README.md` for step-by-step setup.

Summary:
1. Import n8n workflow template #5233
2. Configure Lemlist API credentials in n8n
3. Activate workflow, copy the MCP endpoint URL
4. Register in Claude Code: `claude mcp add lemlist-n8n npx mcp-remote <endpoint-url>`

## Parallel Session Structure

Three Claude sessions are building out Phases 0–2 in parallel:

| Session | Scope | Branch |
|---------|-------|--------|
| **A** | Notion DB schemas + Folk import guide | `feature/phase0-notion-setup` |
| **B** | Lemlist MCP docs + test checklist | `feature/phase1-lemlist-mcp` |
| **C** | Notion MCP prompt templates + query guide | `feature/phase2-notion-mcp` |

Track progress in `SESSION-COORDINATION.md`.

## Branch Strategy

```
main (protected)
  └── v0.1.0
        ├── feature/repo-restructure
        ├── feature/phase0-notion-setup
        ├── feature/phase1-lemlist-mcp
        └── feature/phase2-notion-mcp
```

All PRs target `v0.1.0`. Ghislain reviews and merges manually.

## Related Docs

- `/Productivity/CRM/ACTION-PLAN.md` — Full migration plan
- `/Productivity/CRM/PROGRESS.md` — Phase-by-phase progress tracker
