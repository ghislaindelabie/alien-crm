# Lemlist n8n Workflow — Build Plan

> **Status: COMPLETED** — Workflow built and deployed (ID: nv32Lo6PQu1U3ZJ1). This plan is historical reference.

**Owner**: Session D (`feature/phase1-lemlist-build`)
**Goal**: Build a custom n8n workflow that exposes 6 Lemlist operations as MCP tools.
**Context**: Template #5233 was paid ($9.99) — we build a custom workflow instead, using HTTP Request nodes calling the Lemlist API directly.

---

## Prerequisites (must be met before starting)

Before Session D begins, Ghislain/Leo must:

1. **Generate an n8n API key**: n8n Settings > API > Create API key
2. **Create Lemlist credentials in n8n**: n8n Credentials > Add Credential > Lemlist > Enter API key
3. **Note the Lemlist credential ID** (visible in n8n URL when editing the credential)
4. **Provide access** via one of the build options below

---

## Build Options (choose one)

### Option A: n8n Workflow Builder MCP (Recommended)

Install [`@makafeli/n8n-workflow-builder`](https://github.com/makafeli/n8n-workflow-builder) — a community MCP that exposes tools for managing n8n workflows (`create_workflow`, `update_workflow`, `activate_workflow`, `execute_workflow`, etc.).

```bash
claude mcp add n8n-builder \
  -- npx @makafeli/n8n-workflow-builder \
  --n8n-host "https://your-n8n.com" \
  --n8n-api-key "your-api-key"
```

**Pros**: Full TDD cycle — create workflow, test it, iterate. Most ergonomic.
**Cons**: Community package. Cannot manage credentials (Lemlist API key must be set up manually in n8n first).

### Option B: n8n REST API via curl

Use n8n's [REST API](https://docs.n8n.io/api/) directly via `curl`:
- `POST /api/v1/workflows` — create workflow
- `PUT /api/v1/workflows/{id}` — update workflow
- `POST /api/v1/workflows/{id}/activate` — activate
- `GET /api/v1/workflows` — list workflows

Requires `N8N_API_URL` and `N8N_API_KEY` as env vars or passed to curl.

**Pros**: No extra MCP to install. Same TDD capability.
**Cons**: More verbose (raw JSON payloads in curl commands).

### Option C: Generate Workflow JSON + Manual Import (Fallback)

Generate the complete n8n workflow JSON file (`lemlist-n8n/workflow.json`), and Ghislain imports it via the n8n UI.

**Pros**: Works offline. No API access needed.
**Cons**: No live testing during build. Manual import step.

---

## Scope — 6 Operations

| # | Operation | MCP Tool Name | Lemlist API Endpoint | HTTP Method |
|---|-----------|---------------|---------------------|-------------|
| 1 | List all campaigns | `list_campaigns` | `GET /api/campaigns` | GET |
| 2 | Get campaign stats | `get_campaign_stats` | `GET /api/campaigns/{campaignId}` | GET |
| 3 | Create a lead | `create_lead` | `POST /api/campaigns/{campaignId}/leads/{email}` | POST |
| 4 | Get a lead | `get_lead` | `GET /api/campaigns/{campaignId}/leads/{email}` | GET |
| 5 | Delete a lead | `delete_lead` | `DELETE /api/campaigns/{campaignId}/leads/{email}` | DELETE |
| 6 | Get all activities | `get_activities` | `GET /api/activities` | GET |

Enrichment, unsubscribe list, and team operations are **out of scope** — can be added later by creating additional HTTP Request nodes.

---

## Lemlist API Authentication

All Lemlist API calls use the `--api-key` query parameter or the `Authorization` header:

```
Authorization: Bearer <LEMLIST_API_KEY>
```

The API key is stored as a Lemlist credential in n8n. Each HTTP Request node should reference this credential for authentication.

**Base URL**: `https://api.lemlist.com`

---

## Workflow Architecture

```
MCP Server Trigger (entry point, Bearer Auth)
    |
    +-- Tool: list_campaigns
    |     HTTP Request: GET https://api.lemlist.com/api/campaigns
    |
    +-- Tool: get_campaign_stats
    |     HTTP Request: GET https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId') }}
    |
    +-- Tool: create_lead
    |     HTTP Request: POST https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId') }}/leads/{{ $fromAI('email') }}
    |     Body: { "firstName": ..., "lastName": ..., "companyName": ... }
    |
    +-- Tool: get_lead
    |     HTTP Request: GET https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId') }}/leads/{{ $fromAI('email') }}
    |
    +-- Tool: delete_lead
    |     HTTP Request: DELETE https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId') }}/leads/{{ $fromAI('email') }}
    |
    +-- Tool: get_activities
          HTTP Request: GET https://api.lemlist.com/api/activities
```

Each HTTP Request node is connected to the MCP Server Trigger as a **tool**. The trigger routes incoming MCP tool calls to the correct node based on tool name.

---

## Build Steps — Test-Driven, One at a Time

### Step 0: Scaffold the workflow

Create a new n8n workflow with:
- **Name**: "Lemlist MCP Server"
- **MCP Server Trigger** node as entry point
- Bearer Auth configured on the trigger

**Test**: Register the MCP endpoint in Claude Code. Verify connection works (no tools yet, but no errors).

```bash
claude mcp add lemlist \
  -- npx mcp-remote \
  "<MCP_URL>" \
  --header "Authorization: Bearer <MCP_BEARER_TOKEN>"
```

### Steps 1–6: Build each operation

For each operation (in order from the scope table above):

1. **Add an HTTP Request node** to the workflow:
   - Set HTTP method + URL matching the Lemlist API endpoint
   - Configure Lemlist credential for authentication
   - Map input parameters from MCP tool inputs using `$fromAI()` expressions
   - Set appropriate tool name and description for clean MCP naming
2. **Connect** the node to the MCP Server Trigger as a tool
3. **Update + activate** the workflow
4. **Test** via Claude Code prompt (see test prompts below)
5. **Verify** the response matches expectations
6. **Mark** as tested in `coverage.md`
7. **Proceed** to the next operation only after the current one passes

### Step 7: Export and commit

1. Export the final workflow JSON from n8n (via API: `GET /api/v1/workflows/{id}`)
2. Save as `lemlist-n8n/workflow.json`
3. Final pass through `coverage.md` — all 6 marked ✅ Tested
4. Commit and create PR to `v0.1.0`

---

## Test Prompts (for verification during build)

Use these prompts in Claude Code to verify each operation after building it:

| Operation | Test prompt |
|-----------|------------|
| `list_campaigns` | "List my Lemlist campaigns" |
| `get_campaign_stats` | "Show me stats for campaign [ID from list]" |
| `create_lead` | "Add a test lead mcp-test@example.com to campaign [ID], first name Test, last name Lead" |
| `get_lead` | "Get details for lead mcp-test@example.com in campaign [ID]" |
| `delete_lead` | "Delete lead mcp-test@example.com from campaign [ID]" |
| `get_activities` | "Show me recent Lemlist activities" |

Full test checklist with edge cases: see `test-checklist.md`.

---

## n8n Node Configuration Details

### MCP Server Trigger node
- **Authentication**: Bearer Auth
- **Token**: Generate a strong random token (this becomes `MCP_BEARER_TOKEN`)
- The node provides the MCP endpoint URL (SSE or HTTP Streamable)

### HTTP Request tool nodes (each operation)

Common settings for all nodes:
- **Authentication**: Use n8n's Lemlist credential (pre-configured by Ghislain)
- **Response format**: JSON
- **On error**: Continue (so MCP returns the error message to Claude rather than failing silently)

#### 1. list_campaigns
- **Tool name**: `list_campaigns`
- **Tool description**: "List all Lemlist campaigns with their IDs, names, and status"
- **Method**: GET
- **URL**: `https://api.lemlist.com/api/campaigns`
- **Parameters**: None

#### 2. get_campaign_stats
- **Tool name**: `get_campaign_stats`
- **Tool description**: "Get details and statistics for a specific Lemlist campaign"
- **Method**: GET
- **URL**: `https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId', 'The campaign ID') }}`
- **Parameters**: `campaignId` (from AI)

#### 3. create_lead
- **Tool name**: `create_lead`
- **Tool description**: "Add a new lead to a Lemlist campaign"
- **Method**: POST
- **URL**: `https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId', 'The campaign ID') }}/leads/{{ $fromAI('email', 'The lead email address') }}`
- **Body (JSON)**: `{ "firstName": "{{ $fromAI('firstName', 'First name', true) }}", "lastName": "{{ $fromAI('lastName', 'Last name', true) }}", "companyName": "{{ $fromAI('companyName', 'Company name', true) }}" }`
- Note: `true` on `$fromAI` marks the parameter as optional

#### 4. get_lead
- **Tool name**: `get_lead`
- **Tool description**: "Get details for a specific lead in a Lemlist campaign"
- **Method**: GET
- **URL**: `https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId', 'The campaign ID') }}/leads/{{ $fromAI('email', 'The lead email address') }}`

#### 5. delete_lead
- **Tool name**: `delete_lead`
- **Tool description**: "Remove a lead from a Lemlist campaign"
- **Method**: DELETE
- **URL**: `https://api.lemlist.com/api/campaigns/{{ $fromAI('campaignId', 'The campaign ID') }}/leads/{{ $fromAI('email', 'The lead email address') }}`

#### 6. get_activities
- **Tool name**: `get_activities`
- **Tool description**: "List all recent Lemlist activities (sends, opens, clicks, replies, bounces)"
- **Method**: GET
- **URL**: `https://api.lemlist.com/api/activities`
- **Parameters**: None (optionally filter by `campaignId` query param if needed later)

---

## Deliverables

| File | Description |
|------|-------------|
| `lemlist-n8n/workflow.json` | Exported n8n workflow (NEW) |
| `lemlist-n8n/coverage.md` | Updated: all 6 ops marked ✅ Tested |

---

## References

- [Lemlist API docs](https://developer.lemlist.com/)
- [n8n MCP Server Trigger docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger/)
- [n8n HTTP Request node docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)
- [n8n Workflow Builder MCP](https://github.com/makafeli/n8n-workflow-builder)
- [n8n REST API docs](https://docs.n8n.io/api/)
- [n8n $fromAI() expressions](https://docs.n8n.io/advanced-ai/examples/using-sub-nodes-with-ai/)
