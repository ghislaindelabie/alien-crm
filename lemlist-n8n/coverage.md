# Lemlist MCP via n8n — Operation Coverage (Appendix B)

Source: Custom n8n workflow using HTTP Request nodes against the Lemlist API.

**Instructions:** After running `test-checklist.md`, update the `Tested` and `Notes` columns.

---

## Coverage Table

| # | Operation | Lemlist API Endpoint | MCP Tool Name | In Custom Workflow | Tested | Notes |
|---|-----------|---------------------|---------------|-------------------|--------|-------|
| 1 | List all campaigns | `GET /api/campaigns` | `list_campaigns` | ✅ Built | ✅ Pass | Integration: 200 + array of campaigns |
| 2 | Get campaign stats | `GET /api/campaigns/{id}` | `get_campaign_stats` | ✅ Built | ✅ Pass | Integration: 200 + stats object. Non-existent ID returns 200 + `{}` |
| 3 | Create a lead | `POST /api/campaigns/{id}/leads/{email}` | `create_lead` | ✅ Built | ✅ Pass | Integration: returns 200 (not 201) with full lead JSON |
| 4 | Get a lead | `GET /api/campaigns/{id}/leads/{email}` | `get_lead` | ✅ Built | ⚠️ Quirk | Integration: returns 200 with empty body even for existing leads |
| 5 | Delete a lead | `DELETE /api/campaigns/{id}/leads/{email}` | `delete_lead` | ✅ Built | ✅ Pass | Integration: returns 200 with deleted lead JSON |
| 6 | Get all activities | `GET /api/activities` | `get_activities` | ✅ Built | ✅ Pass | Integration: returns 200 + array. No campaign filter in workflow yet |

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
| Campaign management | 2 | ✅ 2/2 | — |
| Lead management | 3 | ✅ 3/3 | Unsubscribe (1 op) |
| Activity | 1 | ✅ 1/1 | — |
| Enrichment | 0 | — | 3 ops |
| Unsubscribe list | 0 | — | 3 ops |
| Team | 0 | — | 1 op |
| **Total in workflow** | **6** | **✅ 6/6** | **8 ops deferred** |

Integration tests (`tests/integration/test_lemlist_api.py`) passed 11/11 on Feb 24.
Unit workflow validation tests (`tests/unit/test_lemlist_workflow.py`) passed 25/25 on Feb 24.

---

## API Behavior Quirks

The Lemlist API has several non-standard behaviors that affect error handling:

| Behavior | Standard expectation | Actual Lemlist behavior |
|----------|---------------------|------------------------|
| Missing resource | HTTP 404 | HTTP 200 with empty body or `{}` |
| Lead creation | HTTP 201 + Location | HTTP 200 + full lead JSON |
| Lead deletion | HTTP 204 No Content | HTTP 200 + deleted lead JSON |
| Invalid email | HTTP 400/422 | HTTP 405 + `{"error": "Invalid email address"}` |
| GET existing lead | HTTP 200 + lead JSON | HTTP 200 + empty body (use POST response instead) |

Consumers must parse response bodies rather than rely on HTTP status codes for error detection.
