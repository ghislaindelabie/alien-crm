# Lemlist MCP Server via n8n

Exposes Lemlist operations as MCP tools using n8n's [MCP Server Trigger](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger/) node and [workflow template #5233](https://n8n.io/workflows/5233-ai-agents-can-create-enrich-leads-with-this-lemlist-tool-mcp-server/).

## Available Operations (15 tools)

### Campaign Management
- **Get a campaign** — Fetch campaign details
- **Get all campaigns** — List all campaigns
- **Get campaign stats** — Campaign performance metrics

### Lead Management
- **Create a lead** — Add a lead to a campaign
- **Delete a lead** — Remove a lead from a campaign
- **Get a lead** — Fetch lead details
- **Unsubscribe a lead** — Unsubscribe from a campaign

### Activity
- **Get all activities** — List campaign activities

### Enrichment
- **Enrich a lead** — Enrich using email or LinkedIn URL
- **Enrich a person** — Enrich a person using email or LinkedIn URL
- **Get enrichment result** — Fetch completed enrichment data

### Unsubscribe List
- **Add to unsubscribe list** — Add email to global unsubscribe
- **Delete from unsubscribe list** — Remove email from unsubscribe
- **Get unsubscribed emails** — List all unsubscribed emails

### Team
- **Get team info** — Fetch team details

## Setup

### Prerequisites

- n8n instance running (self-hosted or cloud)
- Lemlist API key (lemlist app > Settings > Integrations > API)
- n8n bearer token for MCP authentication

### Step 1: Import the Workflow Template

1. In n8n, go to **Workflows > Import from URL**
2. Use template URL: `https://n8n.io/workflows/5233-ai-agents-can-create-enrich-leads-with-this-lemlist-tool-mcp-server/`
3. Or search for template **#5233** in the n8n template library

### Step 2: Configure Lemlist Credentials in n8n

1. In n8n, go to **Credentials > Add Credential**
2. Search for **Lemlist**
3. Enter your Lemlist API key
4. Save and test the connection

### Step 3: Configure MCP Server Trigger Authentication

1. Open the imported workflow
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
- "Get activities for the last campaign"
- "Show me unsubscribed emails"

## Architecture

```
Claude Code
    │
    ├── npx mcp-remote (stdio ↔ SSE bridge)
    │
    ├── n8n MCP Server Trigger (SSE/HTTP endpoint)
    │       │
    │       ├── Lemlist Tool: Get Campaign
    │       ├── Lemlist Tool: Create Lead
    │       ├── Lemlist Tool: Enrich Lead
    │       └── ... (15 operations total)
    │
    └── Lemlist API (api.lemlist.com)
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
- Ensure all Lemlist Tool nodes are connected to the MCP Server Trigger
- Re-activate the workflow after making changes

### n8n execution timeout
- n8n imposes a 5-minute timeout on MCP-triggered executions
- For long-running enrichment tasks, check results asynchronously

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
- [Template #5233](https://n8n.io/workflows/5233-ai-agents-can-create-enrich-leads-with-this-lemlist-tool-mcp-server/)
- [mcp-remote (npm)](https://www.npmjs.com/package/mcp-remote)
