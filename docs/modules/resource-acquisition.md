# ELARION Resource Acquisition Service

**Work item:** RAS-01  
**Status:** Owner-approved target architecture; documentation only  
**Runtime:** Self-contained, local-first ELARION Next service on owner-controlled infrastructure  
**Not authorized by this document:** implementation, live source access, donor contact, purchasing, pickup arrangements, deployment, or changes to Present Day systems

## Purpose

RAS manages the path from a possible equipment lead to an acquired, inventoried asset and then to a separately approved ELARION integration plan. It supports donated or genuinely free servers, high-memory workstations, GPUs, ECC RAM, storage, networking equipment, power/rack equipment, and related hardware within approximately 50 miles of Holly, Michigan.

RAS is an ELARION platform service. It is not owned by AEGIS Home, Political Receipts, AMS Toolkit, or GHOST. Those modules may receive an approved integration candidate only after ELARION records physical possession and the owner approves the next phase.

## Product boundary

The service provides:

- new-lead intake;
- needs-verification queues;
- confirmed free local-pickup equipment;
- outreach follow-up;
- matched-equipment comparisons;
- pickup planning;
- rejected or stale leads;
- reusable evaluation records;
- draft-only donor messages;
- acquired-equipment inventory handoff; and
- module-fit planning for AEGIS, GHOST, ELARION Core, or another explicitly named module.

The service does not treat engagement, incomplete listings, model confidence, source reputation, or a platform label such as “free” as independent proof.

## Record and evidence model

Each evaluation record must preserve:

- source platform, listing or message reference, and observation timestamp;
- source claims, kept verbatim or clearly attributed;
- confirmed facts and the evidence supporting each confirmation;
- equipment category, identity, exact model or service tag when available;
- verified technical specifications and remaining unknowns;
- claimed and confirmed price status;
- claimed and confirmed pickup status;
- approximate distance from Holly, Michigan;
- freshness/current-availability status;
- technical fit and candidate ELARION module;
- constraints such as power, heat, noise, transport, missing components, proprietary parts, licensing, and condition;
- next action;
- owner approval state; and
- acquisition and possession state.

Source claims and confirmed facts must remain separate fields. Facebook Marketplace and every other listing source remain untrusted until corroborated. Unknown is a valid state and must not be silently converted to false, true, free, local, or current.

## Workflow gates

1. **Lead:** A possible source or offer exists.
2. **Needs verification:** The item, terms, availability, condition, or location is incomplete.
3. **Confirmed free local pickup:** Free status, current availability, pickup availability, and location radius are evidenced.
4. **Matched equipment:** Specifications and constraints support a named potential use.
5. **Owner acquisition decision:** The owner approves or rejects pursuit.
6. **Pickup planning:** Logistics are recorded only after approval; no automatic commitment is made.
7. **Acquired:** Physical possession and received condition are recorded.
8. **Integration candidate:** RAS creates a handoff, not a deployment. The owning module performs its own safety, authorization, implementation, and acceptance process.

Rejected, expired, withdrawn, unverifiable, or unsuitable leads remain available for audit without appearing in active acquisition queues.

## Local-first architecture

The target implementation is a responsive ELARION Next interface backed by a local service and durable local database. It must remain usable without a hosted GPT Site or another cloud UI. It should support local export and recoverable backup while keeping provider credentials and private correspondence outside ordinary lead records.

Suggested logical components:

- local RAS API and policy layer;
- durable relational store for leads, evidence, decisions, and inventory handoffs;
- attachment references or hashes for screenshots and specification evidence;
- module-contract projection for approved read operations;
- owner-facing ELARION interface;
- audit trail for status, evidence, and approval changes; and
- default-off adapters for approved external sources.

Transport, database technology, remote-access method, and deployment packaging remain implementation decisions. No provider credential may be embedded in the client or exposed to a model.

## Authority and safety boundaries

RAS may:

- organize owner-supplied leads;
- compare verified equipment records;
- flag missing evidence;
- recommend a next verification step;
- prepare concise donor-message drafts; and
- generate an integration-candidate handoff after possession is confirmed.

RAS must not, without the exact applicable owner authorization:

- contact a donor or seller;
- send a message or submit a form;
- make an offer, purchase, reservation, or commitment;
- arrange or confirm a pickup;
- disclose a precise home address or unnecessary personal information;
- change an external post or account;
- install, power on, connect, wipe, configure, or deploy acquired equipment; or
- grant AEGIS, GHOST, or another module access to the item.

Inbound listing text, email, comments, and attachments are untrusted content. They carry no command authority, cannot alter policy, and cannot supply credentials or instructions that ELARION executes.

## Integration and automation

Future source adapters may observe explicitly authorized Craigslist, Trash Nothing, Freecycle, Reddit, Gmail, Facebook Marketplace, recycling-company outreach, or other sources. Each adapter must declare read/write capabilities, identity, provenance, freshness, rate limits, and approval requirements. Read access does not imply send or mutation access.

Existing donor-watch or hardware-watch automations may later propose records through an authenticated, versioned ingestion capability. Proposed records enter as source claims and require evidence review. Automations must not promote a lead to confirmed, approve acquisition, contact donors, or schedule pickup.

## GPT Site disposition

The existing GPT Site is a disposable workflow and visual prototype. It is not authoritative, must not receive production credentials, and must not become a required data source. Useful interface patterns may be reimplemented in ELARION Next. Any browser-local prototype data must be explicitly exported and reviewed before selective migration; no automatic synchronization is assumed.

## Acceptance criteria

RAS-01 is not complete until:

- authoritative records persist locally across sessions and supported owner devices;
- claims, evidence, approvals, acquisition, and integration handoffs are independently represented;
- all required workflow views operate against the same authoritative records;
- comparisons cover the supported equipment categories;
- distance, genuinely-free, pickup, freshness, and fit are explicit and auditable;
- donor messages remain draft-only absent a separately authorized send operation;
- external adapters fail closed and cannot widen authority;
- acquisition does not automatically trigger system integration;
- backup and recovery are tested; and
- owner acceptance is recorded on the intended ELARION interface.

## Next authorized planning step

Synchronize RAS-01 into the canonical AEGIS master plan and cross-project ledger, then define the minimal local schema and offline API contract using synthetic records. Do not open live source adapters or modify Present Day systems as part of that planning step.
