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

## Testing

Run the test suite before every commit:

```bash
# Unit tests (no credentials needed)
python -m pytest tests/unit/ -v --tb=short

# Full suite (requires .env with API credentials)
python -m pytest tests/ -v --tb=short
```

CI runs unit tests automatically on every PR.

## Git Permissions

### Commit Process — MANDATORY

**Always use the `/commit` skill** instead of running `git commit` directly:

```
/commit
```

The `/commit` skill enforces a pre-commit checklist before every commit:
1. **Branch check** — refuses to commit to `main` or `v0.1.0`
2. **Test check** — runs `pytest tests/` if a `tests/` directory exists; blocks on failure
3. **Sensitive file check** — blocks if `.env`, secrets, or credentials are staged
4. **Selective staging** — stages specific files only, never `git add -A`
5. **Conventional commit message** — enforces format and bans AI references

### ALLOWED
- `git add <specific-file>` — stage specific files only (done by `/commit`)
- `/commit` — the only approved way to create commits
- `git push` — push own feature branch to origin
- `git status`, `git diff`, `git log` — read-only git operations

### FORBIDDEN
- `git commit` directly — use `/commit` instead
- `git push --force` — never (except `--force-with-lease` during rebase)
- `git reset --hard` — never
- `git commit --no-verify` — never
- `git add -A` or `git add .` — never (always stage specific files)
- Committing to `main` directly — never
- Committing to `v0.1.0` directly — never
- Committing `.env`, API keys, secrets, bearer tokens — never

### PR Policy
PRs target `v0.1.0`. **Ghislain reviews and merges PRs manually.**
No session may merge its own PR.

## Language Policy

- **Code, comments, docstrings**: English
- **Commit messages**: English, conventional commit format (`feat:`, `fix:`, `docs:`, `chore:`, etc.)
- **Documentation files**: English
- **NEVER** mention "Claude", "AI", "LLM", or "assistant" in commit messages or PR descriptions

## Security

- **Never** commit `.env`, `.env.*`, API keys, Lemlist API key, n8n bearer token, or any credentials
- Bearer tokens and API keys belong in Claude Code config (`claude mcp add` — not in files)
- The `.gitignore` covers `.env`, `.env.*`, `.claude/`, and `.trees/`

## Repo Structure

```
alien-crm/
├── CLAUDE.md                              ← this file
├── README.md                              ← project overview, setup, architecture
├── pyproject.toml                         ← project config + test dependencies
├── .github/workflows/tests.yml            ← CI (unit tests on PRs)
│
├── notion-crm/                            ← Notion CRM docs
│   ├── README.md                          ← overview + setup sequence
│   ├── schemas.md                         ← DB property specs
│   ├── db-ids.md                          ← database + data source IDs
│   ├── import-guide.md                    ← Folk CSV → Notion migration
│   ├── prompt-templates.md                ← Claude prompt templates
│   └── mcp-guide.md                       ← filter patterns + query guide
│
├── lemlist-n8n/                           ← Lemlist MCP via n8n
│   ├── README.md                          ← setup guide
│   ├── workflow.json                      ← n8n workflow (6 tool nodes)
│   ├── setup.sh                           ← MCP registration helper
│   ├── test-checklist.md                  ← manual verification checklist
│   ├── coverage.md                        ← operation coverage (6/6 tested)
│   └── N8N_API_LEARNINGS.md               ← Lemlist API behavior docs
│
├── tests/                                 ← automated test suite
│   ├── conftest.py                        ← shared fixtures
│   ├── unit/                              ← no API credentials needed
│   │   ├── test_notion_schemas.py
│   │   ├── test_lemlist_workflow.py
│   │   └── test_prompt_templates.py
│   └── integration/                       ← requires .env credentials
│       ├── test_notion_crud.py
│       ├── test_lemlist_api.py
│       └── test_e2e_workflows.py
│
├── SESSION-COORDINATION.md                ← parallel session history (reference)
└── M1_SPRINT_PLAN.md                      ← M1 sprint plan (reference)
```

## Parallel Sessions (for future use)

When running parallel Claude sessions, use git worktrees for isolation:

```bash
# Create worktrees from v0.1.0
git worktree add .trees/session-a -b feature/<branch-a> v0.1.0
git worktree add .trees/session-b -b feature/<branch-b> v0.1.0

# Each session works in its own directory
cd .trees/session-a && claude

# Cleanup
git worktree remove .trees/session-a
git worktree prune
```

`.trees/` and `.claude/` are gitignored.
