# Blueprint: Deal Revenue Model & Dashboard

> **Status**: Decisions locked — ready for implementation
> **Branch**: `feature/revenue-dashboard` (from `v0.1.0`)
> **Dependencies**: Folk import complete (83 companies, 11 deals in Notion)

---

## 1. Problem Statement

The current Deals DB tracks pipeline stage (Discovery → Closed Won) and PACTS qualification, but lacks:
- **Deal type classification** (project vs. recurring revenue)
- **Revenue estimation** per year (ACV at deal level, ARR as aggregate)
- **Dashboard view** showing ARR trajectory, project revenue, coverage vs. targets

**Targets:**
- €200k ARR 2026
- €1M ARR 2027

---

## 2. Revenue Vocabulary

| Term | Scope | Definition |
|------|-------|-----------|
| **ACV** (Annual Contract Value) | Per deal | Expected annual revenue from one deal for a given year |
| **TCV** (Total Contract Value) | Per deal | Total value of the contract over its full duration |
| **ARR** (Annual Recurring Revenue) | Aggregate | Sum of all ACV for a given year (ARR deals only) |
| **Project Budget** | Per deal | Total fixed budget for a project-type deal |

---

## 3. Deal Type Model

### Two deal archetypes

| Type | Definition | Revenue fields used | Examples |
|------|-----------|---------------------|---------|
| **Project** | Bounded engagement: pilot, development, innovation call. Has start/end dates, fixed budget. | `Project Budget`, `TCV` | LDS pilot Q1 26, POC data streaming, F2030 |
| **ARR** | Recurring contract with a content owner or AI consumer. Revenue estimated per calendar year. | `ACV 2026`, `ACV 2027`, `TCV` | OpenAIRE subscription, BnF data license |

### New Deals DB properties

| Property | Type | Purpose |
|----------|------|---------|
| `Deal Type` | Select: `Project` / `ARR` | Classify the deal |
| `Client Role` | Select: `Content Owner` / `AI Consumer` / `Both` | Per-deal marketplace side |
| `Start Date` | Date | Project start or ARR contract start |
| `End Date` | Date | Project end or ARR renewal date |
| `Project Budget` | Number (€) | Total project value (Project deals) |
| `ACV 2026` | Number (€) | Annual contract value for 2026 (ARR deals) |
| `ACV 2027` | Number (€) | Annual contract value for 2027 (ARR deals) |
| `TCV` | Number (€) | Total contract value over full duration (all deal types) |

### Existing property: `Value`

**Kept as-is.** `Value` = quick-glance headline deal value (regardless of type). `Project Budget`, `ACV 2026/2027`, and `TCV` are the precise fields used for dashboard calculations.

---

## 4. Weighted Pipeline & Coverage Formulas

### Stage weights (5 stages)

| Notion Stage | Weight |
|-------------|--------|
| Discovery | 10% |
| Proposal | 40% |
| Negotiation | 70% |
| Closed Won | 100% |
| Closed Lost | 0% |

### Notion formula properties to add

| Formula Property | Logic |
|-----------------|-------|
| `Stage Weight` | Inlined stage → weight mapping (see below) |
| `Weighted ACV 2026` | `ACV 2026 × Stage Weight` (ARR deals; 0 for Projects) |
| `Weighted ACV 2027` | `ACV 2027 × Stage Weight` (ARR deals; 0 for Projects) |
| `Weighted Project Value` | `Project Budget × Stage Weight` (Project deals; 0 for ARR) |

**Stage Weight formula (Notion syntax):**
```
if(prop("Stage") == "Closed Won", 1,
  if(prop("Stage") == "Negotiation", 0.7,
    if(prop("Stage") == "Proposal", 0.4,
      if(prop("Stage") == "Discovery", 0.1, 0))))
```

**Weighted ACV 2026 formula:**
```
if(prop("Deal Type") == "ARR",
  prop("ACV 2026") * prop("Stage Weight"),
  0)
```

> **Note**: If Notion doesn't allow referencing a formula from another formula, we inline the stage weight into each weighted formula directly.

---

## 5. Dashboard Architecture

