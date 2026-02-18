# mcp-crm-integrations — Claude Code Instructions

## Project Context

This repo is the integration hub for Alien Intelligence's CRM stack:

| Tool | Role |
|------|------|
| **Notion** | CRM: Contacts, Companies, Deals/Pipeline, Interactions |
| **Lemlist** | Outreach engine (1–2 seats). MCP-accessible via n8n |
| **n8n** | Automation layer: MCP Server Trigger + sync workflows |
| **Claude Code** | Orchestrator + CRM operator (Notion MCP + Lemlist MCP via n8n) |

Folk CRM is deprecated from this stack (API requires premium not subscribed).
The git history preserves the Folk MCP server code for reference.

## Parallel Session Architecture

Three Claude sessions run in parallel to build out Phases 0–2:

| Session | Phase | Branch | Owned files |
|---------|-------|--------|-------------|
| **A** | Phase 0 — Notion CRM Setup | `feature/phase0-notion-setup` | `notion-crm/schemas.md`, `notion-crm/import-guide.md`, `notion-crm/README.md` |
| **B** | Phase 1 — Lemlist MCP via n8n | `feature/phase1-lemlist-mcp` | `lemlist-n8n/test-checklist.md`, `lemlist-n8n/coverage.md`, edits to `lemlist-n8n/README.md` |
| **C** | Phase 2 — Notion MCP | `feature/phase2-notion-mcp` | `notion-crm/prompt-templates.md`, `notion-crm/mcp-guide.md` |

See `SESSION-COORDINATION.md` for task details, dependency map, and sync protocol.

## Autonomous Operation Authorization

Sessions A, B, and C are fully trusted to operate autonomously within their own feature branch scope. This means:

- Sessions may write code, docs, and config files **without asking for confirmation at each step**
- Sessions may **commit directly to their own feature branch** as they complete logical units of work
- Sessions do NOT need to ask before writing, editing, or committing files listed in their "Owned files" column

## Git Permissions

### ALLOWED
- `git add <specific-file>` — stage specific files only
- `git commit` — commit to own feature branch
- `git push` — push own feature branch to origin
- `git checkout -b <branch>` — create own feature branch
- `git status`, `git diff`, `git log` — read-only git operations

### FORBIDDEN
- `git push --force` — never
- `git reset --hard` — never
- `git commit --no-verify` — never
- `git add -A` or `git add .` — never (always stage specific files)
- Committing to `main` directly — never
- Committing to `v0.1.0` directly — never
- Committing `.env`, API keys, secrets, bearer tokens — never

### PR Policy
Sessions create PRs targeting `v0.1.0`. **Ghislain reviews and merges PRs manually.**
No session may merge its own PR.

## Language Policy

- **Code, comments, docstrings**: English
- **Commit messages**: English, conventional commit format (`feat:`, `fix:`, `docs:`, `chore:`, etc.)
- **Documentation files**: English
- **NEVER** mention "Claude", "AI", "LLM", or "assistant" in commit messages or PR descriptions

## Security

- **Never** commit `.env`, `.env.*`, API keys, Lemlist API key, n8n bearer token, or any credentials
- Bearer tokens and API keys belong in Claude Code config (`claude mcp add` — not in files)
- The `.gitignore` already covers `.env` and `.env.*`

## Repo Structure

```
mcp-crm-integrations/
├── CLAUDE.md                         ← this file (orchestrator)
├── README.md                         ← project overview
├── SESSION-COORDINATION.md           ← orchestration state (orchestrator updates)
├── lemlist-n8n/
│   ├── README.md                     ← setup guide (Session B verifies)
│   ├── setup.sh                      ← unchanged
│   ├── test-checklist.md             ← Session B
│   └── coverage.md                   ← Session B
└── notion-crm/
    ├── README.md                     ← Session A
    ├── schemas.md                    ← Session A
    ├── import-guide.md               ← Session A
    ├── prompt-templates.md           ← Session C
    └── mcp-guide.md                  ← Session C
```
