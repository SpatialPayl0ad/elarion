# Decision register

| Date (ET) | Decision | Authority or work item |
| --- | --- | --- |
| 2026-11-15 | ELARION owns parent orchestration. AEGIS owns Home. Political Receipts, AMS Toolkit, and GHOST retain their domain and trust boundaries. | [Canonical architecture](https://github.com/SpatialPayl0ad/aegis/blob/main/docs/architecture/ELARION_PLATFORM_ARCHITECTURE.md) |
| 2026-11-27 | ELARION Next develops in its own repository and environments. Present Day apps retain their deployments, data, and operational authority. | Foundation Session 001 |
| 2026-11-27 | Contract v1 uses authenticated enrollment, independent capability grants, and versioned interfaces or adapters. | CORE-01 design |
| 2026-11-27 | Political Receipts is the first planned independent module pilot. Its scope is read-only status, calendar, and delivery reconciliation evidence. | CORE-01 design with PR-04/05 boundaries |
| 2026-11-27 | The AEGIS master plan retains cross-module priorities and release gates pending an explicit coordinated migration. | [Canonical master plan](https://github.com/SpatialPayl0ad/aegis/blob/main/docs/ELARION_MASTER_PLAN.md) |
| 2026-11-27 | Adopt synthetic JSON Schema 2020-12 fixtures and a local binding test double for `status.read`. Freshness, provenance, and binding conventions remain fixture-local pending review. | [CORE-01 validation](../contracts/v1/status/README.md) |
| 2026-11-27 | Validate calendar reads with half-open UTC windows, stable snapshot pagination, and separate intended slots and reservation observations. Test bounds and cursor representation are fixture-local. | [CORE-01 calendar validation](../contracts/v1/calendar/README.md) |
| 2026-11-27 | Validate delivery with separate application and provider observations, and require fresh attributable Facebook evidence and unique submission ownership before confirmation. Authority and freshness conventions are fixture-local. | [CORE-01 delivery validation](../contracts/v1/delivery/README.md) |
| 2026-11-28 | Consolidate source authority, historical evidence, observation freshness, scoped identity and delegation, error handling, isolation and cursor requirements. Prioritize a narrow offline PR-owned Status projection for the next authorized task. | [Contract v1 policy](../contracts/v1/README.md#read-only-pilot-policy) and [PR feasibility](pilots/political-receipts.md#read-interface-feasibility) |
| 2026-11-28 | Validate trusted Status delegation with opaque synthetic bearer handles and server-owned claims. Check current grant state on every invocation and construct `VerifiedGrant` only after verification. Transport and identity architecture remain open. | [CORE-01 offline harness](https://github.com/SpatialPayl0ad/pr-publishing/commit/ff48b24132af27a8f1d68b2dfa882cb09aab1a26) |
