"""Offline delivery evidence projection and contract tests."""
import json
import unittest
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import Mock

from jsonschema import Draft202012Validator

from test_status import ECHO, TIMESTAMPS, FIXTURES as STATUS_FIXTURES
from test_status import binding_key, invoke as invoke_status, validator as status_validator

HERE = Path(__file__).parent
SCHEMA = json.loads((HERE / "schema.json").read_text())
FIXTURES = json.loads((HERE / "fixtures.json").read_text())
NOW = datetime.fromisoformat(FIXTURES["now"])
MAX_AGE = timedelta(seconds=60)
TERMINAL = {"failed", "cancelled", "expired"}


def validator(name):
    return Draft202012Validator(
        {**SCHEMA, "$ref": f"#/$defs/{name}"}, format_checker=TIMESTAMPS
    )


def reconcile(snapshot):
    application = snapshot["application"]["state"]
    observations = snapshot["observations"]
    submission = snapshot["submission_ref"]
    owners = snapshot["submission_job_refs"]
    if owners != ([snapshot["job_ref"]] if submission else []):
        return "needs_review", None

    timestamps = [snapshot["observed_at"], snapshot["application"]["observed_at"]]
    timestamps.extend(record["observed_at"] for record in observations)
    if any(NOW - datetime.fromisoformat(value) > MAX_AGE for value in timestamps):
        return "stale", None

    states = {record["state"] for record in observations}
    if "ambiguous" in states:
        return "needs_review", None
    publications = [record for record in observations if record["state"] == "published"]
    if publications:
        facts = {(record["public_url"], record["published_at"]) for record in publications}
        if (
            application in TERMINAL
            or states & TERMINAL
            or len(facts) != 1
            or any(
                record["provenance"]["source"] != "synthetic-facebook-record"
                for record in publications
            )
        ):
            return "needs_review", None
        url, published_at = next(iter(facts))
        if any(
            datetime.fromisoformat(record["observed_at"]) >= datetime.fromisoformat(published_at)
            for record in observations if record["state"] in {"accepted", "scheduled"}
        ):
            return "needs_review", None
        return "confirmed", url

    terminal = states & TERMINAL
    if len(terminal) > 1 or (application in TERMINAL and states and terminal != {application}):
        return "needs_review", None
    if terminal:
        return next(iter(terminal)), None
    if application in TERMINAL:
        return application, None
    if "scheduled" in states:
        return "scheduled", None
    if "accepted" in states:
        return "accepted", None
    if application == "approved" and submission is None:
        return "not_submitted", None
    return "unknown", None


def invoke(request, grant, read):
    def error(code):
        return {
            "request_id": request["request_id"],
            "error": {"code": code, "message": "Request could not be completed."},
        }

    if not validator("request").is_valid(request):
        request_id = request.get("request_id") if isinstance(request, dict) else None
        return error("INVALID_INPUT") if isinstance(request_id, str) and request_id else None
    if datetime.fromisoformat(request["deadline_at"]) <= NOW:
        return error("DEADLINE_EXCEEDED")
    if (
        not grant
        or grant["issuer"] != "synthetic-registry"
        or grant["audience"] != "synthetic-delivery-binding"
        or not grant["principal"]
        or datetime.fromisoformat(grant["expires_at"]) <= NOW
    ):
        return error("UNAUTHENTICATED")

    target = binding_key(request)
    channel = request["input"]["channel"]
    job = request["input"]["job_ref"]
    if (
        grant["revoked"]
        or binding_key(grant) != target
        or binding_key(FIXTURES["request"]) != target
        or grant["skill_id"] != request["skill_id"]
        or grant["resource"] != "fixture/delivery"
        or "pr.delivery.read" not in grant["scopes"]
        or job not in grant["jobs_by_channel"].get(channel, [])
    ):
        return error("FORBIDDEN")
    if any(request[field] != "1.0.0" for field in ("contract_version", "capability_version")):
        return error("INCOMPATIBLE_VERSION")

    try:
        snapshot = read(channel, job)
    except TimeoutError:
        return error("UNAVAILABLE")
    if not validator("snapshot").is_valid(snapshot):
        return error("UNAVAILABLE")
    keys = ("package_ref", "job_ref", "channel", "submission_ref")
    observed_at = datetime.fromisoformat(snapshot["observed_at"])
    if (
        snapshot["channel"] != channel
        or snapshot["job_ref"] != job
        or observed_at > NOW
        or datetime.fromisoformat(snapshot["application"]["observed_at"]) > observed_at
        or (snapshot["submission_ref"] is None and snapshot["observations"])
    ):
        return error("UNAVAILABLE")
    for record in snapshot["observations"]:
        recorded_at = datetime.fromisoformat(record["observed_at"])
        if (
            any(record[key] != snapshot[key] for key in keys)
            or recorded_at > observed_at
            or ("published_at" in record and datetime.fromisoformat(record["published_at"]) > recorded_at)
        ):
            return error("UNAVAILABLE")

    outcome, public_url = reconcile(snapshot)
    data = {
        **{key: snapshot[key] for key in keys},
        "application": snapshot["application"],
        "observations": snapshot["observations"],
        "outcome": outcome,
    }
    if public_url is not None:
        data["public_url"] = public_url
    return {
        **{key: request[key] for key in ECHO},
        "observed_at": snapshot["observed_at"],
        "provenance": snapshot["provenance"],
        "data": data,
    }


