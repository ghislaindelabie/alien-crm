# Folk CSV → Notion Import Guide

> **Covers**: tasks 0.1, 0.2, 0.7, 0.8 in ACTION-PLAN.md
> **Prerequisites**: Notion databases created (tasks 0.3–0.6, see `schemas.md`)

---

## Overview

The import process is two passes:

1. **Export from Folk** — contacts and companies as separate CSV files
2. **Clean the data** — fix common issues before importing
3. **Import into Notion** — companies first, then contacts
4. **Verify** — spot-check records, fix missing links

> **Note**: Notion CSV import creates records but does **not** auto-link relations. After import, you'll need to link contacts to companies manually (or via a bulk select). Prioritise top active contacts — don't spend hours on cold/archived records.

---

## Part 1 — Export from Folk

### 1.1 Export Contacts

1. Open Folk → **Contacts** view
2. Select all contacts: `Cmd+A` (or click the header checkbox)
3. Click **…** (More options) → **Export** → **Export as CSV**
4. Save as `folk-contacts-export.csv`

> Export includes: name, email, phone, company name, LinkedIn, tags, notes, last activity date.

### 1.2 Export Companies

1. Open Folk → **Companies** view (or **Groups** if you use it for companies)
2. Select all → **Export as CSV**
3. Save as `folk-companies-export.csv`

> If Folk doesn't have a dedicated companies export, you can derive companies from the contacts export (Company column).

---

## Part 2 — Data Cleaning

Before importing, open both CSVs in a spreadsheet editor (Numbers, Excel, or Google Sheets).

### 2.1 Contacts — Cleaning Checklist

- [ ] **Remove duplicate emails**: sort by Email column, delete rows with identical emails (keep the most complete record)
- [ ] **Remove duplicate names**: sort by Name, spot duplicates with slight variations ("Jean Dupont" vs "Jean-Pierre Dupont")
- [ ] **Fill missing names**: rows with empty Name are invalid for Notion (Name = title, required). Add a placeholder or delete the row
- [ ] **Standardize company names**: check for variations of the same company ("Acme Corp" vs "Acme" vs "ACME"). Pick one canonical form — it must match the Companies DB exactly for relations to resolve
- [ ] **Remove contacts with no email and no LinkedIn**: these are unusable records in a CRM context — archive or delete
- [ ] **Check LinkedIn URLs**: should be full URLs (`https://linkedin.com/in/...`), not just handles
- [ ] **Status column**: if Folk uses different status labels, map them to Notion's: `Lead / Prospect / Customer / Partner / Inactive`
- [ ] **Remove internal/admin contacts**: test accounts, yourself, team members

### 2.2 Companies — Cleaning Checklist

- [ ] **Remove duplicate company names**: keep the most complete record
- [ ] **Standardize names**: match exactly what you used in the contacts export
- [ ] **Website**: ensure URLs have `https://` prefix
- [ ] **Industry**: map to Notion's industry options if Folk used different labels

### 2.3 Rename Columns for Notion

Notion's CSV import maps column headers to property names. **Rename the CSV headers** to match Notion property names exactly (case-sensitive):

**Contacts CSV — column mapping:**

| Folk column | Rename to (Notion property) | Notes |
|-------------|----------------------------|-------|
| Full Name / Name | `Name` | Required — Notion title field |
| Email | `Email` | |
| Phone | `Phone` | |
| LinkedIn URL | `LinkedIn` | |
| Company | *(skip)* | Relations can't be set via CSV import |
| Status | `Status` | Ensure values match select options exactly |
| Source | `Source` | Ensure values match select options exactly |
| Last Activity | `Last Interaction` | Date format: YYYY-MM-DD |
| Notes | `Notes` | |
| Tags | `Tags` | Multi-select: comma-separated values in quotes |
| Campaign | `Lemlist Campaign` | |

> **Columns to drop before import**: any Folk-internal columns (ID, created_at, etc.), Company column (relations must be set post-import).

**Companies CSV — column mapping:**

| Folk column | Rename to (Notion property) | Notes |
|-------------|----------------------------|-------|
| Company Name / Name | `Name` | Required |
| Website | `Website` | |
| Industry | `Industry` | Must match select options |
| Size | `Size` | Must match: `1–10` / `10–50` / `50–200` / `200–1000` / `1000+` |
| Status | `Status` | Must match: `Prospect` / `Active` / `Partner` / `Churned` |
| Notes | `Notes` | |

---

## Part 3 — Import into Notion

### 3.1 Import Companies (do this first)

