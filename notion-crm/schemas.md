# Notion CRM — Database Schemas

> **Reference for**: tasks 0.3–0.6 in ACTION-PLAN.md
> **Create databases in this order**: Companies → Contacts → Deals → Interactions
> (Relations require the target DB to exist before they can be added)

---

## Creation Order Rationale

```
1. Companies   — no inbound relations
2. Contacts    — relates to Companies
3. Deals       — relates to Companies + Contacts
4. Interactions — relates to Contacts + Deals
```

Then add back-relations (Companies → Contacts, Companies → Deals, Contacts → Deals, Contacts → Interactions, Deals → Interactions) after all 4 DBs exist.

---

## 1. Companies DB

**DB name**: `Companies`

| Property | Type | Options / Notes |
|----------|------|-----------------|
| Name | **Title** | Company name — required |
| Website | URL | |
| Industry | Select | See options below |
| Size | Select | `1–10` / `10–50` / `50–200` / `200–1000` / `1000+` |
| Status | Select | `Prospect` / `Active` / `Partner` / `Churned` |
| Contacts | Relation → Contacts | Synced from Contacts side |
| Deals | Relation → Deals | Synced from Deals side |
| Notes | Rich text | |

### Industry select options (recommended)
`SaaS` / `Media` / `Publishing` / `Education` / `Healthcare` / `Finance` / `Retail` / `Consulting` / `NGO` / `Government` / `Other`

### Status color recommendations
| Option | Color |
|--------|-------|
| Prospect | Gray |
| Active | Green |
| Partner | Blue |
| Churned | Red |

---

## 2. Contacts DB

**DB name**: `Contacts`

