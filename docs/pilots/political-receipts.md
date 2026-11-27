# Political Receipts read-only pilot

This design supports `CORE-01`. The master plan's Home acceptance gate remains in force before an independent module routing pilot. Political Receipts retains its `PR-04` acceptance and `PR-05` usability work, including authority over publishing decisions and provider operations.

| Proposed query | Minimal result | Proposed resource scope |
| --- | --- | --- |
| `status.read` | Service and dispatcher status, observation time, freshness, and source | `pr.status.read` |
| `calendar.read` | Bounded date-range and paginated calendar entries, opaque package/job references, intended slot, channel and observed reservation state | `pr.calendar.read` scoped to permitted channels |
| `delivery.read` | Job-correlated application state, recorded provider reservation/observation, timestamps, reconciliation outcome and recorded public URL if confirmed | `pr.delivery.read` scoped to permitted channels/jobs |

Use half-open UTC calendar windows and display editorial times in America/New_York. Every response keeps observations and their provenance distinct. A reservation means scheduled. Confirmed delivery requires authoritative recorded delivery evidence. Missing, stale, conflicting, or ambiguous evidence yields an explicit unknown, stale, or needs-review result. The query reports discrepancies for human follow-up. It does not repair jobs, contact Buffer or refresh provider data.

The adapter projects approved, authenticated reads owned by PR. First prove the contract entirely against synthetic fixtures. A future source mapping should inspect only the read surfaces for status, calendar and delivery. The [AEGIS handoff](https://github.com/SpatialPayl0ad/aegis/blob/main/docs/WORK_SESSION_HANDOFF.md) identifies PR's existing publishing/reconciliation implementation for state semantics. Availability of a suitable authenticated read interface is open. If a projection is missing, propose a separately scoped PR-owned endpoint. Exclude editorial content, source material, credentials, and internal provider details from the projection.

Acceptance fixtures cover healthy and unavailable status, bounded calendar pagination and time zone conversion, reserved versus delivered, stale observations, and conflicting or missing provider evidence. Negative fixtures cover missing or revoked grants, wrong environment or channel, unsupported versions, invalid input, and command attempts. Verify zero writes and zero outbound provider calls. Separate approval and the applicable CORE-01 acceptance gate precede any isolated staging integration. Disable the registry enrollment to roll back a future connection.
