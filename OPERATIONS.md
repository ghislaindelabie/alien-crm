# Operational Manual — Alien Intelligence CRM

How the CRM system works day-to-day, once setup is complete.

---

## How It Works

Claude Code acts as the CRM operator. You talk to Claude in natural language; Claude translates your requests into Notion MCP and Lemlist MCP tool calls.

```
You (natural language)
    ↓
Claude Code (orchestrator)
    ├── Notion MCP → reads/writes Contacts, Companies, Deals, Interactions
    └── Lemlist MCP (via n8n) → manages campaigns, leads, activities
```

You don't need to learn Notion API syntax. Just ask Claude what you need.

---

## Daily Operations

### Look up a contact

> "Find Jean Dupont in the CRM"

**What happens**: Claude queries the Contacts database by name, returns the matching record with email, company, status, last interaction, and notes. If multiple matches, Claude asks you to pick.

> "Show me all contacts at BnF"

**What happens**: Claude first queries Companies to find the BnF page ID, then queries Contacts filtered by that company relation. Two-step lookup (this is a Notion API constraint — relations can only be filtered by page ID, not name).

### Check your pipeline

> "Show me the active pipeline"

**What happens**: Claude queries Deals, filters out Closed Won and Closed Lost, groups by Stage (Discovery → Proposal → Negotiation), and shows totals per stage plus overall pipeline value.

> "Which deals are closing in the next 2 weeks?"

**What happens**: Claude filters Deals by Close Date within the next 14 days. Returns deal name, company, value, stage, and PACTS rating.

> "Show me all HOT deals"

**What happens**: Claude queries Deals where PACTS Total >= 12 (the formula computes the rating). Returns deal details sorted by value or close date.

### Add a new contact

> "Add a new lead: Marie Martin, marie@example.com, from LinkedIn, works at Refractio"

**What happens**:
1. Claude checks the Companies database for "Refractio"
2. If found, creates the contact with the company relation linked
3. If not found, asks you: "Refractio is not in the Companies database. Should I create it first, or leave the company field empty?"
4. Sets Status = Lead, Source = LinkedIn

### Log an interaction

> "Log a call with Jean Dupont today — discussed the BnF contract timeline, he's expecting a proposal by March 5"

**What happens**:
1. Claude looks up Jean Dupont's contact page ID
2. Resolves the company from the contact's Company relation (or directly if specified)
3. Optionally finds the related deal (BnF)
4. Creates an Interaction record: Subject, Contact link, Company link, Date, Direction = Outbound, Summary
5. Updates the contact's Last Interaction date
6. Updates the company's Last Interaction date

### Move a deal forward

> "Move the BnF Diffuseur deal to Proposal stage, set value to 45000, close date March 15"

**What happens**: Claude finds the deal by name, updates Stage, Value, and Close Date. Returns the updated record for confirmation.

### Score a deal (PACTS)

> "Score the BnF deal: Pain 3, Authority 2, Capacity 2, Timeline 3, Strategic Fit 3"

**What happens**: Claude sets the 5 PACTS dimension properties on the deal. The formula fields auto-compute: Total = 13, Rating = HOT. Claude reads back the computed rating.

**Important**: You set the 5 individual scores. `PACTS Total` and `PACTS Rating` are formula fields — Claude cannot write to them directly. They recalculate automatically.

### Weekly digest

> "Give me a weekly CRM digest"

**What happens** (multi-step):
1. Queries active pipeline — deal count, total value, breakdown by stage
2. Flags deals closing within 14 days
3. Pulls interactions from the past 7 days
4. Lists current Leads
5. Formats everything into a structured summary

### Meeting prep

> "Prepare a briefing for my meeting with Jean Dupont"

**What happens** (multi-step):
1. Fetches contact profile (email, company, status, tags, notes)
2. Fetches company info (industry, size, website)
3. Queries open deals linked to this contact
4. Pulls the 5 most recent interactions
5. Formats a concise briefing with suggested talking points

---

## Outreach Operations (Lemlist)

### Check campaigns

> "List my Lemlist campaigns"

**What happens**: Claude calls `list_campaigns` via the n8n MCP. Returns campaign names, statuses, and IDs.

> "Get stats for campaign [name or ID]"

**What happens**: Claude calls `get_campaign_stats`. Returns send counts, open rates, click rates, reply rates.

### Add a lead to a campaign

> "Add marie@example.com to the Spring Outreach campaign, first name Marie, last name Martin"

**What happens**: Claude calls `create_lead` with the campaign ID, email, firstName, and lastName. Lemlist returns the lead record (HTTP 200, not 201 — see API quirks below).

### Check activities

> "Show me recent Lemlist activities"

