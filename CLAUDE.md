# alien-crm — Claude Code Instructions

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

## Worktree Setup — Parallel Sessions

Each Claude session runs in its own **git worktree** — an isolated directory with its own `HEAD` and staging index. This prevents shared-index conflicts and accidental cross-branch commits.

### Directory layout

```
alien-crm/               ← main worktree (orchestrator, stays on v0.1.0)
  .trees/
    session-a/           ← Session A (feature/phase0-notion-setup)
    session-b/           ← Session B (feature/phase1-lemlist-mcp)
    session-c/           ← Session C (feature/phase2-notion-mcp)
```

### Each session works exclusively in its own directory

- **Session A** → `cd .trees/session-a && claude`
- **Session B** → `cd .trees/session-b && claude`
- **Session C** → `cd .trees/session-c && claude`

**Never run git commands from the repo root** (`alien-crm/`) unless you are the orchestrator session on `v0.1.0`.

### Setting up worktrees for a new parallel run

```bash
# Orchestrator: from repo root, on v0.1.0
echo ".trees/" >> .gitignore
git worktree add .trees/session-a -b feature/<branch-a> v0.1.0
git worktree add .trees/session-b -b feature/<branch-b> v0.1.0
git worktree add .trees/session-c -b feature/<branch-c> v0.1.0
```

### Cleanup when sessions finish

```bash
git worktree remove .trees/session-a
git worktree remove .trees/session-b
git worktree remove .trees/session-c
git worktree prune
```

## Parallel Session Architecture

Three Claude sessions run in parallel to build out Phases 0–2:

| Session | Phase | Branch | Worktree | Owned files |
|---------|-------|--------|----------|-------------|
| **A** | Phase 0 — Notion CRM Setup | `feature/phase0-notion-setup` | `.trees/session-a` | `notion-crm/schemas.md`, `notion-crm/import-guide.md`, `notion-crm/README.md` |
| **B** | Phase 1 — Lemlist MCP via n8n | `feature/phase1-lemlist-mcp` | `.trees/session-b` | `lemlist-n8n/test-checklist.md`, `lemlist-n8n/coverage.md`, edits to `lemlist-n8n/README.md` |
| **C** | Phase 2 — Notion MCP | `feature/phase2-notion-mcp` | `.trees/session-c` | `notion-crm/prompt-templates.md`, `notion-crm/mcp-guide.md` |

See `SESSION-COORDINATION.md` for task details, dependency map, and sync protocol.

## Autonomous Operation Authorization

Sessions A, B, and C are fully trusted to operate autonomously within their own worktree scope. This means:

- Sessions may write code, docs, and config files **without asking for confirmation at each step**
- Sessions may **commit directly to their own feature branch** as they complete logical units of work
- Sessions do NOT need to ask before writing, editing, or committing files listed in their "Owned files" column

## Git Permissions

### Commit Process — MANDATORY

**Always use the `/commit` skill** instead of running `git commit` directly:

```
/commit
```

The `/commit` skill enforces a pre-commit checklist before every commit:
1. **Worktree context check** — warns if committing from the wrong directory
2. **Branch check** — refuses to commit to `main` or `v0.1.0`
3. **Test check** — runs `pytest tests/` if a `tests/` directory exists; blocks on failure
4. **File ownership scope check** — warns if staged files are outside session scope
5. **Documentation check** — flags missing docstrings, stale README
6. **Sensitive file check** — blocks if `.env`, secrets, or credentials are staged
7. **Selective staging** — stages specific files only, never `git add -A`
8. **Conventional commit message** — enforces format and bans AI references

### ALLOWED
- `git add <specific-file>` — stage specific files only (done by `/commit`)
- `/commit` — the only approved way to create commits
- `git push` — push own feature branch to origin
- `git status`, `git diff`, `git log` — read-only git operations

### FORBIDDEN
- `git commit` directly — use `/commit` instead
- `git push --force` — never
- `git reset --hard` — never
- `git commit --no-verify` — never
- `git add -A` or `git add .` — never (always stage specific files)
- Committing to `main` directly — never
- Committing to `v0.1.0` directly — never
- Committing `.env`, API keys, secrets, bearer tokens — never
- Running git commands from outside your assigned `.trees/session-X/` directory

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
alien-crm/
├── CLAUDE.md                         ← this file (orchestrator)
├── README.md                         ← project overview
├── SESSION-COORDINATION.md           ← orchestration state (orchestrator updates)
├── .trees/                           ← git worktrees (gitignored)
│   ├── session-a/
│   ├── session-b/
│   └── session-c/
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
