# Offline status.read fixtures

Run from the repository root with Python 3.12 and jsonschema 4.x available locally.

```sh
python -m unittest discover -s contracts/v1/status -p 'test_status.py' -v
```

The JSON Schema 2020-12 file defines the manifest, request, success, and error shapes under `$defs`. The fixture file supplies synthetic identities, a fixed clock, an enrolled manifest per module, a baseline request and grant, response examples, and denial overrides. Each denial pairs request or grant overrides with an expected error. Later query fixtures can reuse manifest discovery, error checks, and the fixture layout while supplying their own payload shapes and resource scopes.

The test double takes authentication facts from the synthetic binding. It validates authorization before calling the mocked reader. Discovery tests check manifest identity, unique skill IDs, and local schema references. Timestamp formats need an enabled format checker. The test supplies one explicitly so calendar-invalid dates fail even without optional format dependencies.

## Open contract decisions

| Decision | Fixture convention |
| --- | --- |
| Who sets freshness thresholds and how clock skew is handled | A fixed 60-second window at a fixed clock, with future timestamps rejected |
| How to represent and verify provenance across adapters | A nonempty `provenance.source` string, with the original source and timestamp carried through |
| How the binding handles malformed input without a usable correlation ID | The test double drops the request before a read. A usable ID receives a correlated `INVALID_INPUT` error. |
| Which delegation binding and revocation mechanism enforce grants | Trusted synthetic claims with an explicit revoked flag |
| How a binding represents an unreachable instance versus a degraded service with evidence | A timeout returns a sanitized `UNAVAILABLE` error. An observed degraded service keeps its evidence in a successful read. |
| Catalog identifiers, version metadata, and timestamp profile | Local pinned fragments, stable three-part versions, and uppercase UTC timestamps using ordinary seconds for this fixture set |
