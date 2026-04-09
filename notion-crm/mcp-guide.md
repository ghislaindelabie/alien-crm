# Notion MCP — Claude Interaction Guide

This document describes how Claude should interact with the Alien Intelligence Notion CRM via the Notion MCP. It covers database structure, exact property names, filter and sort patterns, pagination, and common gotchas.

---

## Database Structure

Four databases, tightly linked via relations:

```
Contacts ◄──────────── Companies
    │                      │
    │  (relation)          │  (relation)
    ▼                      ▼
Interactions          Deals/Pipeline
    │                      │
    └──── Contact ─────────┘
    └──── Deal    ─────────┘
```

| DB | Purpose | Key identifier |
|----|---------|----------------|
| **Contacts** | People we're in contact with | `Name` (title) |
| **Companies** | Organizations linked to contacts and deals | `Name` (title) |
| **Deals/Pipeline** | Active and historical commercial opportunities | `Deal Name` (title) |
| **Interactions** | Email log + manual interaction records | `Subject` (title) |

---

## Property Reference (exact names, case-sensitive)

### Contacts

| Property | Notion type | Values / notes |
|----------|------------|----------------|
| `Name` | title | Full name — text search uses `title contains` |
| `Company` | relation | → Companies DB |
| `Email` | email | Primary email |
| `Phone` | phone_number | |
| `LinkedIn` | url | |
| `Status` | select | `Lead` / `Prospect` / `Customer` / `Partner` / `Inactive` |
| `Source` | select | `LinkedIn` / `Referral` / `Event` / `Outreach` / `Inbound` / `Other` |
| `Owner` | people | Notion user — use user ID, not display name |
| `Last Interaction` | date | Updated by n8n; read-mostly |
| `Lemlist Campaign` | rich_text | Active or last campaign name |
| `Notes` | rich_text | Free-form |
| `Interactions` | relation | → Interactions DB (backfilled from Interactions side) |
| `Deals` | relation | → Deals DB (backfilled from Deals side) |
| `Tags` | multi_select | Freeform — industry, interest area, etc. |

### Companies

| Property | Notion type | Values / notes |
|----------|------------|----------------|
| `Name` | title | Company name |
| `Website` | url | |
| `Industry` | select | Freeform — set as needed |
| `Size` | select | `1-10` / `10-50` / `50-200` / `200-1000` / `1000+` |
| `Contacts` | relation | → Contacts DB (auto-populated from Contacts side) |
| `Deals` | relation | → Deals DB (auto-populated from Deals side) |
| `Status` | select | `Prospect` / `Active` / `Partner` / `Churned` |
| `Last Interaction` | date | Most recent interaction date |
| `Interactions` | relation | → Interactions DB (auto-populated from Interactions side) |
| `Notes` | rich_text | |

### Deals / Pipeline

| Property | Notion type | Values / notes |
|----------|------------|----------------|
| `Deal Name` | title | Descriptive: "BnF — Diffuseur contract" |
| `Company` | relation | → Companies DB |
| `Contact` | relation | → Contacts DB |
| `Stage` | select | `Discovery` / `Proposal` / `Negotiation` / `Closed Won` / `Closed Lost` |
| `Value` | number | € (no currency symbol) |
| `Close Date` | date | Expected close date |
| `Owner` | people | |
| `Priority` | select | `High` / `Medium` / `Low` |
| `Account Tier` | select | `Tier 1 (Extreme User)` / `Tier 2 (Big Name)` / `Tier 3 (Explore)` |
| `Source` | select | `Outbound` / `Inbound` / `Referral` / `Event` |
| `Notes` | rich_text | |
| `PACTS — Pain` | number | 1–3 (manual score) |
| `PACTS — Authority` | number | 1–3 (manual score) |
| `PACTS — Capacity` | number | 1–3 (manual score) |
| `PACTS — Timeline` | number | 1–3 (manual score) |
| `PACTS — Strategic Fit` | number | 1–3 (manual score) |
| `PACTS Total` | **formula** | Sum of the 5 PACTS scores — **read-only** |
| `PACTS Rating` | **formula** | `HOT` (12–15) / `WARM` (9–11) / `COOL` (6–8) / `DISQUALIFIED` (≤5) — **read-only** |

