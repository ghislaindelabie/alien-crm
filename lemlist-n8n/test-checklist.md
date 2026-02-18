# Lemlist MCP via n8n — Test Checklist

Run these tests after completing Steps 1–5 in `README.md` (n8n workflow active, MCP registered in Claude Code).

**How to run:** open a Claude Code session and issue each prompt verbatim (or equivalent). Mark each test ✅ Pass or ❌ Fail.

---

## T0 — Pre-flight

Verify the MCP connection is live before testing individual operations.

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T0.1 | `List my Lemlist campaigns` | Claude calls `get_all_campaigns` and returns a list of campaigns (or "no campaigns found" if none exist) | No MCP connection error; tool call appears in tool use | ⬜ |
| T0.2 | `Show me my Lemlist team info` | Claude calls `get_team_info` and returns team name, seats, owner | Response includes at least one team field | ⬜ |

> **Blocker:** if T0.1 fails with a connection error, stop here. Debug MCP registration before proceeding (see Troubleshooting in README.md).

---

## T1 — Campaign Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T1.1 | `List all my Lemlist campaigns` | Calls `get_all_campaigns`; returns array of campaign objects with `campaignId`, `name`, `status` | At least one campaign returned, or empty array with no error | ⬜ |
| T1.2 | `Get details for campaign [CAMPAIGN_ID]` (use a real ID from T1.1) | Calls `get_a_campaign` with the given ID; returns name, schedule, senderEmail | Full campaign object returned | ⬜ |
| T1.3 | `Show me stats for campaign [CAMPAIGN_ID]` | Calls `get_campaign_stats`; returns sent/opened/clicked/replied counts | Stats object with numeric values (even if all zeros) | ⬜ |

---

## T2 — Lead Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T2.1 | `Get details for lead test@example.com in campaign [CAMPAIGN_ID]` | Calls `get_a_lead`; returns lead object or "not found" | Tool called without error; response describes lead or absence | ⬜ |
| T2.2 | `Add a test lead with email mcp-test-[timestamp]@example.com, first name Test, last name Lead to campaign [CAMPAIGN_ID]` | Calls `create_a_lead`; returns created lead object with `leadId` | Lead object returned with non-null `leadId` | ⬜ |
| T2.3 | `Unsubscribe lead mcp-test-[timestamp]@example.com from campaign [CAMPAIGN_ID]` | Calls `unsubscribe_a_lead`; returns success confirmation | No error returned | ⬜ |
| T2.4 | `Delete lead mcp-test-[timestamp]@example.com from campaign [CAMPAIGN_ID]` | Calls `delete_a_lead`; returns success or 204 | No error; lead no longer appears in campaign | ⬜ |

> **Cleanup:** T2.2–T2.4 use a clearly-named test lead. Verify deletion in Lemlist UI after the test run.

---

## T3 — Activity Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T3.1 | `Show me all activities for campaign [CAMPAIGN_ID]` | Calls `get_all_activities`; returns list of activity events (sent, opened, clicked, replied, bounced, etc.) | Array returned (may be empty for new campaigns); no error | ⬜ |
| T3.2 | `Show me recent activities across all campaigns` | Claude calls `get_all_activities` without a campaign filter (if supported) or for the most recent campaign | Activity events returned | ⬜ |

---

## T4 — Enrichment Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T4.1 | `Enrich the lead with email [real-email@domain.com]` | Calls `enrich_a_lead`; returns enrichment job ID or immediate data | Job ID or enrichment data returned | ⬜ |
| T4.2 | `Enrich person with LinkedIn URL https://linkedin.com/in/[handle]` | Calls `enrich_a_person` with LinkedIn URL; returns enrichment data or job ID | Tool called without error | ⬜ |
| T4.3 | `Get enrichment result for job [JOB_ID]` (use ID from T4.1 or T4.2) | Calls `get_enrichment_result`; returns enriched data fields | Data returned or "pending" status | ⬜ |

> **Note:** Enrichment consumes Lemlist credits. Use a real email/LinkedIn URL you already have in Lemlist to avoid unnecessary credit spend.

---

## T5 — Unsubscribe List Operations

| # | Action (prompt to Claude) | Expected result | Pass criteria | Result |
|---|---------------------------|-----------------|---------------|--------|
| T5.1 | `Show me all globally unsubscribed emails` | Calls `get_unsubscribed_emails`; returns list of emails on global unsubscribe list | List returned (may be empty); no error | ⬜ |
| T5.2 | `Add mcp-unsub-test@example.com to the global unsubscribe list` | Calls `add_to_unsubscribe_list`; returns confirmation | Success; email appears in T5.3 result | ⬜ |
| T5.3 | `Show me all globally unsubscribed emails` (re-run T5.1) | Email from T5.2 appears in list | mcp-unsub-test@example.com visible | ⬜ |
| T5.4 | `Remove mcp-unsub-test@example.com from the global unsubscribe list` | Calls `delete_from_unsubscribe_list`; returns success | Email removed; clean-up complete | ⬜ |

---

## T6 — Edge Cases

| # | Scenario | Action | Expected result | Pass criteria | Result |
|---|----------|--------|-----------------|---------------|--------|
| T6.1 | Non-existent campaign | `Get details for campaign id-does-not-exist-000` | Graceful error from Lemlist API (404) | Claude reports "not found" or API error — does NOT crash or hang | ⬜ |
| T6.2 | Invalid email format | `Add lead with email not-an-email to campaign [CAMPAIGN_ID]` | Lemlist API rejects with 400/422 | Claude surfaces the API error clearly | ⬜ |
| T6.3 | Lead not in campaign | `Get lead nobody@ghost.example in campaign [CAMPAIGN_ID]` (valid campaign, non-existent lead) | 404 from Lemlist | Claude reports lead not found | ⬜ |
| T6.4 | Empty campaign | `Show activities for a campaign with zero sends` | Returns empty array | Empty array handled gracefully — no error | ⬜ |
| T6.5 | Rate limiting | (If applicable) Send 10+ rapid requests in quick succession | n8n or Lemlist returns 429 | Claude reports rate limit error; does not retry in a loop | ⬜ |

> **Note on rate limiting (T6.5):** Lemlist rate limits vary by plan. During normal usage this is unlikely to trigger. If it does, the expected behavior is a clear error message — not a silent hang.

---

## Summary Scorecard

Fill in after completing all tests:

| Section | Tests | Passed | Failed | Notes |
|---------|-------|--------|--------|-------|
| T0 Pre-flight | 2 | | | |
| T1 Campaigns | 3 | | | |
| T2 Leads | 4 | | | |
| T3 Activities | 2 | | | |
| T4 Enrichment | 3 | | | |
| T5 Unsubscribe list | 4 | | | |
| T6 Edge cases | 5 | | | |
| **Total** | **23** | | | |

Record any failures in the Notes column and open a blocker entry in `SESSION-COORDINATION.md` if a failure blocks Phase 3 planning.
