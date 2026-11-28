# Module Contract v1

**Contract version 1.0.0.** MUST indicates a requirement. This specification defines the logical interface. A transport binding MUST preserve its identity, authorization, payload, error, and delivery semantics. Paths and wire authentication technology are choices for a separately reviewed binding.

## Discovery and identity

An operator enrolls a module instance in a server-owned registry with an approved binding, endpoint or local adapter, authenticated service identity, environment, and allowed capabilities. Enrollment is disabled by default. ELARION MUST retrieve the manifest over that binding and verify its identity against the registry before use. Discovery MUST NOT scan networks, accept arbitrary endpoints from clients or manifests, or follow references outside the configured trust boundary. A mismatch disables routing to that instance. Discovery output is permission-filtered.

The manifest MUST provide these fields.

| Field | Definition |
| --- | --- |
| `module_id` | Stable lowercase kebab-case owner key, such as `political-receipts` |
| `instance_id` | Stable lowercase kebab-case key within the module and environment |
| `environment` | `local`, `staging`, or `production` |
| `module_version` | Module release version in SemVer, independent of the contract |
| `contract_versions` | Supported exact contract versions in SemVer |
| `capabilities` | Capability descriptors with unique IDs in the manifest |

A descriptor MUST include `skill_id` (module-local lowercase dot-separated name, such as `calendar.read`), `kind` (`query`, `command`, or `event`), `version` (SemVer), immutable payload schema references, `scopes`, `approval` (`none` or `module_required`), and `audit` (`metadata` in v1). Queries and commands declare input and output schemas. Events declare a payload schema. Queries and event consumption MUST be read-only at the application boundary. Schemas MUST resolve from a trusted pinned catalog. A manifest advertises support and does not grant authority.

## Authorization

Calls MUST authenticate the caller and bind the delegation to the intended module instance, environment, principal, capability and resource. The module MUST validate issuer, audience, expiry, applicable scopes, resource grants, and any module-owned approval. Use short-lived, least-privilege delegation. A trusted user device may establish intent under existing policy but cannot supply module-specific approval. Missing or invalid authorization fails closed before protected data is disclosed or work begins. Event subscriptions and health data require independent authorization. Audit both allow and deny outcomes with correlation ID, principal reference, capability, timestamp, and disposition. Keep secrets and payloads out of shared audit records.

## Invocation and results

A query or command request MUST carry `request_id`, `module_id`, `instance_id`, `environment`, `skill_id`, negotiated `contract_version` and `capability_version`, an RFC 3339 UTC `deadline_at`, and schema-valid `input`. Credentials travel through the authenticated binding. Reject expired requests and unauthorized or incompatible calls before dispatch.

Successful responses MUST echo `request_id` and both negotiated versions, identify the serving module instance and environment, and provide schema-valid `data` with UTC `observed_at` and source provenance. An error response MUST echo `request_id` and supply a stable `error.code`, a sanitized message, and an optional retry delay. Codes include `UNAUTHENTICATED`, `FORBIDDEN`, `APPROVAL_REQUIRED`, `INVALID_INPUT`, `INCOMPATIBLE_VERSION`, `NOT_FOUND`, `UNAVAILABLE`, `RATE_LIMITED`, `DEADLINE_EXCEEDED`, `CONFLICT`, and `OUTCOME_UNKNOWN`. A caller MAY retry transient query failures within a bounded deadline.

State-changing commands MUST include an idempotency key. The module binds it to principal, instance, capability, resource and validated input, publishes the deduplication retention interval in its binding, and returns the recorded outcome or in-progress status on matching replay. Reuse with different inputs returns `CONFLICT`. Any approval binds to the exact intended action and resource version. If delivery or execution is ambiguous, return `OUTCOME_UNKNOWN` and reconcile through a separately authorized query before any resubmission. After deduplication expiry, a fresh submission requires a known outcome and any applicable renewed approval.

## Events and health

Optional at-least-once events MUST carry a stable `event_id`, origin module/instance/environment, `skill_id`, contract and capability versions, UTC `occurred_at`, authorized resource reference, and schema-valid `data`. A correlation ID links a known initiating request. Consumers authenticate origin, deduplicate by origin plus event ID, and assume no global order. Event ingestion MUST NOT confer authority to issue commands. Each binding defines replay and retention behavior. A replay gap yields an explicit gap signal and requires a fresh authorized read.

A protected, bounded health query MUST return instance identity, supported contract versions, UTC `checked_at`, boolean `alive` and `ready`, and optional sanitized degradation codes. A missing or expired response is unknown. A living instance may be unready. Health does not establish capability access or downstream delivery.

## Compatibility