### Interactions

| Property | Notion type | Values / notes |
|----------|------------|----------------|
| `Subject` | title | Email subject or interaction label |
| `Contact` | relation | → Contacts DB |
| `Company` | relation | → Companies DB |
| `Date` | date | Timestamp |
| `Direction` | select | `Inbound` / `Outbound` |
| `Summary` | rich_text | One-line summary (Haiku-generated or manual) |
| `Priority` | select | `High` / `Medium` / `Low` |
| `Action Type` | select | `new_lead` / `existing_update` / `meeting_request` / `follow_up` / `irrelevant` |
| `Sender` | email | From address |
| `Gmail Thread ID` | rich_text | For grouping email threads |
| `Gmail Message ID` | rich_text | For deep-linking to Gmail |

Full email body is stored in the page content (not a property).

---

## Filter Patterns

Notion MCP uses the Notion API filter syntax. All filters go in the `filter` parameter of `notion_query_database`.

### Filter by Select

```json
{
  "property": "Status",
  "select": {
    "equals": "Lead"
  }
}
```

Negate with `does_not_equal`:
```json
{
  "property": "Stage",
  "select": {
    "does_not_equal": "Closed Won"
  }
}
```

### Filter by Title (text search)

```json
{
  "property": "Name",
  "title": {
    "contains": "Dupont"
  }
}
```

### Filter by Rich Text

```json
{
  "property": "Notes",
  "rich_text": {
    "contains": "keyword"
  }
}
```

### Filter by Date

```json
{
  "property": "Close Date",
  "date": {
    "on_or_after": "2026-02-01"
  }
}
```

```json
{
  "property": "Last Interaction",
  "date": {
    "past_week": {}
  }
}
```

Available date predicates: `equals`, `before`, `after`, `on_or_before`, `on_or_after`, `past_week`, `past_month`, `past_year`, `is_empty`, `is_not_empty`.

### Filter by Number

```json
{
  "property": "PACTS Total",
  "number": {
    "greater_than_or_equal_to": 12
  }
}
```

### Filter by Relation

Relations cannot be filtered by name — only by page ID. Two-step pattern required:

1. Query the related DB to find the target page ID.
2. Filter by that page ID.

```json
{
  "property": "Company",
  "relation": {
    "contains": "<company_page_id>"
  }
}
```

### Compound Filters (AND / OR)

Use `and` array for multiple conditions that must all match:
```json
{
  "and": [
    {
      "property": "Stage",
      "select": { "does_not_equal": "Closed Won" }
    },
    {
      "property": "Stage",
      "select": { "does_not_equal": "Closed Lost" }
    }
  ]
}
```

Use `or` array for any-match:
```json
{
  "or": [
    { "property": "Status", "select": { "equals": "Lead" } },
    { "property": "Status", "select": { "equals": "Prospect" } }
  ]
}
```

---

## Sort Patterns

Sorts go in the `sorts` array parameter of `notion_query_database`.

```json
[
  {
    "property": "Last Interaction",
    "direction": "descending"
  }
]
```

Multiple sorts (secondary sort applied after primary):
```json
[
  { "property": "Stage", "direction": "ascending" },
  { "property": "Value", "direction": "descending" }
]
```

Sort by title: use `"property": "Name"` (or the title property name for that DB, e.g., `"Deal Name"`).

---

## Pagination

Notion API returns a maximum of **100 results per page** by default.

- Use `page_size` (up to 100) in the query to limit results.
- If the response contains `"has_more": true`, use the `start_cursor` value from the response to fetch the next page.
- For most CRM queries, the dataset is small enough that a single page suffices.
- For `get_all` style queries (e.g., full pipeline), iterate through all pages if `has_more` is true.

