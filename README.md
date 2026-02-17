# MCP CRM Integrations

MCP server integrations for CRM and outreach tools used at Alien Intelligence.

## Components

| Directory | Tool | Method | Status |
|-----------|------|--------|--------|
| `folk-mcp/` | Folk CRM | Direct MCP server (FastMCP) | Blocked (needs premium) |
| `lemlist-n8n/` | Lemlist | n8n workflow as MCP server | Ready to configure |

## Architecture

- **Folk CRM**: Direct Python MCP server (forked from [NimbleBrainInc/mcp-folk](https://github.com/NimbleBrainInc/mcp-folk))
- **Lemlist**: n8n template #5233 exposing lemlist operations via MCP Server Trigger node

## Prerequisites

- Python 3.13+ (conda env `mcp-crm`) + [uv](https://docs.astral.sh/uv/) for Folk MCP
- Node.js + npx (for `mcp-remote` bridge to n8n)
- Folk API key — folk.app > Settings > Developers (requires premium)
- Lemlist API key — lemlist app > Settings > Integrations > API
- n8n instance with MCP Server Trigger support

## Quick Start

See each component's README for setup instructions.
