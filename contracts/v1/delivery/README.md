# Offline delivery.read fixtures

From the repository root, run with Python 3.12 and jsonschema 4.x available locally.

```sh
PYTHONPATH=contracts/v1/status python -m unittest discover -s contracts/v1/delivery -p 'test_delivery.py' -v
```

The schema defines the request, evidence snapshot, and response. The local test double reuses the Status identity, timestamp and error conventions. A grant must permit the requested job within the requested channel before the protected reader is called.

Package, job and submission references occupy separate fields. The fixture reader supplies a submission ownership index. Exactly one owner matching the requested job is required for a submission to qualify. The query preserves application state and provider observations as separate records, each with its own provenance and timestamp. The derived outcome has its own field.

Confirmation requires a trusted synthetic Facebook record with a public URL and publication timestamp. The record must match the snapshot's package, job, channel and submission. Publication must precede or coincide with its observation. A preceding accepted or scheduled record can coexist with confirmation. A reservation observed at or after the claimed publication, conflicting terminal evidence, conflicting publication facts, or duplicate ownership requires review. Stale evidence yields a stale outcome. Missing provider evidence leaves a queued or locally published job unknown. Only confirmation exposes the derived top-level public URL. Raw provider assertions remain attributable within the observations.

The fixture uses a fixed clock, a 60-second freshness window and reserved `facebook.example` URLs. The mock source marker represents adapter-vetted evidence only within this fixture. Live source authentication, submission identity namespace, evidence precedence, and freshness policy require separate review.
