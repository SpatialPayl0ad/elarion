# ELARION Identity v1 threat model

**Work item:** ID-01  
**State:** Offline contract foundation only

## Trust boundary

ELARION Identity authenticates a person and issues a narrowly audience-bound grant. Each application remains responsible for authorization, data ownership, approvals, audit, and recovery. Grey is a separate platform and is neither the issuer nor a dependency.

## Primary threats and required controls

| Threat | Required control |
| --- | --- |
| Stolen authorization code | Authorization Code + PKCE S256; one-time short-lived codes |
| Redirect capture | Exact server-owned HTTPS redirect allowlist; no wildcards |
| Token replay across modules | Audience and client binding; module rejects every mismatched token |
| Scope escalation | Default-deny registry; requested and issued scopes must be subsets; module rechecks current grant |
| Session theft | Secure HttpOnly SameSite cookies, rotation, revocation, bounded lifetime, device/session visibility |
| Passkey phishing or origin confusion | Correct WebAuthn RP ID/origin/challenge verification and user verification |
| Signing-key compromise | Isolated key storage, JWKS key IDs, overlapping rotation, emergency revocation and rollback |
| Confused deputy through AI/tool output | Model and retrieved content have zero authority; only verified server grants reach modules |
| PR publication through read credential | No publish scope, route, or tool; module rejects mutation regardless of authentication |
| Cross-platform coupling to Grey | No Grey cookies, database, issuer, tokens, keys, deployment, or runtime dependency |
| Credential leakage | Never place codes/tokens in URLs, logs, analytics, browser storage, fixtures, or error bodies |
| Availability failure | Modules fail independently; existing direct entry points and rollback remain available |

## Release gates

1. Maintained OIDC/OAuth and WebAuthn libraries selected and pinned.
2. Isolated staging issuer with synthetic users and clients.
3. Negative tests for redirect, PKCE, state, nonce, issuer, audience, expiry, revocation, and scope escalation.
4. PR integrates read-only scopes while its editor-key path and publishing safeguards remain unchanged.
5. Owner demonstrates passkey sign-in, session revocation, and safe fallback.
6. Publishing remains out of scope until a separate authorization design and acceptance session.

