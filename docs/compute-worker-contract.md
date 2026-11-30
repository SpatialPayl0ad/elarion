# Compute worker contract — offline candidate
2026-11-30. Supporting CORE-01 design; no production enrollment or network access authorized.

## State and authority
Coordinator owns node enrollment, workload classification, model qualification, queue and lease state. Worker may only decline or execute granted bounded compute; no module credentials or side-effect authority. All IDs opaque, environment scoped. Worker reports are untrusted capacity hints, never grants.

Node states: DISABLED (initial and reboot default), IDLE, BUSY, DRAINING, UNAVAILABLE, REVOKED. Only IDLE with explicit local opt-in, current authenticated enrollment and fresh heartbeat is schedulable. Revocation overrides every other state. Local disable/activity/thermal or power fault stops acceptance and cancels active work. Coordinator never overrides a local refusal.
Task states: QUEUED, LEASED, RUNNING, CANCEL_PENDING, SUCCEEDED, FAILED, EXPIRED. Only a valid current lease may commit a result; terminal result immutable. Coordinator time is authoritative; use monotonic local timeout for worker cancellation. Coordinator must not assume disconnected worker stopped. Reassign only pure/idempotent tasks after expiry; never replay external effects.

## Candidate message fields
- Enrollment record: node_id, environment_id, class, allowed_data_classes, allowed_task_types, revoked_at, identity_binding.
- Heartbeat: node_id, boot_id, sequence, local_enabled, state, CPU/GPU/RAM available budget, model digests, thermal_ok, AC_ok. No usernames, process names, input contents or personal identifiers.
- Task: task_id, environment_id, type, data_class, input_digest, qualified_model_digest (optional), resource_requirements, deadline, idempotency_key.
- Lease: lease_id, task_id, node_id, boot_id, attempt, issued_at, expires_at, input_digest, policy_revision. Authenticated delivery only, scoped to one node/task.
- Result: lease_id, task_id, attempt, output_digest, output, status, measured resources. Coordinator validates current authorization, digest, schema, lease and deadline before accepting. No task output interpreted as authority.
- Cancel: lease_id, reason code; worker acknowledges cancellation and release of resources. No acceptance of late results after cancel request.

## Scheduler
Filter by environment, enrollment, heartbeat freshness, explicit opt-in, power/thermal status, allowed workload/data type, qualified exact model, measured available resource budget, deadline. Rank only eligible nodes by cost/latency/availability; deterministic tie-break. If no eligible node, retain queued work with explicit reason. No paid or external fallback. Only synthetic/public nonsensitive payloads on opportunistic nodes initially. Data classification performed before dispatch, deny unknown. No autonomous network fetch or tool execution by shared worker.

## Suggested initial test-only timing
Heartbeat 5 s, stale after 15 s, lease 30 s, renewal only while still eligible; all values fixture-local, not production defaults. Cancellation target <=2 s to stop accepting tasks; GPU release target <=5 s measured, not guaranteed. If runtime cannot meet local priority target, GPU work stays disabled. No forced termination of games or user apps. Use bounded CPU-only tasks first.

## Offline acceptance cases
1. Disabled/rebooted/revoked worker never scheduled.
2. Stale heartbeat or replayed sequence denied; previous boot ID invalid.
3. Wrong environment, data classification or model digest denied.
4. Insufficient CPU/GPU/RAM, unsafe power/thermal or game activity denies dispatch.
5. No eligible worker leaves queued task; no cloud call.
6. Local disable/game activity causes cancellation and blocks new work.
7. Wrong node, lease, attempt or digest rejected.
8. Late result after expiry/cancel rejected.
9. Duplicate identical result is idempotent; conflicting duplicate rejected.
10. Retry after expiry creates fresh lease; prior result cannot overwrite.
11. Revocation between execution and result denies acceptance.
12. Worker receives no production credentials or protected payloads.
13. Router cannot select unqualified model or expand authority.
14. Audit records decision reason, task/node/model/lease IDs, not payloads or personal activity.
15. Coordinator restart preserves queue and lease expiry semantics.
16. Offline worker does not prevent deterministic module-owned operations.

## Implementation boundary
First implement pure synthetic registry/lease state-machine tests, with fake clock and no sockets, persistence, real model inference or household data. Production transport, durable queue, Windows worker, resource measurement and admission controls remain separate gates. Existing CORE-01 consolidation pins and Present Day modules unchanged.
