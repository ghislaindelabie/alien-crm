# n8n REST API — Learnings from Session D

Documented Feb 18, 2026. Read this before any future n8n API work.

## API Base

- **n8n instance**: hosted on Railway
- **API docs**: https://docs.n8n.io/api/
- **Auth header**: `X-N8N-API-KEY: <jwt-token>`

## Workflow CRUD — What Works

| Endpoint | Notes |
|----------|-------|
| `POST /api/v1/workflows` | Creates workflow. Do NOT include `active` (read-only). |
| `GET /api/v1/workflows/{id}` | Returns full workflow JSON including all node configs. |
| `PUT /api/v1/workflows/{id}` | Updates workflow. Only accepts: `name`, `nodes`, `connections`, `settings`. Rejects `versionId`, `staticData`, `pinData`, `createdAt`, `updatedAt`, `id`, `active`. Strip all other fields. |
| `POST /api/v1/workflows/{id}/activate` | Activates workflow. Returns full workflow with `active: true`. |
| `POST /api/v1/workflows/{id}/deactivate` | Deactivates workflow. |
| `GET /api/v1/workflows?limit=N` | Lists workflows. |

## Credentials API

- `GET /api/v1/credentials` returns **403 Forbidden** — this is expected security behavior.
- Cannot create, list, or modify credentials via API. Must be done in n8n UI.
- Workflow nodes reference credentials by internal n8n ID (e.g., `"id": "2Xq7j5BEuDXNY0Qg"`). Get this from the n8n UI URL when editing a credential.

## MCP Server Trigger — Configuration

Node type: `@n8n/n8n-nodes-langchain.mcpTrigger`

- **Required parameter**: `path` — determines the MCP endpoint URL. Without it, activation fails with "Missing or invalid required parameters".
- **Endpoint URL pattern**: `https://<n8n-host>/mcp/<path>/sse` (SSE mode)
- **Authentication**: Not configurable purely via API. The trigger supports Header Auth, but the credential must be created in n8n UI first. For initial builds, use no auth and add it manually later.
- **Webhook ID**: Set via `webhookId` field on the node (not in `parameters`).

## HTTP Request Tool Nodes

Node type: `@n8n/n8n-nodes-langchain.toolHttpRequest` (typeVersion: 1.1)

Key parameters:
```json
{
  "name": "tool_name",
  "description": "What this tool does — shown to the AI agent",
  "method": "GET|POST|DELETE",
  "url": "https://api.example.com/path",
  "authentication": "predefinedCredentialType",
  "nodeCredentialType": "lemlistApi",
  "options": {}
}
```

### Dynamic URLs with `$fromAI()`

For parameters that come from the AI agent:
```
"url": "=https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId', 'The campaign ID') }}"
```

- The `=` prefix marks it as an n8n expression.
- `$fromAI(key, description)` — key is the parameter name, description helps the AI understand what to provide.
- For POST body parameters, use `bodyParameters.parameters` array with `{"name": "...", "value": "={{ $fromAI(...) }}"}`.

### Connecting to MCP Trigger

Connections go FROM the tool TO the trigger:
```json
"connections": {
  "tool_name": {
    "ai_tool": [[{"node": "MCP Server Trigger", "type": "ai_tool", "index": 0}]]
  }
}
```

## Credential Reference in Nodes

```json
"credentials": {
  "lemlistApi": {
    "id": "<credential-id-from-n8n>",
    "name": "Lemlist account"
  }
}
```

The `name` is a display label. The `id` is the internal n8n credential ID — must match exactly.

## Common Pitfalls

1. **`active` field is read-only** — don't include it in POST/PUT bodies.
2. **PUT rejects extra properties** — strip everything except `name`, `nodes`, `connections`, `settings` before updating.
3. **MCP trigger needs `path` parameter** — empty parameters `{}` will prevent activation.
4. **Credentials API is locked** — always get credential IDs from the user, don't try to query for them.
5. **Shell quoting with JWT tokens** — JWTs contain dots and special chars. Always use script files or heredocs instead of inline curl with long tokens.
6. **Worktree file paths** — when working in a git worktree (`.trees/session-x/`), always use the worktree path for file writes, not the main repo root. The Write tool uses absolute paths — double-check they point to the correct worktree.

## Testing the MCP Endpoint

Quick smoke test (no MCP client needed):
```bash
curl -s --max-time 5 "https://<n8n-host>/mcp/<path>/sse" -H "Accept: text/event-stream"
```
Expected response:
```
event: endpoint
data: /mcp/<path>/messages?sessionId=<uuid>
```

If this responds, the MCP server is live. Full tool testing requires a registered MCP client (Claude Code).

## Workflow Export for Version Control

When exporting via `GET /api/v1/workflows/{id}`, strip internal metadata before committing:
- Keep: `name`, `nodes`, `connections`, `settings`
- Add a `meta` object with workflow ID and notes
- Remove: `id`, `createdAt`, `updatedAt`, `versionId`, `active`, `tags`
