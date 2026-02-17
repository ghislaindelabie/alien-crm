#!/usr/bin/env bash
# Register the Lemlist n8n MCP server in Claude Code
# Usage: ./setup.sh <MCP_URL> <MCP_BEARER_TOKEN>

set -euo pipefail

if [ $# -lt 2 ]; then
    echo "Usage: $0 <MCP_URL> <MCP_BEARER_TOKEN>"
    echo ""
    echo "  MCP_URL:          The MCP URL from your n8n MCP Server Trigger node"
    echo "                    (e.g., https://your-n8n.com/mcp/abc123/sse)"
    echo "  MCP_BEARER_TOKEN: The bearer token configured in n8n authentication"
    echo ""
    echo "Steps before running this script:"
    echo "  1. Import n8n template #5233 into your n8n instance"
    echo "  2. Configure Lemlist API credentials in n8n"
    echo "  3. Set up Bearer Auth on the MCP Server Trigger node"
    echo "  4. Activate the workflow"
    echo "  5. Copy the production MCP URL and bearer token"
    exit 1
fi

MCP_URL="$1"
MCP_BEARER_TOKEN="$2"

echo "Registering Lemlist MCP server in Claude Code..."
echo "  URL: ${MCP_URL}"
echo "  Auth: Bearer ***${MCP_BEARER_TOKEN: -4}"

claude mcp add lemlist \
    -- npx mcp-remote \
    "${MCP_URL}" \
    --header "Authorization: Bearer ${MCP_BEARER_TOKEN}"

echo ""
echo "Done! Lemlist MCP server registered."
echo "Restart Claude Code and test with: 'List my lemlist campaigns'"