class DeliveryContractTests(unittest.TestCase):
    def setUp(self):
        self.request = FIXTURES["request"]
        self.grant = FIXTURES["grant"]

    def assert_error(self, actual, expected):
        status_validator("error").validate(actual)
        self.assertEqual(actual["request_id"], self.request["request_id"])
        self.assertEqual(actual["error"]["code"], expected)

    def test_schema(self):
        Draft202012Validator.check_schema(SCHEMA)
        validator("request").validate(self.request)
        validator("snapshot").validate(FIXTURES["snapshot"])

    def test_delivery_outcomes_and_evidence_preservation(self):
        for case in FIXTURES["cases"]:
            with self.subTest(case=case["name"]):
                snapshot = deepcopy(FIXTURES["snapshot"])
                overrides = deepcopy(case["overrides"])
                if "state" in overrides:
                    snapshot["application"]["state"] = overrides.pop("state")
                snapshot.update(overrides)
                read = Mock(return_value=snapshot)
                result = invoke(self.request, self.grant, read)
                read.assert_called_once_with(self.request["input"]["channel"], self.request["input"]["job_ref"])
                if case["expected"] == "UNAVAILABLE":
                    self.assert_error(result, "UNAVAILABLE")
                    continue
                validator("success").validate(result)
                data = result["data"]
                self.assertEqual(data["outcome"], case["expected"])
                for field in ("package_ref", "job_ref", "submission_ref", "application", "observations"):
                    self.assertEqual(data[field], snapshot[field])
                for field in ("observed_at", "provenance"):
                    self.assertEqual(result[field], snapshot[field])
                if case["expected"] == "confirmed":
                    publication = next(record for record in snapshot["observations"] if record["state"] == "published")
                    self.assertEqual(data["public_url"], publication["public_url"])
                else:
                    self.assertNotIn("public_url", data)

    def test_schema_rejects_confirmation_without_authoritative_observation(self):
        result = invoke(self.request, self.grant, Mock(return_value=FIXTURES["snapshot"]))
        data = result["data"]
        data.update(outcome="confirmed", public_url="https://facebook.example/posts/post-alpha")
        self.assertFalse(validator("success").is_valid(result))

    def test_denied_requests_never_read(self):
        for case in FIXTURES["denials"]:
            with self.subTest(case=case["name"]):
                request = {
                    **self.request,
                    **case.get("request", {}),
                    "input": {**self.request["input"], **case.get("input", {})},
                }
                changes = case.get("grant", {})
                grant = None if changes is None else {**self.grant, **changes}
                read = Mock()
                self.assert_error(invoke(request, grant, read), case["code"])
                read.assert_not_called()

    def test_timeout_does_not_affect_independent_status_module(self):
        self.assert_error(invoke(self.request, self.grant, Mock(side_effect=TimeoutError)), "UNAVAILABLE")
        peer = STATUS_FIXTURES["manifests"][1]
        request = {**STATUS_FIXTURES["request"], "module_id": peer["module_id"]}
        grant = {**STATUS_FIXTURES["grant"], "module_id": peer["module_id"], "scopes": ["peer.status.read"]}
        response = {
            **STATUS_FIXTURES["responses"]["success"],
            "module_id": peer["module_id"],
            "provenance": {"source": "synthetic-peer-projection"},
        }
        read = Mock(return_value=response)
        self.assertEqual(invoke_status(request, grant, peer, read), response)
        read.assert_called_once_with()
