# Lemlist MCP via n8n — Operation Coverage (Appendix B)

Source: Custom n8n workflow using HTTP Request nodes against the Lemlist API.

**Instructions:** After running `test-checklist.md`, update the `Tested` and `Notes` columns.

---

## Coverage Table

| # | Operation | Lemlist API Endpoint | MCP Tool Name | In Custom Workflow | Tested | Notes |
|---|-----------|---------------------|---------------|-------------------|--------|-------|
| 1 | List all campaigns | `GET /api/campaigns` | `list_campaigns` | ✅ Built | ⬜ | |
| 2 | Get campaign stats | `GET /api/campaigns/{id}` | `get_campaign_stats` | ✅ Built | ⬜ | Returns campaign details + stats |
| 3 | Create a lead | `POST /api/campaigns/{id}/leads/{email}` | `create_lead` | ✅ Built | ⬜ | Adds lead to a specific campaign |
| 4 | Get a lead | `GET /api/campaigns/{id}/leads/{email}` | `get_lead` | ✅ Built | ⬜ | Lookup by email within a campaign |
| 5 | Delete a lead | `DELETE /api/campaigns/{id}/leads/{email}` | `delete_lead` | ✅ Built | ⬜ | Removes lead from a campaign |
| 6 | Get all activities | `GET /api/activities` | `get_activities` | ✅ Built | ⬜ | Lists events (sent, opened, clicked, replied, bounced) |

---

## Operations Not in Scope (v1)

The following Lemlist API capabilities are **not included** in this custom workflow. They can be added later as needed.

| # | Operation | Lemlist API Endpoint | Scope | Notes |
|---|-----------|---------------------|-------|-------|
| 7 | Unsubscribe a lead | `POST /api/campaigns/{id}/leads/{email}/unsubscribe` | Future | Campaign-level unsubscribe |
| 8 | Enrich a lead | `POST /api/enrich` | Future | Enriches by email; consumes credits |
| 9 | Enrich a person | `POST /api/enrich` | Future | Enriches by email or LinkedIn URL |
| 10 | Get enrichment result | `GET /api/enrich/{id}` | Future | Async result fetch |
| 11 | Add to unsubscribe list | `POST /api/unsubscribes` | Future | Global unsubscribe list |
| 12 | Delete from unsubscribe list | `DELETE /api/unsubscribes` | Future | Global unsubscribe list |
| 13 | Get unsubscribed emails | `GET /api/unsubscribes` | Future | Global unsubscribe list |
| 14 | Get team info | `GET /api/team` | Future | Returns team name, seats, owner |
| 15 | Update lead properties | `PATCH /api/leads/{email}` | Future | Not in original template either |

> **Expansion plan:** Once the 6 priority operations are validated, additional operations can be added by creating new HTTP Request nodes in the n8n workflow and connecting them to the MCP Server Trigger. No structural changes required.

---

## Operations Not Available via Lemlist API

| Operation | Workaround |
|-----------|------------|
| Pause / resume a campaign | Use Lemlist UI directly |
| Duplicate a campaign | Use Lemlist UI |
| Create campaign | Use Lemlist UI |
| Import leads in bulk (CSV) | Use Lemlist UI bulk import |
| Webhook management | Configure in Lemlist Settings |

---

## Coverage Summary

| Category | Ops in workflow | Tested | Out of scope (v1) |
|----------|----------------|--------|--------------------|
| Campaign management | 2 | ⬜ 0/2 | — |
| Lead management | 3 | ⬜ 0/3 | Unsubscribe (1 op) |
| Activity | 1 | ⬜ 0/1 | — |
| Enrichment | 0 | — | 3 ops |
| Unsubscribe list | 0 | — | 3 ops |
| Team | 0 | — | 1 op |
| **Total in workflow** | **6** | **⬜ 0/6 — pending live test** | **8 ops deferred** |

Update this table after completing `test-checklist.md`.