---

## Creating Pages (new records)

Use `notion_create_page` with `parent: { database_id: "<DB_ID>" }`.

Properties must match the exact type expected:

```json
{
  "parent": { "database_id": "1c2d577aa98046a5848287505e8a8757" },
  "properties": {
    "Name": {
      "title": [{ "text": { "content": "Jean Dupont" } }]
    },
    "Email": {
      "email": "jean.dupont@example.com"
    },
    "Status": {
      "select": { "name": "Lead" }
    },
    "Company": {
      "relation": [{ "id": "<company_page_id>" }]
    }
  }
}
```

For `rich_text` properties:
```json
"Notes": {
  "rich_text": [{ "text": { "content": "First contact via LinkedIn." } }]
}
```

---

## Updating Pages

Use `notion_update_page` with the page ID and only the properties to change.

```json
{
  "page_id": "<page_id>",
  "properties": {
    "Stage": {
      "select": { "name": "Proposal" }
    }
  }
}
```

Only include properties you want to change. Unspecified properties are left untouched.

---

## Common Gotchas

### 1. Formula fields are read-only
`PACTS Total` and `PACTS Rating` are formula properties. Attempting to set them will return a Notion API error. Set the individual PACTS score properties (`PACTS — Pain`, `PACTS — Authority`, etc.) instead; the formula recalculates automatically.

### 2. Relation lookups require a two-step query
You cannot filter "contacts at Company X" by company name in a single query. First fetch the company page ID by querying Companies DB with `Name contains "X"`, then use that page ID in the relation filter on Contacts.

### 3. Title property name varies by DB
- Contacts: `Name`
- Companies: `Name`
- Deals: `Deal Name`
- Interactions: `Subject`

Always use the correct title property name for the DB being queried.

### 4. Person properties need Notion user IDs
The `Owner` property is type `people`. To set it, you need the Notion user ID (a UUID), not the display name. If you don't have the user ID, omit the field or ask the user to provide it. Display names alone are not sufficient.

### 5. `Last Interaction` is managed by n8n
This date field on Contacts is auto-updated by the n8n sync workflow. If you manually update it, the next n8n sync will overwrite your value. Only update it manually if n8n automation is not yet active.

### 6. Multi-select vs select
`Tags` on Contacts is `multi_select` (array). `Status` is `select` (single value). Filter syntax differs:
```json
// multi_select
{ "property": "Tags", "multi_select": { "contains": "Partnership" } }

// select
{ "property": "Status", "select": { "equals": "Lead" } }
```

### 7. Empty relations vs missing pages
If a contact has no linked company, the `Company` relation will be an empty array, not null. When building relation lookups, always handle the case where the relation array is empty.

### 8. Page content vs properties
Full email body text in Interactions is stored as page blocks (via `notion_get_page` or `notion_retrieve_block_children`), not as a property. The `Summary` property contains only the one-line Haiku-generated summary. If you need the full email body, retrieve the page blocks.

---

## Recommended Query Sequence for CRM Operations

### Looking up a contact
1. `notion_query_database` on Contacts with `title contains "<name>"`
2. If multiple results, show options and ask for confirmation
3. Use the resolved page ID for subsequent relation filters

### Creating a deal
1. Resolve Company: `notion_query_database` on Companies, `title contains "<company>"`
2. Resolve Contact: `notion_query_database` on Contacts, `title contains "<contact>"`
3. `notion_create_page` on Deals with both relation IDs

### Logging an interaction
1. Resolve Contact page ID
2. Resolve Company page ID (from Contact's Company relation, or directly if specified)
3. Optionally resolve Deal page ID
4. `notion_create_page` on Interactions with Contact, Company, and optionally Deal relations
5. `notion_update_page` on Contact to update `Last Interaction` date
6. `notion_update_page` on Company to update `Last Interaction` date
