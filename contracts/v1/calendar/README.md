# Offline calendar.read fixtures

Run from the repository root with Python 3.12, jsonschema 4.x, and local IANA timezone data.

```sh
PYTHONPATH=contracts/v1/status python -m unittest discover -s contracts/v1/calendar -p 'test_calendar.py' -v
python -m unittest discover -s contracts/v1/status -p 'test_status.py' -v
```

The schema defines the query envelope, input, page, and entries. The tests reuse Foundation 002's UTC format checker, identity and response echo fields, and sanitized error schema. Fixtures define a fixed clock, synthetic grants and snapshot rows, expected page entries, and denial overrides.

- A single channel and a half-open UTC range determine membership by intended slot. Fixture bounds are 31 elapsed UTC days and 1–25 entries per page.
- Entries sort by UTC instant, then opaque entry ID. The in-memory continuation pins the first read's snapshot to the principal, module instance and environment, channel, window and page size. Each page rechecks authorization. The final page returns a null cursor.
- Every entry keeps its intended UTC slot and its America/New_York representation with the offset. Reserved and unreserved entries can both have intended slots. Reservation state, observation time, provenance, and freshness are separate from intent. A stale observation retains its recorded state. The page preserves the snapshot's own observation time and source.
- The fixture uses the status precedent of a 60-second observation window and rejects future observations. It uses synthetic, local-only cursor tokens. Live expiry, replay limits, storage, time windows, page bounds, provenance and freshness policies need architectural review before integration.
