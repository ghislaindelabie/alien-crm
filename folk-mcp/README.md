# Folk CRM MCP Server

MCP server for [Folk CRM](https://folk.app), providing contact management, search, notes, reminders, and group queries.

Forked from [NimbleBrainInc/mcp-folk](https://github.com/NimbleBrainInc/mcp-folk) (MIT license), adapted for Python 3.12+.

## Setup

```bash
cd folk-mcp

# Install dependencies
uv sync

# Set your Folk API key
export FOLK_API_KEY="your-api-key-here"

# Register with Claude Code
claude mcp add folk -e FOLK_API_KEY=your-api-key-here -- uv run --directory /absolute/path/to/folk-mcp python -m mcp_folk.server
```

## Available Tools

### Search
- `find_person(name)` — Find people by name
- `find_company(name)` — Find companies by name

### Details
- `get_person_details(person_id)` — Full person info
- `get_company_details(company_id)` — Full company info

### Browse
- `browse_people(page, per_page)` — Paginated people list
- `browse_companies(page, per_page)` — Paginated companies list

### Groups
- `list_groups()` — List all groups
- `find_people_in_group(group_name, status)` — Query people in a group
- `find_companies_in_group(group_name, status)` — Query companies in a group

### Actions
- `add_person`, `add_company` — Create contacts
- `update_person`, `update_company` — Update contacts
- `delete_person`, `delete_company` — Delete contacts

### Notes & Reminders
- `add_note`, `get_notes` — Manage notes
- `set_reminder` — Set reminders
- `log_interaction` — Log emails, meetings, calls

### Utility
- `whoami()` — Check authentication

## Configuration

Get your Folk API key from: folk.app > Settings > API