**What happens**: Claude calls `get_activities`. Returns a list of events: emails sent, opened, clicked, replied, bounced. Currently returns all activities globally (no per-campaign filter in the workflow).

### Remove a lead

> "Remove test@example.com from the Spring Outreach campaign"

**What happens**: Claude calls `delete_lead` with the campaign ID and email.

---

## What Claude Cannot Do

| Limitation | Why | Workaround |
|-----------|-----|------------|
| Create/pause/duplicate Lemlist campaigns | Not in Lemlist API | Use Lemlist UI |
| Bulk import leads to Lemlist | API is one-at-a-time | Use Lemlist UI bulk import |
| Filter Lemlist activities by campaign | Not yet in workflow | Feature request — add `$fromAI` param to get_activities |
| Set `Owner` on Notion records by name | Notion needs the user UUID | Provide the Notion user ID, or set it manually in Notion UI |
| Set PACTS Total or PACTS Rating | Formula fields (read-only) | Set the 5 individual PACTS scores instead |
| Filter contacts by company name in one query | Notion relation filter needs page ID | Claude does this automatically in two steps |
| Access full email body from Interactions | Stored as page blocks, not properties | Ask Claude to fetch the page content separately |

---

## Lemlist API Quirks

The Lemlist API has non-standard behaviors. Claude handles these, but good to know:

| Behavior | What you'd expect | What actually happens |
|----------|-------------------|---------------------|
| Missing resource | HTTP 404 | HTTP 200 with empty body or `{}` |
| Lead creation | HTTP 201 | HTTP 200 + full lead JSON |
| Lead deletion | HTTP 204 | HTTP 200 + deleted lead JSON |
| Invalid email | HTTP 400 | HTTP 405 + error message |
| GET existing lead | Lead JSON | Empty body (even for existing leads) |

**Practical impact**: Claude parses response bodies rather than relying on status codes. If Claude says "lead not found" after a GET, the lead might still exist — it's an API quirk. Use the response from the original `create_lead` call as the source of truth.

---

## Data Model Quick Reference

### Contact statuses (lifecycle)

```
Lead → Prospect → Customer
                → Partner
                → Inactive
```

### Deal stages (pipeline)

```
Discovery → Proposal → Negotiation → Closed Won
                                    → Closed Lost
```

### PACTS ratings (qualification)

| Total score | Rating | Meaning |
|------------|--------|---------|
| 12–15 | HOT | Strong qualification — prioritize |
| 9–11 | WARM | Good potential — nurture |
| 6–8 | COOL | Uncertain — monitor |
| 5 or below | DISQUALIFY | Poor fit — deprioritize |

### Interaction types

`new_lead` / `existing_update` / `meeting_request` / `follow_up` / `irrelevant`

### Account tiers

| Tier | Meaning |
|------|---------|
| Tier 1 — Extreme User | High engagement, reference customer |
| Tier 2 — Big Name | Brand value, strategic logo |
| Tier 3 — Explore | Early-stage, uncertain fit |

---

## Tips for Best Results

1. **Be specific with names**: "Find the deal with BnF" works better than "find the deal about the library project"
2. **Use exact status/stage values**: "Set status to Prospect" (not "make them a prospect")
3. **Provide all fields upfront**: When creating contacts or deals, give Claude everything in one message rather than adding fields one by one
4. **Ask for confirmation on updates**: Claude will show you what changed — review it
5. **Use the weekly digest**: A single prompt gives you a full pipeline overview, closing deadlines, and recent activity
6. **PACTS scoring is manual**: Score deals after discovery calls or key meetings, not at creation time

---

## Troubleshooting

### "No results found" for a contact you know exists
- Check spelling (search is case-insensitive but substring-based)
- Try searching by email instead of name
- The contact might be in a different status than expected

### Lemlist MCP not responding
- Verify the n8n workflow is **Active** (toggle in n8n UI)
- Check the MCP endpoint URL is correct: `https://<n8n-host>/mcp/lemlist-mcp-server/sse`
- Run `/mcp` in Claude Code to verify the connection

### PACTS Rating shows wrong value
- PACTS Rating is a formula: check if all 5 dimension scores are set (missing scores default to 0)
- A deal with only 2 scored dimensions will show DISQUALIFY even if those 2 are scored 3

### Claude asks for a "data source ID"
- This is normal for Notion MCP queries. The data source IDs are documented in `notion-crm/db-ids.md`
- If Claude doesn't find it automatically, provide the ID from that file

### Relation lookup returns empty
- Claude does a two-step lookup (find company → filter contacts by company ID)
- If the company name doesn't match exactly, the first step fails
- Try: "Search Companies for BnF" first to verify the exact name
