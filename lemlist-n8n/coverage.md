# Lemlist MCP via n8n — Operation Coverage (Appendix B)

Source: n8n workflow template [#5233](https://n8n.io/workflows/5233-ai-agents-can-create-enrich-leads-with-this-lemlist-tool-mcp-server/)

**Instructions:** After running `test-checklist.md`, update the `Tested` and `Notes` columns.

---

## Coverage Table

| # | Operation | MCP Tool Name | Available via n8n #5233 | Tested | Notes |
|---|-----------|---------------|-------------------------|--------|-------|
| 1 | List all campaigns | `get_all_campaigns` | ✅ Yes | ⬜ | |
| 2 | Get campaign details | `get_a_campaign` | ✅ Yes | ⬜ | Requires `campaignId` |
| 3 | Get campaign stats | `get_campaign_stats` | ✅ Yes | ⬜ | Returns sent/opened/clicked/replied |
| 4 | Create a lead | `create_a_lead` | ✅ Yes | ⬜ | Adds lead to a specific campaign |
| 5 | Get a lead | `get_a_lead` | ✅ Yes | ⬜ | Lookup by email within a campaign |
| 6 | Delete a lead | `delete_a_lead` | ✅ Yes | ⬜ | Removes lead from a campaign |
| 7 | Unsubscribe a lead | `unsubscribe_a_lead` | ✅ Yes | ⬜ | Campaign-level unsubscribe |
| 8 | Get all activities | `get_all_activities` | ✅ Yes | ⬜ | Lists all events (sent, opened, clicked, replied, bounced) |
| 9 | Enrich a lead | `enrich_a_lead` | ✅ Yes | ⬜ | Enriches by email; consumes credits |
| 10 | Enrich a person | `enrich_a_person` | ✅ Yes | ⬜ | Enriches by email or LinkedIn URL |
| 11 | Get enrichment result | `get_enrichment_result` | ✅ Yes | ⬜ | Async result fetch for jobs from ops 9–10 |
| 12 | Add to unsubscribe list | `add_to_unsubscribe_list` | ✅ Yes | ⬜ | Global unsubscribe list |
| 13 | Delete from unsubscribe list | `delete_from_unsubscribe_list` | ✅ Yes | ⬜ | Global unsubscribe list |
| 14 | Get unsubscribed emails | `get_unsubscribed_emails` | ✅ Yes | ⬜ | Global unsubscribe list |
| 15 | Get team info | `get_team_info` | ✅ Yes | ⬜ | Returns team name, seats, owner |

---

## Operations Not Available in Template #5233

The following Lemlist API capabilities are **not exposed** by template #5233 and therefore not available via this MCP integration:

| Operation | Lemlist API endpoint | Workaround |
|-----------|---------------------|------------|
| Update lead properties | `PATCH /leads/{email}` | Delete and recreate lead, or update directly in Lemlist UI |
| Pause / resume a campaign | `POST /campaigns/{id}/pause` | Use Lemlist UI directly |
| Duplicate a campaign | — | Use Lemlist UI |
| List sequences / steps | `GET /campaigns/{id}/sequences` | Not available via MCP |
| Get sequence schedule | — | Not available via MCP |
| Create campaign | `POST /campaigns` | Not available via MCP |
| Import leads in bulk (CSV) | — | Use Lemlist UI bulk import |
| Webhook management | `POST /hooks` | Configure in Lemlist Settings |
| Team member management | — | Use Lemlist UI |

> **Note on sequences:** n8n template #5233 does not expose sequence-level operations (list steps, get schedule, pause/resume individual steps). If sequence management via MCP is needed, a custom n8n workflow would need to be built wrapping the Lemlist API endpoints directly.

---

## Coverage Summary

| Category | Total ops in template | Tested | Gap |
|----------|-----------------------|--------|-----|
| Campaign management | 3 | ⬜ 0/3 | None — all major ops covered |
| Lead management | 4 | ⬜ 0/4 | Update lead not available |
| Activity | 1 | ⬜ 0/1 | None |
| Enrichment | 3 | ⬜ 0/3 | None |
| Unsubscribe list | 3 | ⬜ 0/3 | None |
| Team | 1 | ⬜ 0/1 | None |
| Sequences | 0 | — | ❌ Not in template |
| Campaign CRUD (create/pause) | 0 | — | ❌ Not in template |
| **Total available** | **15** | **⬜ 0/15** | |

Update this table after completing `test-checklist.md`.
