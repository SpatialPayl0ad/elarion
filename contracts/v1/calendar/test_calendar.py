"""Synthetic calendar binding and focused contract tests."""
import json
import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock
from zoneinfo import ZoneInfo

from jsonschema import Draft202012Validator, ValidationError

from test_status import ECHO, TIMESTAMPS, binding_key, validator as status_validator

HERE = Path(__file__).parent
SCHEMA = json.loads((HERE / "schema.json").read_text())
FIXTURES = json.loads((HERE / "fixtures.json").read_text())
NOW = datetime.fromisoformat(FIXTURES["now"])
EDITORIAL_ZONE = ZoneInfo("America/New_York")
MAX_WINDOW = timedelta(days=31)
MAX_OBSERVATION_AGE = timedelta(seconds=60)


def validator(name):
    return Draft202012Validator(
        {**SCHEMA, "$ref": f"#/$defs/{name}"}, format_checker=TIMESTAMPS
    )


class CalendarFixtureBinding:
    def __init__(self):
        self.cursors = {}

    def invoke(self, request, grant, read):
        def deny(code):
            return {
                "request_id": request["request_id"],
                "error": {"code": code, "message": "Request could not be completed."},
            }

        if not validator("request").is_valid(request):
            request_id = request.get("request_id") if isinstance(request, dict) else None
            return deny("INVALID_INPUT") if isinstance(request_id, str) and request_id else None
        if datetime.fromisoformat(request["deadline_at"]) <= NOW:
            return deny("DEADLINE_EXCEEDED")
        if (
            not grant
            or grant["issuer"] != "synthetic-registry"
            or grant["audience"] != "synthetic-calendar-binding"
            or not grant["principal"]
            or datetime.fromisoformat(grant["expires_at"]) <= NOW
        ):
            return deny("UNAUTHENTICATED")

        query = request["input"]
        target = binding_key(request)
        channel = query["channel"]
        if (
            grant["revoked"]
            or binding_key(grant) != target
            or binding_key(FIXTURES["request"]) != target
            or grant["skill_id"] != request["skill_id"]
            or grant["resource"] != "fixture/calendar"
            or "pr.calendar.read" not in grant["scopes"]
            or channel not in grant["channels"]
        ):
            return deny("FORBIDDEN")
        if any(request[field] != "1.0.0" for field in ("contract_version", "capability_version")):
            return deny("INCOMPATIBLE_VERSION")

        start, end = (datetime.fromisoformat(query[field]) for field in ("start_at", "end_at"))
        if not timedelta(0) < end - start <= MAX_WINDOW:
            return deny("INVALID_INPUT")
        page_size = query["page_size"]
        cursor_context = (grant["principal"], target, channel, start, end, page_size)
        if "cursor" in query:
            continuation = self.cursors.get(query["cursor"])
            if continuation is None or continuation[0] != cursor_context:
                return deny("INVALID_INPUT")
            _, snapshot, offset = continuation
        else:
            try:
                snapshot = deepcopy(read(channel, start, end))
            except TimeoutError:
                return deny("UNAVAILABLE")
            offset = 0

        try:
            entries = self.project(snapshot, channel, start, end)
            page = entries[offset:offset + page_size]
            next_offset = offset + len(page)
            next_cursor = None
            if next_offset < len(entries):
                next_cursor = f"fixture-page-{len(self.cursors) + 1}"
            result = {
                **{key: request[key] for key in ECHO},
                "observed_at": snapshot["observed_at"],
                "provenance": snapshot["provenance"],
                "data": {
                    "editorial_timezone": EDITORIAL_ZONE.key,
                    "entries": page,
                    "next_cursor": next_cursor,
                },
            }
            if not validator("success").is_valid(result):
                return deny("UNAVAILABLE")
            age = NOW - datetime.fromisoformat(snapshot["observed_at"])
            if age < timedelta(0):
                return deny("UNAVAILABLE")
        except (KeyError, TypeError, ValueError, ValidationError):
            return deny("UNAVAILABLE")
        if next_cursor is not None:
            self.cursors[next_cursor] = (cursor_context, snapshot, next_offset)
        return result

    @staticmethod
    def project(snapshot, channel, start, end):
        entries = []
        seen = set()
        for row in snapshot["rows"]:
            if row["channel"] != channel:
                continue
            slot_at = row["slot_at"]
            if not isinstance(slot_at, str) or not TIMESTAMPS.conforms(slot_at, "date-time"):
                raise ValueError("Invalid slot timestamp")
            slot = datetime.fromisoformat(slot_at)
            if not start <= slot < end:
                continue
            if row["entry_id"] in seen:
                raise ValueError("Duplicate entry")
            seen.add(row["entry_id"])
            reservation = row["reservation"]
            timestamp = reservation["observed_at"]
            if not isinstance(timestamp, str) or not TIMESTAMPS.conforms(timestamp, "date-time"):
                raise ValueError("Invalid reservation timestamp")
            age = NOW - datetime.fromisoformat(timestamp)
            if age < timedelta(0):
                raise ValueError("Observation is in the future")
            entry = {
                **{field: row[field] for field in ("entry_id", "channel", "package_ref", "job_ref")},
                "intent": {"slot_at": slot_at, "editorial_at": slot.astimezone(EDITORIAL_ZONE).isoformat()},
                "reservation": {
                    **reservation,
                    "freshness": "stale" if age > MAX_OBSERVATION_AGE else "fresh",
                },
            }
            validator("entry").validate(entry)
            entries.append((slot, row["entry_id"], entry))
        return [entry for _, _, entry in sorted(entries)]