### Decided approach: Hybrid (Notion views + Python script + Claude MCP)

```
┌─────────────────────────────────────────────────────┐
│              Notion Dashboard Page                    │
│                                                       │
│  ┌─────────────────────────────────────────────┐     │
│  │  🔄 COMPUTED KPIs (updated by script)       │     │
│  │  Last updated: 2026-03-11                    │     │
│  │                                               │     │
│  │  ARR 2026: €XX / €200k target (XX%)          │     │
│  │  ARR 2027: €XX / €1M target (XX%)            │     │
│  │  Weighted ARR 2026: €XX (coverage: X.Xx)     │     │
│  │  Project pipeline: €XX (weighted: €XX)       │     │
│  │  ...more KPIs...                              │     │
│  └─────────────────────────────────────────────┘     │
│                                                       │
│  ┌─────────────────────────────────────────────┐     │
│  │  📊 LIVE VIEWS (native Notion, always fresh) │     │
│  │                                               │     │
│  │  [ARR Pipeline 2026]  — linked DB view        │     │
│  │  [ARR Pipeline 2027]  — linked DB view        │     │
│  │  [Projects Pipeline]  — linked DB view        │     │
│  │  [Pipeline Board]     — board by Stage        │     │
│  └─────────────────────────────────────────────┘     │
│                                                       │
└─────────────────────────────────────────────────────┘
```

### Layer responsibilities

| Layer | What it does | Update frequency |
|-------|-------------|-----------------|
| **Notion formula properties** | Per-deal weighted values (Stage Weight, Weighted ACV, etc.) | Live (automatic) |
| **Notion linked DB views** | Filtered/sorted deal lists, board view | Live (automatic) |
| **Python script** (`scripts/dashboard.py`) | Aggregates: ARR totals, coverage ratios, pipeline health, stale deals. Writes computed KPIs to a callout block on the dashboard page. | On demand (`--notion` flag) or weekly |
| **Claude MCP / skill** | Helps user interact with deals, update properties, answer questions. Does NOT compute KPIs — delegates to script or reads dashboard page. | Interactive |

### Dashboard page layout

The dashboard page will clearly label each section:

1. **Header**: "Revenue Dashboard — Alien Intelligence CRM"
2. **Callout block** (🔄): "Computed KPIs — last updated {date}. Run `python scripts/dashboard.py --notion` to refresh."
   - ARR closed + pipeline by year
   - Coverage ratios
   - Pipeline health summary
3. **Divider**
4. **Section**: "ARR Pipeline 2026" — linked Deals view, filtered
5. **Section**: "ARR Pipeline 2027" — linked Deals view, filtered
6. **Section**: "Projects Pipeline" — linked Deals view, filtered
7. **Section**: "Pipeline Board" — board view grouped by Stage

---

## 6. KPI Catalog

### Revenue KPIs (computed by script)

| KPI | Formula | Target |
|-----|---------|--------|
| **ARR 2026 Closed** | Σ ACV 2026 where Stage = Closed Won | €200k |
| **ARR 2026 Pipeline (unweighted)** | Σ ACV 2026 where Stage ∉ {Closed Won, Closed Lost} | — |
| **ARR 2026 Pipeline (weighted)** | Σ Weighted ACV 2026 for open deals | — |
| **ARR 2027 Closed** | Σ ACV 2027 where Stage = Closed Won | €1M |
| **ARR 2027 Pipeline (unweighted)** | Σ ACV 2027 where Stage ∉ {Closed Won, Closed Lost} | — |
| **ARR 2027 Pipeline (weighted)** | Σ Weighted ACV 2027 for open deals | — |
| **Project Revenue Closed** | Σ Project Budget where Stage = Closed Won | — |
| **Project Pipeline (weighted)** | Σ Weighted Project Value for open deals | — |

### Coverage KPIs (computed by script)

