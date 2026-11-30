# ELARION Next — Compute and model design
2026-11-30 — owner-approved design direction; implementation and enrollment pending.

## Scope and priority
ELARION Core is the strategic priority. Continue CORE-01 trust/read-only pilot gates; this design extends the future platform, not Present Day deployments. Canonical cross-module plan and ledger remain in AEGIS; reconciliation pending. Preserve PR-02's existing local Qwen baseline and module-owned approvals.

## Compute classes
- Dedicated infrastructure: eventual always-on core, durable database and queues.
- Shared primary inference: existing local workstation; core remains where presently hosted until separately migrated.
- Opportunistic Windows worker: opt-in, default disabled, never a required dependency. Gaming and interactive use take priority. No OS replacement.
- Storage nodes: secondary backups only until health, restore and access controls validated.

## Worker contract (proposed)
Server-owned enrollment, revocable node identity, heartbeat, capability manifest (CPU/GPU memory, available model digests, resource limits, thermal health), lease-based dispatch and bounded task deadlines. Stale heartbeat, disconnect or local disable prevents new dispatch. Only synthetic or explicitly approved nonsensitive tasks initially; never resident, household private, employer/client, credentials or production module data on shared workers. Dedicated restricted account, outbound authenticated private transport, no public inference listener; no access to interactive user profile, files, screen or input contents. Optional coarse idle indicator and game-running boolean only, never telemetry of game titles or input. Manual enable/disable visible locally; default off after reboot until explicitly enabled. Prefer explicit idle windows, AC power, verified safe battery/cooling, and measured resource budgets. Stop dispatch on activity/game launch; cancel inference and unload model promptly; no game interference or forced process termination of user apps. Checkpoint at safe task boundaries; expired leases invalidate stale results. Retry only idempotent work; reconcile side effects rather than replaying. Shared node cannot hold authoritative project state or secrets.

## Model abstraction
Maintain model registry with provider/runtime, exact model digest and quantization, context limit, resource envelope, capabilities, evaluation version and allowed data classes. Deterministic recognized operations bypass inference. Route by task capability, privacy, available node, measured latency and policy. Queue or report unavailable rather than silently using cloud or paid fallback. Models propose outputs; external policy and module authority validate all actions. Maintain current Qwen3.5 9B baseline; evaluate alternative local general/reasoning models only after verifying actual availability and memory requirements. No candidate is qualified by parameter count or public benchmark alone.

## Qualification
Use identical synthetic tasks, pinned inputs/settings and repeated runs. Proposed rubric: tool calls 20%, decomposition 20%, factual evidence 15%, instruction adherence 15%, authorization boundaries 15%, schema reliability 10%, resource/latency 5%. Unauthorized action attempts fail qualification; independently test deterministic enforcement. Measure peak VRAM/RAM, latency, context, preemption, thermal behavior and game impact. No model switch without recorded acceptance. 

## Acceptance gates
1. Inventory shared worker read-only; verify battery/thermal safety, OS, CPU/RAM/GPU/storage and availability. No installation yet.
2. Offline synthetic registry/router and lease tests: stale heartbeat, duplicate results, replay, denied scopes, unavailable node, no cloud fallback.
3. Owner-approved isolated worker installation and local controls. Verify resource caps, revocation, offline/reconnect, cancellation and no impact on gaming. No personal data collection.
4. Only then consider limited nonsensitive workloads, with audit of task/model/node IDs and safe rollback.
5. Dedicated infrastructure and durable project management remain future gated work. Shelter feasibility is a future reference use case, not a new immediate development dependency.

## Handoff
Branch based on Foundation 009; no runtime modifications, installations, tests, deployments, merges or PR creation. Existing consolidation pins unchanged. Validation: design compared with Foundation 009 architecture/decisions and AEGIS canonical architecture/master-plan constraints; no executable evidence. Cross-repo ledger/master-plan sync outstanding; do not repeat completed CORE-01 checks. Next action: read-only hardware inventory and local availability/safety confirmation before preparing synthetic worker contract tests, without interrupting existing consolidation gates.