1. Open your **Companies** Notion database
2. Click **…** (top right) → **Import** → **CSV**
3. Upload `folk-companies-export-cleaned.csv`
4. Notion will show a column mapping preview — verify each column maps to the right property
5. Click **Import**

### 3.2 Import Contacts

1. Open your **Contacts** Notion database
2. Click **…** → **Import** → **CSV**
3. Upload `folk-contacts-export-cleaned.csv`
4. Verify the column mapping preview
5. Click **Import**

### 3.3 Notion CSV import notes

- Notion creates one page per row
- **Select properties**: values must exactly match your select options (case-sensitive). If a value doesn't match an existing option, Notion will create a new option — check for near-duplicates after import
- **Multi-select (Tags)**: use comma-separated values, e.g. `"SaaS, Publishing, ICP"` (quoted if contains commas)
- **Date fields**: use ISO format `YYYY-MM-DD` or `YYYY-MM-DD HH:MM`
- **Relation fields**: cannot be set via CSV — set post-import
- **Rich text / Notes**: plain text only via CSV; formatting is lost

### 3.4 Notes strategy: page body vs. comments

The Notion API supports two approaches for attaching notes to pages:

| Approach | API | Timestamp | Best for |
|----------|-----|-----------|----------|
| **Page body blocks** | `pages.create(children=[...])` | Manual (author + date in heading) | Historical imports (preserves original dates) |
| **Page comments** | `comments.create(parent={"page_id": ...}, rich_text=[...])` | Auto-set to creation time (cannot backdate) | New notes going forward (real-time timestamps) |

**Current state (v0.1.0):** The Folk import script uses page body blocks. Historical Folk notes show their original date in headings (e.g., "Alice — 2025-06-15").

**Going forward:** New notes added manually or via Claude MCP should use the **Comments API** (`notion.comments.create()`). This provides:
- Native comment threading in the Notion UI
- Accurate timestamps
- Visible in the page's comment sidebar

```python
# Example: adding a note as a comment
notion.comments.create(
    parent={"page_id": page_id},
    rich_text=[{"type": "text", "text": {"content": "Meeting notes: discussed pricing..."}}],
)
```

---

## Part 4 — Post-Import: Link Contacts to Companies

Notion CSV import cannot create relation links. After import, link contacts to their companies.

### Strategy: bulk-link by company name

For each company with multiple contacts:
1. Open Contacts DB, filter by Notes containing the company name (or use search)
2. Select all matching contacts
3. In the Company relation field, select the corresponding Companies record

For small imports (< 100 contacts), do this manually. For larger imports, consider using the Notion MCP via Claude to bulk-update relations (Phase 2).

**Priority order**: focus on contacts with open deals or recent activity first.

---

## Part 5 — Post-Import Verification Checklist

Run these spot-checks after the full import:

### Counts
- [ ] Contacts count in Notion ≈ contacts count in Folk (allow ±5% for cleaned duplicates)
- [ ] Companies count in Notion ≈ companies count in Folk

### Data integrity
- [ ] Open 5–10 random contact records — verify Name, Email, LinkedIn, Status look correct
- [ ] Open 3–5 company records — verify Name, Website, Industry look correct
- [ ] Check for select property values that don't match defined options (shown without a color chip in Notion)
- [ ] Check for blank Name fields (Notion title — these will show as "Untitled")

### Relations
- [ ] At least your top 20 active contacts are linked to their company
- [ ] Open 3 company records — verify Contacts relation shows linked records

### Deals (manual recreation — task 0.9)
- [ ] Open pipeline in Folk — list all active (non-lost, non-won) deals
- [ ] Manually create each in Notion Deals DB with: Deal Name, Company, Contact, Stage, Value, Close Date
- [ ] Assign PACTS scores for each active deal
- [ ] Link Deals → Companies and Deals → Contacts relations

---

## Deals: What NOT to import

Do not import closed/lost deals from Folk unless you want historical data. Focus on:

- **Open deals** (any stage pre-close): import all
- **Closed Won in last 6 months**: import if the contact is still active
- **Closed Lost**: skip unless you want reference data

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Import fails with "invalid CSV" | Open in a text editor, check for unescaped commas or quotes. Re-export from spreadsheet as CSV UTF-8 |
| Select values created as unknown options | Find them in Notion DB → … → Properties → select field → merge the new option into the correct one |
| Date fields imported as text | Re-format the column in spreadsheet to `YYYY-MM-DD` before import |
| Contacts imported as "Untitled" | Name column was empty or mapped incorrectly. Filter by Name is empty, then add names manually |
| Duplicate records after import | Use Notion's built-in merge (not available) — manually identify and delete duplicates, keeping the more complete record |
