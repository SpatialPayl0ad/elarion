# ELARION Identity contract v1

This contract defines the first offline boundary for **ID-01**. It does not deploy an identity provider, enroll a passkey, authorize a production client, or change Grey.

## Ownership and separation

- **ELARION Identity** is a neutral platform security service, not part of Grey, Political Receipts, AEGIS, AMS Toolkit, or any other module.
- Grey remains an independent platform. Its passkey implementation is a reference for security and user experience only; Grey is not the issuer, parent, database, or authorization authority for ELARION modules.
- Every application is an independently registered OAuth 2.1 / OpenID Connect client. Authentication proves identity; the target module still authorizes every operation.
- No client inherits another client's session, database access, roles, scopes, refresh token, or application secrets.

## Initial scope

The first registered pilot is Political Receipts with only:

- `pr.status.read`
- `pr.calendar.read`
- `pr.approvals.read`
- `pr.delivery.read`

`pr.publish`, approval, scheduling, cancellation, deletion, and any other mutation are intentionally absent. A future publishing capability requires a separate owner-approved scope, step-up policy, module-side authorization, audit coverage, and acceptance evidence.

## Required protocol behavior

The eventual runtime must use maintained OAuth 2.1 / OpenID Connect and WebAuthn libraries rather than hand-rolled cryptography. The minimum profile is:

- Authorization Code with PKCE `S256` and exact redirect-URI matching.
- Passkey/WebAuthn authentication with server-verified origin, RP ID, challenge, sign counter, and user-verification policy.
- `state` and OIDC `nonce` verification by the client.
- Short-lived, audience-bound signed tokens with published JWKS and planned signing-key rotation.
- Revocable server-side sessions; secure, HttpOnly, SameSite cookies; CSRF protection; bounded rate limits; and credential-free audit events.
- Default-deny client registration and scopes. Module authorization is rechecked at every protected call.
- No access or refresh tokens in URLs, logs, browser storage, analytics, or error bodies.

## Contract files

- `client.schema.json` validates a server-owned client registration.
- `grant.schema.json` validates the narrow delegated identity/grant presented to one module.
- `fixtures.json` contains synthetic positive and negative examples.
- `test_identity.py` validates schemas plus cross-client and PR read-only invariants.

## Runtime gate

No production implementation may be called accepted until an isolated identity service exists, Grey remains unchanged, PR validates issuer/audience/signature/expiry and current grant state, revocation is demonstrated, negative redirect/scope/client-isolation tests pass, and owner acceptance confirms passkey sign-in without weakening existing PR approvals.

