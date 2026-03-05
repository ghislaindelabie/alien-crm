# Notion CRM — Prompt Templates

These are ready-to-use prompts for common CRM operations via the Notion MCP.

---

## 1. Query Contacts by Status

```
Query the Notion Contacts database (1c2d577aa98046a5848287505e8a8757).
Filter: Status = "<status>" (one of: Lead, Prospect, Customer, Partner, Inactive).
Sort: Name ascending.
Return: Name, Email, Company, Status, Last Interaction, Owner.
```

**Example — list all Prospects:**
```
Query the Notion Contacts database (1c2d577aa98046a5848287505e8a8757).
Filter: Status = "Prospect".
Sort: Last Interaction descending (most recently contacted first).
Return: Name, Email, Company, Last Interaction.
```

---

## 2. Search Contact by Name or Company

```
Search the Notion Contacts database (1c2d577aa98046a5848287505e8a8757) for contacts matching "<search term>".
Search in: Name (title contains) OR Company relation.
Return: Name, Email, Company, Status, Owner.
If no exact match, return the 5 closest results.
```

**Example — find all contacts at a given company:**
```
Query the Notion Contacts database (1c2d577aa98046a5848287505e8a8757).
Filter: Company relation contains pages from Companies DB (090be07e34f74c30a16af4a737182fa7) where Name = "<company name>".
Return: Name, Email, Status, Last Interaction.
```

---

## 3. Create New Contact (with Company Lookup)

```
Create a new contact in the Notion Contacts database (1c2d577aa98046a5848287505e8a8757) with the following details:
- Name: <full name>
- Email: <email>
- Phone: <phone or omit>
- LinkedIn: <URL or omit>
- Status: Lead
- Source: <LinkedIn / Referral / Event / Outreach / Inbound / Other>
- Owner: <team member>
- Notes: <optional free-text>

Check the Companies database (090be07e34f74c30a16af4a737182fa7) for a matching company named "<company name>".
If found: link the Company relation to that page.
If not found: ask me whether to create the company first or leave the relation empty.
```

---

## 4. Log an Interaction

```
Create a new entry in the Notion Interactions database (da15b9bbdf064e678dc08c35416f0ec3) with:
- Subject: <email subject or interaction title>
- Contact: link to the contact named "<contact name>" in Contacts DB (1c2d577aa98046a5848287505e8a8757)
- Company: resolve from the Contact's Company relation, or look up "<company name>" in Companies DB (090be07e34f74c30a16af4a737182fa7)
- Date: <YYYY-MM-DD>
- Direction: <Inbound / Outbound>
- Summary: <one-line summary>
- Priority: <High / Medium / Low>
- Action Type: <new_lead / existing_update / meeting_request / follow_up / irrelevant>
- Sender: <sender email>

If the interaction relates to an open deal, also link:
- Deal: the deal named "<deal name>" in Deals DB (219c802cbf014d92871bdcf0127acc35)

Then update the Contact's Last Interaction date to <date>.
Also update the Company's Last Interaction date to <date>.
```

---

## 5. Update Deal Stage

```
In the Notion Deals database (219c802cbf014d92871bdcf0127acc35), find the deal named "<deal name>".
Update:
- Stage: <Discovery / Proposal / Negotiation / Closed Won / Closed Lost>
- [Optional] Value: <amount>
- [Optional] Close Date: <YYYY-MM-DD>
- [Optional] Notes: append "<note text>"

Confirm the update and return the full deal record after modification.
```

---

## 6. Pipeline Overview

### By stage
```
Query the Notion Deals database (219c802cbf014d92871bdcf0127acc35).
Filter: Stage is NOT "Closed Won" and NOT "Closed Lost" (active pipeline only).
Group results by Stage in this order: Discovery -> Proposal -> Negotiation.
For each deal return: Deal Name, Company, Contact, Value, Close Date, PACTS Rating, Owner.
At the end, show totals: count and total value per stage, plus overall pipeline total.
```

### By probability / PACTS
```
Query the Notion Deals database (219c802cbf014d92871bdcf0127acc35).
Filter: Stage is NOT "Closed Won" and NOT "Closed Lost".
Sort: PACTS Total descending.
Return: Deal Name, Company, Stage, Value, PACTS Total, PACTS Rating (HOT/WARM/COOL/DISQUALIFIED), Close Date.
Flag any deal with PACTS Rating = DISQUALIFIED for review.
```

### High-priority deals
```
Query the Notion Deals database (219c802cbf014d92871bdcf0127acc35).
Filter: Stage != Closed Won AND Stage != Closed Lost AND Priority = High.
Sort: Close Date ascending (most urgent first).
Return: Deal Name, Company, Stage, Value, Close Date, PACTS Rating, Owner.
```

---

## 7. Weekly Digest

```
Generate a weekly CRM digest from Notion. Today is <YYYY-MM-DD>.

Step 1 — Active pipeline:
Query Deals DB (219c802cbf014d92871bdcf0127acc35). Filter: Stage != Closed Won, Stage != Closed Lost.
Show: Deal Name, Company, Stage, Value, PACTS Rating, Close Date, Owner.
Summarize: total deal count, total pipeline value, breakdown by stage.

Step 2 — Deals closing soon:
From the pipeline above, flag deals with Close Date within the next 14 days.

Step 3 — Recent interactions:
Query Interactions DB (da15b9bbdf064e678dc08c35416f0ec3).
Filter: Date >= 7 days ago (Date on or after <date minus 7 days>).
Sort: Date descending.
Return: Subject, Contact, Date, Direction, Priority.

Step 4 — New leads this week:
Query Contacts DB (1c2d577aa98046a5848287505e8a8757).
Filter: Status = Lead (newly added this week if date filter is available, otherwise all Leads).
Return: Name, Company, Source.

Step 5 — Format as a structured digest with sections:
Pipeline Summary | Closing Soon | Recent Interactions | New Leads
```

---

## 8. Meeting Prep Briefing

```
Prepare a meeting briefing for "<contact name>" (contact in Notion CRM).

Step 1 — Contact profile:
Query Contacts DB (1c2d577aa98046a5848287505e8a8757). Find: "<contact name>".
Return: Name, Email, Company, Status, Owner, Last Interaction, Tags, Lemlist Campaign, Notes.

Step 2 — Company info:
From the contact's Company relation, fetch the company page from Companies DB (090be07e34f74c30a16af4a737182fa7).
Return: Name, Industry, Size, Website, Status, Notes.

Step 3 — Active deals:
Query Deals DB (219c802cbf014d92871bdcf0127acc35). Filter: Contact = "<contact name>", Stage != Closed Won, Stage != Closed Lost.
Return: Deal Name, Stage, Value, PACTS Total, PACTS Rating, Close Date, Notes.

Step 4 — Recent interactions:
Query Interactions DB (da15b9bbdf064e678dc08c35416f0ec3). Filter: Contact = "<contact name>".
Sort: Date descending. Limit: 5 most recent.
Return: Subject, Date, Direction, Summary, Action Type.

Step 5 — Format as a concise briefing:
Contact | Company | Open Deals | Recent History | Suggested talking points
```

---

## Usage Notes

- Prompt templates use literal Notion MCP query syntax concepts — the operator translates these to actual `notion_query_database` tool calls.
- For relation filters, first resolve the relation target (e.g., find the company page ID, then filter by that ID). See `mcp-guide.md` for filter patterns.
- Formula fields (`PACTS Total`, `PACTS Rating`) are **read-only** — never attempt to set them directly.
- `Owner` is a Person property — set using the Notion user ID, not display name. Omit if unknown.