Both parties select the highest mutually supported exact stable contract version and an exact compatible capability version for the requested operation. Across a major change, explicit support for that major is required. Minor changes may add optional fields and capabilities without changing previous semantics. Patch releases clarify or correct behavior within existing guarantees. Receivers ignore unknown optional response fields while validating required fields and recognized outcomes. Unknown security-relevant values, unsupported versions, or invalid responses fail closed. Breaking payload or behavior changes require a new capability major and immutable new schemas. A rollout can advertise old and new versions concurrently until consumers are migrated.

## Read-only pilot policy

### Evidence authority and time

A confirmed historical publication MUST have an adapter-verified, attributable destination record or an approved provider result that explicitly attests destination success for the same submission. It MUST bind the publication event time and canonical destination reference to the correct package, job and destination. A queued job, reservation, editor attestation, stored URL, or mutable application status alone supplies no confirmation. Missing, ambiguous, duplicate-owned, or contradictory evidence leaves delivery unconfirmed and eligible for review. Preserve competing observations with their sources.

Providers namespace submissions by provider, provider account or organization, provider channel, and provider submission ID. Bind that tuple to the canonical destination platform and account/page plus one PR job and package. Keep provider submission IDs, destination publication IDs, job IDs and package IDs distinct. If the ownership mapping is incomplete or conflicting, suppress confirmation and the derived publication URL. Use opaque references across the module boundary.

Use UTC timestamps. Preserve source event time, source observation time, and adapter receipt time separately when available. Every observation used for decisions MUST retain source and an attributable record reference. Receipt or cache read time MUST NOT refresh source evidence. Server-owned configuration sets bounded freshness per capability and source and an explicit clock-skew allowance. Missing or implausibly future source times cannot establish freshness. Within permitted skew, clamp calculated negative age to zero while preserving the original timestamp. The historical event time does not age out; a response claiming current confirmation MUST have a fresh qualifying observation under the configured policy. A stale previously verified observation may remain as attributed history marked stale, without a current confirmed result. The synthetic 60-second window and zero skew remain fixture conventions.

### Calendar continuation

Use opaque, unguessable server-side handles or integrity-protected opaque tokens, with a finite configured TTL bounded by snapshot retention and the enrollment policy. Bind continuation to its snapshot, stable ordering position, canonical range, channel, page size, principal, module instance, environment and negotiated versions. Recheck current grants and resource scope before every continuation, including cached reads. An expired, invalid, or mismatched cursor returns a sanitized `INVALID_INPUT`; an authorized caller restarts from page one. Bindings MUST avoid leaking cursor contents or unrelated records.

### Delegation, errors and module isolation

Delegation MUST use short-lived authenticated claims bound to issuer, audience, principal, module instance and environment, capability and resource. Module-owned grants and revocation state are evaluated on every call before protected reads. If current authorization cannot be established, fail closed. Operator enrollment and capability declarations carry no action authority. A grant or outage in one module neither authorizes nor disables another. Use independently keyed credentials, caches and deadlines, with bounded retries for transient reads.

Use `UNAUTHENTICATED` for absent, expired or invalid authentication. Use `FORBIDDEN` for revoked grants or scope and resource mismatches, without revealing resource existence. Use `INVALID_INPUT` for malformed requests and cursors and `INCOMPATIBLE_VERSION` for an authorized but unsupported version. Without a usable correlation ID, reject at the binding without inventing a contract response ID. A healthy read with degraded or stale evidence returns that observed state with provenance. Dependency failures or invalid upstream projections return sanitized `UNAVAILABLE`; elapsed caller deadlines use `DEADLINE_EXCEEDED`. An authorized successful delivery read can report an unknown outcome from incomplete evidence. `OUTCOME_UNKNOWN` covers ambiguous command execution.

The pilot requires separate staging approval. Transport, production time budgets and the approved provider-evidence mapping remain staging design decisions.

### PR Status trusted binding

The binding accepts a contract request and authentication evidence through separate inputs. It resolves server-owned claims and checks issuer, audience, principal and expiry. It matches the requested module and the claimed instance, environment, capability, resource and scope against enrollment. It checks current module-owned grant state before constructing an internal `VerifiedGrant` and invoking the existing projection. Caller-supplied JSON claims never populate that object. The projection retains its own authorization and deadline checks.

The offline harness uses opaque bearer handles generated with the standard library CSPRNG and a synthetic server-side issuance registry keyed by SHA-256 digest. It looks up current state by trusted issuer and grant ID on every call. Only an explicit active result permits the read. A revoked grant returns `FORBIDDEN`. Missing or unavailable current state returns sanitized `UNAVAILABLE`. Unknown, expired or wrong-audience authentication returns `UNAUTHENTICATED`. No previous allow decision substitutes for current state.

A real transport needs an approved issuer and enrollment lifecycle, confidentiality and authenticated peer identity, secure credential handling and rotation, principal and audience mapping, and a bounded authoritative grant and revocation lookup. Define replay handling and the in-flight revocation boundary, audit sanitized decisions, and test outage behavior before staging. The fixture models bearer semantics and does not attest possession by a specific peer. It leaves credential format and the production identity architecture open.