| Property | Type | Options / Notes |
|----------|------|-----------------|
| Name | **Title** | Full name — required |
| Email | Email | Primary email |
| Phone | Phone | |
| LinkedIn | URL | Full profile URL (https://linkedin.com/in/…) |
| Company | Relation → Companies | Single company preferred |
| Status | Select | See options below |
| Source | Select | See options below |
| Owner | Person | Team member responsible |
| Last Interaction | Date | Auto-updated by n8n (Phase 3); set manually until then |
| Lemlist Campaign | Text | Name of active/last Lemlist campaign |
| Interactions | Relation → Interactions | Log entries linked to this contact |
| Deals | Relation → Deals | |
| Tags | Multi-select | Free-form: industry interests, ICP tags, event met at, etc. |
| Notes | Rich text | |

### Status select options
| Option | Color | Meaning |
|--------|-------|---------|
| Lead | Gray | Not yet contacted |
| Prospect | Yellow | In outreach / early conversation |
| Customer | Green | Active paying customer |
| Partner | Blue | Strategic partner / reseller |
| Inactive | Red | No longer engaged |

### Source select options
`LinkedIn` / `Referral` / `Event` / `Outreach` / `Inbound` / `Other`

---

## 3. Deals / Pipeline DB

**DB name**: `Deals`

| Property | Type | Options / Notes |
|----------|------|-----------------|
| Deal Name | **Title** | e.g. "BnF — Diffuseur contract" |
| Company | Relation → Companies | |
| Contact | Relation → Contacts | Primary contact for this deal |
| Stage | Select | See options below |
| Deal Type | Select | `Project` / `ARR` — see Revenue section below |
| Client Role | Select | `Content Owner` / `AI Consumer` / `Both` |
| Value | Number | Format: € (euro) — headline deal value |
| ACV 2026 | Number | Format: € — Annual Contract Value for 2026 (ARR deals) |
| ACV 2027 | Number | Format: € — Annual Contract Value for 2027 (ARR deals) |
| Project Budget | Number | Format: € — Total project value (Project deals) |
| TCV | Number | Format: € — Total Contract Value over full duration |
| Start Date | Date | Project start or ARR contract start |
| End Date | Date | Project end or ARR renewal date |
| Close Date | Date | Expected close date |
| Owner | Person | Deal owner |
| Priority | Select | `High` / `Medium` / `Low` |
| Account Tier | Select | See options below |
| Source | Select | `Outbound` / `Inbound` / `Referral` / `Event` |
| Interactions | Relation → Interactions | |
| Notes | Rich text | |
| PACTS — Pain | Number | 1–3 scale (see PACTS section) |
| PACTS — Authority | Number | 1–3 scale |
| PACTS — Capacity | Number | 1–3 scale |
| PACTS — Timeline | Number | 1–3 scale |
| PACTS — Strategic Fit | Number | 1–3 scale |
| PACTS Total | Formula | `prop("PACTS — Pain") + prop("PACTS — Authority") + prop("PACTS — Capacity") + prop("PACTS — Timeline") + prop("PACTS — Strategic Fit")` |
| PACTS Rating | Formula | See PACTS Rating formula below |

### Stage select options
| Option | Color |
|--------|-------|
| Discovery | Gray |
| Proposal | Yellow |
| Negotiation | Orange |
| Closed Won | Green |
| Closed Lost | Red |

### Account Tier select options
| Option | Description |
|--------|-------------|
| Tier 1 — Extreme User | High engagement, heavy users, reference customers |
| Tier 2 — Big Name | Brand value, strategic logos |
| Tier 3 — Explore | Early-stage, uncertain fit |

### Priority color recommendations
| Option | Color |
|--------|-------|
| High | Red |
| Medium | Yellow |
| Low | Gray |

### PACTS Scoring Framework

**Purpose**: Qualify deals objectively. Each dimension scored 1–3.

| Dimension | 1 — Weak | 2 — Moderate | 3 — Strong |
|-----------|----------|--------------|------------|
| **Pain** | Vague discomfort | Named problem, no urgency | Painful, active search for solution |
| **Authority** | No access to decision-maker | Influencer engaged | Decision-maker directly engaged |
| **Capacity** | No budget signal | Budget exists, not confirmed | Budget confirmed and earmarked |
| **Timeline** | No timeline | Soft timeline (6+ months) | Hard deadline or internal pressure |
| **Strategic Fit** | Poor ICP match | Partial fit | Strong ICP match, clear use case |

**PACTS Total**: sum of 5 dimensions (range: 5–15)

### PACTS Rating formula (Notion formula syntax)

```
if(prop("PACTS Total") >= 12, "🔴 HOT",
  if(prop("PACTS Total") >= 9, "🟡 WARM",
    if(prop("PACTS Total") >= 6, "🔵 COOL",
      "⚫ DISQUALIFY")))
```

> **Note**: Notion formulas cannot use select-type output. PACTS Rating is a text formula. If you prefer a visual select (for filtering/grouping), replace the formula with a manual Select property using the same 4 options and update it manually, or via n8n automation.

---

## 4. Interactions DB

**DB name**: `Interactions`

| Property | Type | Options / Notes |
|----------|------|-----------------|
| Subject | **Title** | Email subject line, or description (e.g. "Intro call — BnF") |
| Type | Select | `Email` / `Call` / `Meeting` / `LinkedIn` / `Other` |
| Date | Date | Interaction date/time |
| Direction | Select | `Inbound` / `Outbound` |
| Contact | Relation → Contacts | |
| Deal | Relation → Deals | Optional — link if deal-related |
| Summary | Rich text | Manual note or Haiku-generated one-liner (Phase 4) |
| Priority | Select | `High` / `Medium` / `Low` |
| Action Type | Select | `new_lead` / `existing_update` / `meeting_request` / `follow_up` / `irrelevant` |
| Next Action | Text | What to do next |
| Next Action Date | Date | When to follow up |
| Sender | Email | Sender address (populated by n8n in Phase 4) |
| Gmail Thread ID | Text | For grouping threads (Phase 4) |
| Gmail Message ID | Text | For deep-linking into Gmail (Phase 4) |

> **Note**: For manually logged interactions (calls, meetings), leave Gmail-specific fields empty. Full email body is stored in the page content, not in properties.

### Type color recommendations
| Option | Color |
|--------|-------|
| Email | Blue |
| Call | Green |
| Meeting | Purple |
| LinkedIn | Blue |
| Other | Gray |

### Direction color recommendations
| Option | Color |
|--------|-------|
| Inbound | Green |
| Outbound | Orange |

---

## Back-Relations Checklist

After creating all 4 databases, verify these back-relations are synced (Notion creates them automatically when you add the first relation, but check both sides):

- [ ] Companies → Contacts (synced property name: `Contacts`)
- [ ] Companies → Deals (synced property name: `Deals`)
- [ ] Contacts → Company (synced property name: `Contacts` on Companies side)
- [ ] Contacts → Deals (synced property name: `Contact` on Deals side)
- [ ] Contacts → Interactions (synced property name: `Contact` on Interactions side)
- [ ] Deals → Interactions (synced property name: `Deal` on Interactions side)

---

## Recommended Views to Create

### Contacts DB
- **All Contacts** — default table, sorted by Name
- **By Status** — group by Status
- **By Owner** — filter by Owner = me

### Companies DB
- **All Companies** — default table
- **Active** — filter Status = Active or Partner

### Deals / Pipeline
- **Pipeline Board** — board view, grouped by Stage
- **Pipeline Table** — table, sorted by Close Date
- **Hot Deals** — filter PACTS Rating = 🔴 HOT
- **My Deals** — filter Owner = me

### Interactions
- **Recent** — table, sorted by Date descending
- **Follow-ups** — filter Next Action Date is not empty, sorted by Next Action Date
- **By Contact** — group by Contact
