"""Offline fixture validation. This binding is a test double."""
import json
import re
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).parent
SCHEMA = json.loads((HERE / "schema.json").read_text())
FIXTURES = json.loads((HERE / "fixtures.json").read_text())
NOW = datetime.fromisoformat(FIXTURES["now"])
IDENTITY = ("module_id", "instance_id", "environment")
ECHO = ("request_id", *IDENTITY, "contract_version", "capability_version")
TIMESTAMPS = FormatChecker()
CATALOG = {"schema.json#/$defs/statusInput", "schema.json#/$defs/statusData"}


@TIMESTAMPS.checks("date-time", raises=ValueError)
def valid_utc_timestamp(value):
    if not isinstance(value, str):
        return True
    if not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z", value
    ):
        return False
    datetime.fromisoformat(value)
    return True


def validator(name):
    return Draft202012Validator(
        {**SCHEMA, "$ref": f"#/$defs/{name}"}, format_checker=TIMESTAMPS
    )


def binding_key(record):
    return tuple(record[field] for field in IDENTITY)


def discover(manifest, enrolled_identity):
    validator("manifest").validate(manifest)
    if binding_key(manifest) != enrolled_identity:
        raise ValueError("Manifest does not match the enrolled identity")
    seen = set()
    for capability in manifest["capabilities"]:
        skill = capability["skill_id"]
        if skill in seen:
            raise ValueError("Duplicate capability")
        seen.add(skill)
        refs = {value for field, value in capability.items() if field.endswith("_schema")}
        if not refs <= CATALOG:
            raise ValueError("Unknown schema reference")
    return manifest


def invoke(request, grant, enrollment, read):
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
        or grant["audience"] != "synthetic-status-binding"
        or not grant["principal"]
        or datetime.fromisoformat(grant["expires_at"]) <= NOW
    ):
        return deny("UNAUTHENTICATED")
    if grant["revoked"] or binding_key(grant) != binding_key(request):
        return deny("FORBIDDEN")
    manifest = discover(enrollment, binding_key(enrollment))
    capability, = manifest["capabilities"]
    if (
        binding_key(manifest) != binding_key(request)
        or grant["skill_id"] != capability["skill_id"]
        or grant["resource"] != "fixture/status"
        or not set(capability["scopes"]) <= set(grant["scopes"])
        or capability["approval"] != "none"
    ):
        return deny("FORBIDDEN")
    if (
        request["contract_version"] not in manifest["contract_versions"]
        or request["capability_version"] != capability["version"]
    ):
        return deny("INCOMPATIBLE_VERSION")
    try:
        result = read()
    except TimeoutError:
        return deny("UNAVAILABLE")
    if not validator("success").is_valid(result) or any(
        result[key] != request[key] for key in ECHO
    ):
        return deny("UNAVAILABLE")
    age = (NOW - datetime.fromisoformat(result["observed_at"])).total_seconds()
    freshness = "stale" if age > FIXTURES["max_age_seconds"] else "fresh"
    if age < 0 or result["data"]["freshness"] != freshness:
        return deny("UNAVAILABLE")
    return result


class StatusContractTests(unittest.TestCase):
    def setUp(self):
        self.manifest, self.peer = FIXTURES["manifests"]
        self.request = FIXTURES["request"]
        self.grant = FIXTURES["grant"]
        self.responses = FIXTURES["responses"]

    def test_schema_and_manifest_discovery(self):
        Draft202012Validator.check_schema(SCHEMA)
        for manifest in FIXTURES["manifests"]:
            with self.subTest(module=manifest["module_id"]):
                self.assertEqual(discover(manifest, binding_key(manifest)), manifest)

    def test_discovery_rejects_identity_mismatch(self):
        with self.assertRaises(ValueError):
            discover(self.manifest, binding_key(self.peer))

    def test_discovery_rejects_duplicate_skills(self):
        duplicate = {**self.manifest, "capabilities": self.manifest["capabilities"] * 2}
        with self.assertRaises(ValueError):
            discover(duplicate, binding_key(self.manifest))

    def test_discovery_rejects_unpinned_schema_reference(self):
        capability = {**self.manifest["capabilities"][0], "output_schema": "unknown"}
        with self.assertRaises(ValueError):
            discover({**self.manifest, "capabilities": [capability]}, binding_key(self.manifest))

    def test_all_response_fixtures_validate(self):
        for name, response in self.responses.items():
            with self.subTest(name=name):
                validator("response").validate(response)

    def test_observations_preserve_provenance_and_timestamps(self):
        for name in ("success", "degraded", "stale"):
            with self.subTest(name=name):
                expected = self.responses[name]
                read = Mock(return_value=expected)
                actual = invoke(self.request, self.grant, self.manifest, read)
                self.assertEqual(actual, expected)
                read.assert_called_once_with()

    def test_denials_do_not_read_or_disclose_status(self):
        for case in FIXTURES["denials"]:
            with self.subTest(name=case["name"]):
                request = {**self.request, **case.get("request", {})}
                changes = case.get("grant", {})
                grant = None if changes is None else {**self.grant, **changes}
                read = Mock()
                actual = invoke(request, grant, self.manifest, read)
                validator("error").validate(actual)
                self.assertEqual(actual, case["expected"])
                read.assert_not_called()

    def test_uncorrelatable_request_is_dropped(self):
        read = Mock()
        for malformed in (None, {}, {**self.request, "request_id": ""}):
            with self.subTest(request=malformed):
                self.assertIsNone(invoke(malformed, self.grant, self.manifest, read))
        read.assert_not_called()

    def test_invalid_observations_fail_closed(self):
        base = self.responses["success"]
        for change in (
            {"provenance": {}},
            {"observed_at": "2026-11-27T14:59:50"},
            {"observed_at": "2026-11-27T14:00:00Z"},
            {"observed_at": "2026-11-27T15:00:01Z"},
            {"module_id": "synthetic-peer"},
        ):
            with self.subTest(change=change):
                read = Mock(return_value={**base, **change})
                self.assertEqual(
                    invoke(self.request, self.grant, self.manifest, read),
                    self.responses["unavailable"],
                )

    def test_unavailable_module_does_not_affect_peer(self):
        peer_request = {**self.request, "module_id": self.peer["module_id"], "request_id": "peer"}
        peer_grant = {**self.grant, "module_id": self.peer["module_id"], "scopes": ["peer.status.read"]}
        peer_response = {
            **self.responses["success"],
            "module_id": self.peer["module_id"],
            "request_id": "peer",
            "provenance": {"source": "synthetic-peer-projection"},
        }
        peer_read = Mock(return_value=peer_response)
        self.assertEqual(
            invoke(self.request, self.grant, self.manifest, Mock(side_effect=TimeoutError)),
            self.responses["unavailable"],
        )
        peer_read.assert_not_called()
        self.assertEqual(invoke(peer_request, peer_grant, self.peer, peer_read), peer_response)
        peer_read.assert_called_once_with()
