# MCP CRM Integrations

MCP server integrations for CRM and outreach tools used at Alien Intelligence.

## Components

| Directory | Tool | Method | Status |
|-----------|------|--------|--------|
| `folk-mcp/` | Folk CRM | Direct MCP server (FastMCP) | In progress |
| `lemlist-n8n/` | Lemlist | n8n workflow as MCP server | Planned |

## Architecture

- **Folk CRM**: Direct Python MCP server (forked from [NimbleBrainInc/mcp-folk](https://github.com/NimbleBrainInc/mcp-folk))
- **Lemlist**: n8n template #5233 exposing lemlist operations via MCP Server Trigger node

## Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) package manager
- Folk API key (folk.app > Settings > Developers)
- n8n instance (for Lemlist integration)

## Quick Start

See each component's README for setup instructions.
