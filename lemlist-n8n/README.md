# Lemlist MCP Server via n8n

Exposes Lemlist operations as MCP tools using n8n's [MCP Server Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger/) node and a custom workflow built with HTTP Request nodes calling the Lemlist API directly.

This workflow covers **6 priority operations**. See `coverage.md` for the full operation list and expansion plan.

## Available Operations (6 tools)

### Campaign Management
- **List all campaigns** — `GET /api/campaigns`
- **Get campaign stats** — `GET /api/campaigns/{id}`

### Lead Management
- **Create a lead** — `POST /api/campaigns/{id}/leads/{email}`
- **Get a lead** — `GET /api/campaigns/{id}/leads/{email}`
- **Delete a lead** — `DELETE /api/campaigns/{id}/leads/{email}`

### Activity
- **Get all activities** — `GET /api/activities`

## Setup

### Prerequisites

- n8n instance running (self-hosted or cloud)
- Lemlist API key (lemlist app > Settings > Integrations > API)
- n8n bearer token for MCP authentication

### Step 1: Create the Workflow

The workflow is built as a custom n8n workflow using HTTP Request nodes. Two approaches:

**Option A — Import from JSON (recommended):**
1. In n8n, go to **Workflows > Import from file**
2. Import `workflow.json` from this directory
3. The workflow contains an MCP Server Trigger + 6 HTTP Request tool nodes

**Option B — Build via n8n API:**
Session D builds the workflow programmatically using either the n8n Workflow Builder MCP or the n8n REST API. See the build plan in the project root for details.

### Step 2: Configure Lemlist Credentials in n8n

1. In n8n, go to **Credentials > Add Credential**
2. Search for **Lemlist**
3. Enter your Lemlist API key
4. Save and test the connection

### Step 3: Configure MCP Server Trigger Authentication

1. Open the workflow
2. Click on the **MCP Server Trigger** node
3. Under **Authentication**, choose **Bearer Auth**
4. Create a credential with a strong token (this becomes your `MCP_BEARER_TOKEN`)
5. Note the **MCP URL** displayed in the node (this is your `MCP_URL`)

### Step 4: Activate the Workflow

1. Toggle the workflow to **Active** (top-right)
2. The production MCP URL is now live

### Step 5: Register in Claude Code

```bash
# Replace with your actual values
claude mcp add lemlist \
  -- npx mcp-remote \
  "<MCP_URL>" \
  --header "Authorization: Bearer <MCP_BEARER_TOKEN>"
```

Example with actual URL pattern:
```bash
claude mcp add lemlist \
  -- npx mcp-remote \
  "https://your-n8n-instance.com/mcp/abc123-def456/sse" \
  --header "Authorization: Bearer your-secret-token-here"
```

### Step 6: Verify

In Claude Code, test with:
- "List my lemlist campaigns"
- "Get stats for campaign [ID]"
- "Show me recent activities"

See `test-checklist.md` for the full verification checklist.

## Architecture

```
Claude Code
    |
    +-- npx mcp-remote (stdio <-> SSE bridge)
    |
    +-- n8n MCP Server Trigger (SSE/HTTP endpoint)
    |       |
    |       +-- list_campaigns        GET /api/campaigns
    |       +-- get_campaign_stats    GET /api/campaigns/{id}
    |       +-- create_lead           POST /api/campaigns/{id}/leads/{email}
    |       +-- get_lead              GET /api/campaigns/{id}/leads/{email}
    |       +-- delete_lead           DELETE /api/campaigns/{id}/leads/{email}
    |       +-- get_activities        GET /api/activities
    |
    +-- Lemlist API (api.lemlist.com)
```

## Troubleshooting

### "Connection refused" or timeout
- Verify n8n is accessible from your machine
- Check the workflow is **Active** (not just saved)
- Use the **production URL**, not the test URL

### "401 Unauthorized"
- Check the bearer token matches exactly
- Verify the MCP Server Trigger node has authentication enabled

### Tools not appearing
- Ensure all HTTP Request tool nodes are connected to the MCP Server Trigger
- Re-activate the workflow after making changes

### n8n execution timeout
- n8n imposes a 5-minute timeout on MCP-triggered executions
- If a request takes too long, check Lemlist API status

## Security

**Never commit credentials to this repository.**

| Secret | Where it belongs |
|--------|-----------------|
| Lemlist API key | n8n Credentials store only |
| n8n MCP bearer token | Claude Code config only (`claude mcp add` via `setup.sh`) |
| n8n instance URL | Claude Code config only |

The `setup.sh` script passes the bearer token directly to `claude mcp add` as a command-line argument — it is stored in Claude Code's internal config and never written to any file in this repo. If you accidentally paste a token into a file, remove it and rotate the token immediately.

## References

- [n8n MCP Server Trigger docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger/)
- [Accessing n8n MCP server](https://docs.n8n.io/advanced-ai/accessing-n8n-mcp-server/)
- [Lemlist API docs](https://developer.lemlist.com/)
- [mcp-remote (npm)](https://www.npmjs.com/package/mcp-remote)