| KPI | Formula | Healthy |
|-----|---------|---------|
| **Raw Coverage 2026** | (ARR 2026 Closed + Pipeline unweighted) ÷ €200k | ≥ 3× |
| **Weighted Coverage 2026** | (ARR 2026 Closed + Pipeline weighted) ÷ €200k | ≥ 1.5× |
| **Raw Coverage 2027** | Same for 2027 ÷ €1M | ≥ 3× |
| **Weighted Coverage 2027** | Same weighted ÷ €1M | ≥ 1.5× |
| **Gap to Target 2026** | €200k − ARR 2026 Closed | — |
| **Gap to Target 2027** | €1M − ARR 2027 Closed | — |

### Pipeline Health KPIs (computed by script)

| KPI | What it shows |
|-----|---------------|
| **Deals by Stage** | Count per stage |
| **Revenue by Stage** | Σ ACV/Budget per stage |
| **ARR by Client Role** | Content Owners vs. AI Consumers |
| **Stale deals** | Open deals with no Notion update > 30 days |
| **Average deal age** | Days since creation, by stage |
| **PACTS distribution** | HOT / WARM / COOL / DISQUALIFY counts |
| **Win rate** | Closed Won ÷ (Closed Won + Closed Lost) |

---

## 7. Decisions (locked)

| # | Decision | Choice |
|---|----------|--------|
| 1 | `Value` property | **Keep** as headline value. Add `Project Budget`, `ACV 2026/2027`, `TCV` alongside |
| 2 | Stage weights | **5 stages** with Discovery=10%, Proposal=40%, Negotiation=70%, Won=100%, Lost=0% |
| 3 | `Client Role` location | **Deals DB** — per-deal, more flexible (company can be both roles across deals) |
| 4 | ARR year columns | **Fixed**: `ACV 2026`, `ACV 2027`. Add `ACV 2028` when needed |
| 5 | Dashboard approach | **Hybrid**: Notion views (live) + Python script (computed KPIs) + Claude MCP (user interaction, not compute) |
| 6 | Currency | **EUR** — targets: €200k (2026), €1M (2027) |

---

## 8. Implementation Phases

### Phase 1: Schema updates
- Add new properties to Deals DB via Notion API
- Add Notion formula properties (Stage Weight, Weighted ACV 2026/2027, Weighted Project Value)
- Update `schemas.md` documentation
- Update unit tests for new schema
- Script: `scripts/update_deals_schema.py` (or manual via Notion UI — API can't create DB properties, only page properties)

> **Notion API limitation**: The Notion API cannot add new properties to a database. Properties must be added manually in the Notion UI, then the script can set values. The implementation script will document exactly which properties to create and their configuration.

### Phase 2: Dashboard page + views
- Create dashboard page (child of CRM parent page)
- Create linked DB views with filters
- Add callout block for computed KPIs (initially with placeholder text)

### Phase 3: Python dashboard script (`scripts/dashboard.py`)
- Query Deals DB, compute all KPIs from Section 6
- Terminal output (default): formatted table
- `--notion` flag: update the dashboard page's callout block with fresh KPIs
- `--json` flag: machine-readable output for future integrations

```bash
python scripts/dashboard.py              # Print KPI report to terminal
python scripts/dashboard.py --notion     # Update Notion dashboard page
python scripts/dashboard.py --json       # JSON output
```

### Phase 4: Populate existing deals
- Classify 11 imported deals (Deal Type, Client Role)
- Add ACV/Budget values where known
- Add any missing active deals (BnF, OpenAIRE, Mediawan, etc.)

### Phase 5: Weekly review integration
- Document the Friday review process using the dashboard
- Claude MCP skill for deal interaction (update stages, add notes as comments, review stale deals)

---

## 9. Resolved Questions

| # | Question | Answer |
|---|----------|--------|
| 1 | Price sheet / ACV model | Not needed now. ACV is a single total per deal per year (setup + subscription + usage + services). Separate issue for price sheet. |
| 2 | Existing deal classification | Implemented with best guess. User will update manually. |
| 3 | Missing deals | User handles adding new deals (BnF, Mediawan, etc.) |
| 4 | Company statuses | Planned changes (Prospect→Lead, Active→Negotiation, Partner→Active Client) but not finalized. Will be a separate update. |
| 5 | Dashboard page location | Child of CRM parent page (`30bee0eb36408024b5e0f379651d8cf8`) |
