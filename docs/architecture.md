# Platform architecture

| Component | Repository or status | Operational ownership |
| --- | --- | --- |
| ELARION Next | [elarion](https://github.com/SpatialPayl0ad/elarion) | Future registry, routing, platform policy, scoped audit, and unified experience |
| AEGIS Home | [aegis](https://github.com/SpatialPayl0ad/aegis) | Home Assistant, household state, devices, and authorized automation |
| Political Receipts | [pr-publishing](https://github.com/SpatialPayl0ad/pr-publishing) | Research, editorial review, publishing calendar, approvals, and delivery |
| AMS Toolkit | [ams-toolkit](https://github.com/SpatialPayl0ad/ams-toolkit) | Restricted iManage engineering workflows and employer/client data |
| GHOST Field Station | Design stage | Authorized local field diagnostics |
| Grey and Local AI Gateway | Separate identity candidate and inference utility | Their respective identity and inference boundaries |

Present Day modules retain their repositories, databases, deployments, credentials, resource grants, and recovery procedures. Existing AEGIS Core, Hub, and service identifiers retain their operational meaning. Their release evidence stays in the [AEGIS ledger](https://github.com/SpatialPayl0ad/aegis/blob/main/PROJECT_STATUS.md).

ELARION Next resolves a module and capability from a server-owned registry and enforces platform policy before calling a versioned module interface or an approved compatibility adapter. The module validates the delegated identity, operation, resource scope, and any required approval. Model output and retrieved data carry zero independent authority. An adapter translates schemas and transport. It cannot widen permissions or substitute for a module's approval workflow. Modules expose approved projections through interfaces and retain their own storage and lifecycle. Cross-module memory requires explicit consent, provenance, access bounds, and retention rules.

| Environment | Boundary |
| --- | --- |
| Local development | Synthetic manifests and fixtures, isolated from operational networks and credentials |
| Future isolated staging | Separate identities, endpoints, and storage, with approved test data and explicit enrollment |
| Present Day production | Existing module-owned workflows. Any future read integration requires separate approval, explicit grants, and a default-off enrollment gate |

A disconnected, incompatible, or denied module fails independently. ELARION surfaces the result with provenance and freshness. An operator can disable an enrollment without changing the application. Existing application users continue through their module's entry point.
