# Platform architecture

| Component | Repository or status | Operational ownership |
| --- | --- | --- |
| ELARION Next | [elarion](https://github.com/SpatialPayl0ad/elarion) | Future registry, routing, platform policy, scoped audit, and unified experience |
| ELARION Resource Acquisition Service (RAS) | [Design approved](modules/resource-acquisition.md) | Local-first lead verification, equipment evaluation, acquisition decisions, pickup planning, and the handoff into integration planning |
| AEGIS Home | [aegis](https://github.com/SpatialPayl0ad/aegis) | Home Assistant, household state, devices, and authorized automation |
| Political Receipts | [pr-publishing](https://github.com/SpatialPayl0ad/pr-publishing) | Research, editorial review, publishing calendar, approvals, and delivery |
| AMS Toolkit | [ams-toolkit](https://github.com/SpatialPayl0ad/ams-toolkit) | Restricted iManage engineering workflows and employer/client data |
| GHOST Field Station | Design stage | Authorized local field diagnostics |
| Grey and Local AI Gateway | Separate identity candidate and inference utility | Their respective identity and inference boundaries |

Present Day modules retain their repositories, databases, deployments, credentials, resource grants, and recovery procedures. Existing AEGIS Core, Hub, and service identifiers retain their operational meaning. Their release evidence stays in the [AEGIS ledger](https://github.com/SpatialPayl0ad/aegis/blob/main/PROJECT_STATUS.md).

ELARION Next resolves a module and capability from a server-owned registry and enforces platform policy before calling a versioned module interface or an approved compatibility adapter. The module validates the delegated identity, operation, resource scope, and any required approval. Model output and retrieved data carry zero independent authority. An adapter translates schemas and transport. It cannot widen permissions or substitute for a module's approval workflow. Modules expose approved projections through interfaces and retain their own storage and lifecycle. Cross-module memory requires explicit consent, provenance, access bounds, and retention rules.

## Local-first Resource Acquisition Service

RAS is a bounded ELARION platform service, not an AEGIS Home, Political Receipts, AMS Toolkit, or GHOST subsystem. Its authoritative records and workflow must run within the self-contained ELARION deployment on owner-controlled infrastructure. A hosted GPT Site may be used only as a disposable interaction prototype or visual reference; it is not the system of record, a required runtime dependency, or an approved integration surface.

RAS separates five concerns:

1. untrusted source claims and raw leads;
2. verified evidence and technical specifications;
3. owner-controlled contact, acquisition, and pickup decisions;
4. physical possession and inventory confirmation; and
5. later module-specific integration planning.

No lead advances because a listing is incomplete, persuasive, popular, or model-scored. Free status, current availability, pickup eligibility, approximate distance from Holly, Michigan, and technical fit remain explicit unknowns until supported by evidence. Facebook Marketplace and other source claims remain distinct from confirmed facts. Equipment is not available to AEGIS, GHOST, or another module until possession is recorded and a separate integration plan is approved.

The service may prepare concise donor-message drafts and next-action recommendations. It must not send messages, purchase equipment, make commitments, arrange pickups, change external listings, or modify ELARION or module systems without the applicable owner authorization. Future source adapters and unattended checks remain default-off and operate through versioned capabilities with provenance and audit.

| Environment | Boundary |
| --- | --- |
| Local development | Synthetic manifests and fixtures, isolated from operational networks and credentials |
| Future isolated staging | Separate identities, endpoints, and storage, with approved test data and explicit enrollment |
| Present Day production | Existing module-owned workflows. Any future read integration requires separate approval, explicit grants, and a default-off enrollment gate |

A disconnected, incompatible, or denied module fails independently. ELARION surfaces the result with provenance and freshness. An operator can disable an enrollment without changing the application. Existing application users continue through their module's entry point.
