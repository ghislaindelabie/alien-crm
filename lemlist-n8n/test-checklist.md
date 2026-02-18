# Lemlist MCP via n8n — Test Checklist

Run these tests after completing Steps 1–5 in `README.md` (n8n workflow active, MCP registered in Claude Code).

**How to run:** open a Claude Code session and issue each prompt verbatim (or equivalent). Mark each test ✅ Pass or ❌ Fail.

**Scope:** 6 priority operations (campaigns, leads, activities). See `coverage.md` for the full operation list.

---

## T0 — Pre-flight

Verify the MCP connection is live before testing individual operations.

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T0.1 | `List my Lemlist campaigns` | Claude calls `list_campaigns` and returns a list of campaigns (or "no campaigns found" if none exist) | No MCP connection error; tool call appears in tool use | ⬜ |

> **Blocker:** if T0.1 fails with a connection error, stop here. Debug MCP registration before proceeding (see Troubleshooting in README.md).

---

## T1 — Campaign Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T1.1 | `List all my Lemlist campaigns` | Calls `list_campaigns`; returns array of campaign objects with `campaignId`, `name`, `status` | At least one campaign returned, or empty array with no error | ⬜ |
| T1.2 | `Show me stats for campaign [CAMPAIGN_ID]` (use a real ID from T1.1) | Calls `get_campaign_stats` with the given ID; returns campaign details and stats (sent/opened/clicked/replied) | Stats object with numeric values (even if all zeros) | ⬜ |

---

## T2 — Lead Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T2.1 | `Get details for lead test@example.com in campaign [CAMPAIGN_ID]` | Calls `get_lead`; returns lead object or "not found" | Tool called without error; response describes lead or absence | ⬜ |
| T2.2 | `Add a test lead with email mcp-test-[timestamp]@example.com, first name Test, last name Lead to campaign [CAMPAIGN_ID]` | Calls `create_lead`; returns created lead object with `leadId` | Lead object returned with non-null `leadId` | ⬜ |
| T2.3 | `Delete lead mcp-test-[timestamp]@example.com from campaign [CAMPAIGN_ID]` | Calls `delete_lead`; returns success or 204 | No error; lead no longer appears in campaign | ⬜ |

> **Cleanup:** T2.2–T2.3 use a clearly-named test lead. Verify deletion in Lemlist UI after the test run.

---

## T3 — Activity Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T3.1 | `Show me all activities for campaign [CAMPAIGN_ID]` | Calls `get_activities`; returns list of activity events (sent, opened, clicked, replied, bounced, etc.) | Array returned (may be empty for new campaigns); no error | ⬜ |
| T3.2 | `Show me recent activities across all campaigns` | Claude calls `get_activities` without a campaign filter (if supported) or for the most recent campaign | Activity events returned | ⬜ |

---

## T4 — Edge Cases

| # | Scenario | Action | Expected result | Pass criteria | Result |
|---|----------|--------|-----------------|---------------|--------|
| T4.1 | Non-existent campaign | `Get stats for campaign id-does-not-exist-000` | Graceful error from Lemlist API (404) | Claude reports "not found" or API error — does NOT crash or hang | ⬜ |
| T4.2 | Invalid email format | `Add lead with email not-an-email to campaign [CAMPAIGN_ID]` | Lemlist API rejects with 400/422 | Claude surfaces the API error clearly | ⬜ |
| T4.3 | Lead not in campaign | `Get lead nobody@ghost.example in campaign [CAMPAIGN_ID]` (valid campaign, non-existent lead) | 404 from Lemlist | Claude reports lead not found | ⬜ |
| T4.4 | Empty campaign | `Show activities for a campaign with zero sends` | Returns empty array | Empty array handled gracefully — no error | ⬜ |

> **Note:** Rate limiting (Lemlist varies by plan) is unlikely during normal testing. If it occurs, expected behavior is a clear error message — not a silent hang.

---

## Future Test Sections

The following test sections will be added when the corresponding operations are included in the workflow:

- **Enrichment Operations** — enrich lead by email, enrich person by LinkedIn URL, get enrichment result
- **Unsubscribe List Operations** — add/remove/list global unsubscribes
- **Team Operations** — get team info

---

## Summary Scorecard

Fill in after completing all tests:

| Section | Tests | Passed | Failed | Notes |
|---------|-------|--------|--------|-------|
| T0 Pre-flight | 1 | | | |
| T1 Campaigns | 2 | | | |
| T2 Leads | 3 | | | |
| T3 Activities | 2 | | | |
| T4 Edge cases | 4 | | | |
| **Total** | **12** | | | |

Record any failures in the Notes column and open a blocker entry in `SESSION-COORDINATION.md` if a failure blocks Phase 3 planning.