class CalendarContractTests(unittest.TestCase):
    def setUp(self):
        self.binding = CalendarFixtureBinding()
        self.request = FIXTURES["request"]
        self.grant = FIXTURES["grant"]
        self.snapshot = deepcopy(FIXTURES["snapshot"])
        self.read = Mock(return_value=self.snapshot)

    def call(self, **query):
        request = {**self.request, "input": {**self.request["input"], **query}}
        return self.binding.invoke(request, self.grant, self.read)

    def assert_error(self, result, code):
        status_validator("error").validate(result)
        self.assertEqual(result["request_id"], self.request["request_id"])
        self.assertEqual(result["error"]["code"], code)

    def test_schema(self):
        Draft202012Validator.check_schema(SCHEMA)
        validator("request").validate(self.request)

    def test_pagination_uses_stable_snapshot_and_half_open_window(self):
        first = self.call()
        self.snapshot["rows"].clear()
        second = self.call(cursor=first["data"]["next_cursor"])
        for page, expected in zip((first, second), FIXTURES["expected_pages"], strict=True):
            validator("success").validate(page)
            self.assertEqual([row["entry_id"] for row in page["data"]["entries"]], expected)
            self.assertEqual(page["observed_at"], FIXTURES["snapshot"]["observed_at"])
            self.assertEqual(page["provenance"], FIXTURES["snapshot"]["provenance"])
        self.assertIsNone(second["data"]["next_cursor"])
        query = self.request["input"]
        self.read.assert_called_once_with(
            query["channel"], datetime.fromisoformat(query["start_at"]),
            datetime.fromisoformat(query["end_at"]),
        )

    def test_editorial_time_preserves_distinct_fall_back_slots(self):
        first = self.call()
        second = self.call(cursor=first["data"]["next_cursor"])
        early = first["data"]["entries"][0]["intent"]
        late = second["data"]["entries"][0]["intent"]
        self.assertEqual(early, {
            "slot_at": "2026-11-01T05:15:00Z", "editorial_at": "2026-11-01T01:15:00-04:00",
        })
        self.assertEqual(late, {
            "slot_at": "2026-11-01T06:15:00Z", "editorial_at": "2026-11-01T01:15:00-05:00",
        })

    def test_intent_and_reservation_evidence_remain_separate(self):
        first = self.call()
        second = self.call(cursor=first["data"]["next_cursor"])
        for page in (first, second):
            for entry in page["data"]["entries"]:
                expected = next(row for row in self.snapshot["rows"] if row["entry_id"] == entry["entry_id"])
                freshness = "stale" if entry["entry_id"] == "c" else "fresh"
                self.assertEqual(entry["reservation"], {**expected["reservation"], "freshness": freshness})
                self.assertEqual(entry["job_ref"], expected["job_ref"])
                self.assertEqual(entry["intent"]["slot_at"], expected["slot_at"])

    def test_empty_window_has_no_continuation(self):
        result = self.call(start_at="2026-11-01T09:00:00Z", end_at="2026-11-01T10:00:00Z")
        self.assertEqual(result["data"]["entries"], [])
        self.assertIsNone(result["data"]["next_cursor"])

    def test_denials_do_not_read_or_disclose_calendar(self):
        for case in FIXTURES["denials"]:
            with self.subTest(name=case["name"]):
                request = {
                    **self.request,
                    **case.get("request", {}),
                    "input": {**self.request["input"], **case.get("input", {})},
                }
                changes = case.get("grant", {})
                grant = None if changes is None else {**self.grant, **changes}
                self.assert_error(self.binding.invoke(request, grant, self.read), case["code"])
                self.read.assert_not_called()

    def test_cursor_rechecks_grants_and_query_context(self):
        cursor = self.call()["data"]["next_cursor"]
        request = {**self.request, "input": {**self.request["input"], "cursor": cursor}}
        self.read.reset_mock()
        for grant, code in (
            ({**self.grant, "principal": "synthetic-other"}, "INVALID_INPUT"),
            ({**self.grant, "revoked": True}, "FORBIDDEN"),
            ({**self.grant, "channels": []}, "FORBIDDEN"),
        ):
            with self.subTest(grant=grant):
                self.assert_error(self.binding.invoke(request, grant, self.read), code)
        self.assert_error(self.call(cursor=cursor, page_size=1), "INVALID_INPUT")
        self.assert_error(self.call(cursor=cursor, end_at="2026-11-01T09:00:00Z"), "INVALID_INPUT")
        self.read.assert_not_called()

    def test_timeout_and_duplicate_rows_fail_closed(self):
        self.read.side_effect = TimeoutError
        self.assert_error(self.call(), "UNAVAILABLE")
        self.read.side_effect = None
        self.snapshot["rows"].append(self.snapshot["rows"][0])
        self.assert_error(self.call(), "UNAVAILABLE")
