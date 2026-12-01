import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent


def load_json(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class IdentityContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures = load_json("fixtures.json")
        cls.client_validator = Draft202012Validator(
            load_json("client.schema.json"), format_checker=FormatChecker()
        )
        cls.grant_validator = Draft202012Validator(
            load_json("grant.schema.json"), format_checker=FormatChecker()
        )

    def test_all_client_registrations_match_schema(self):
        for name, client in self.fixtures["clients"].items():
            with self.subTest(name=name):
                self.client_validator.validate(client)

    def test_valid_pr_read_grant_matches_schema_and_registration(self):
        grant = self.fixtures["grants"]["valid_pr_read"]
        client = self.fixtures["clients"]["pr_read_only"]
        self.grant_validator.validate(grant)
        self.assertEqual(grant["client_id"], client["client_id"])
        self.assertEqual(grant["audience"], client["module_id"])
        self.assertLess(grant["issued_at"], grant["expires_at"])
        self.assertTrue(set(grant["scopes"]).issubset(client["allowed_scopes"]))

    def test_pr_registration_is_strictly_read_only(self):
        scopes = self.fixtures["clients"]["pr_read_only"]["allowed_scopes"]
        self.assertEqual(
            set(scopes),
            {
                "pr.status.read",
                "pr.calendar.read",
                "pr.approvals.read",
                "pr.delivery.read",
            },
        )
        self.assertFalse(any(scope.endswith(".publish") for scope in scopes))
        self.assertFalse(any(not scope.endswith(".read") for scope in scopes))

    def test_publish_scope_escalation_is_denied(self):
        grant = self.fixtures["grants"]["invalid_pr_publish_escalation"]
        client = self.fixtures["clients"]["pr_read_only"]
        self.grant_validator.validate(grant)
        self.assertFalse(set(grant["scopes"]).issubset(client["allowed_scopes"]))

    def test_cross_client_audience_is_denied(self):
        grant = self.fixtures["grants"]["invalid_cross_client_audience"]
        client = self.fixtures["clients"]["pr_read_only"]
        self.grant_validator.validate(grant)
        self.assertNotEqual(grant["audience"], client["module_id"])

    def test_redirects_are_exact_https_allowlist_entries(self):
        for client in self.fixtures["clients"].values():
            for uri in client["redirect_uris"]:
                self.assertTrue(uri.startswith("https://"))
                self.assertNotIn("*", uri)
                self.assertNotIn("#", uri)

    def test_clients_do_not_share_scopes(self):
        clients = list(self.fixtures["clients"].values())
        for index, left in enumerate(clients):
            for right in clients[index + 1 :]:
                self.assertTrue(
                    set(left["allowed_scopes"]).isdisjoint(right["allowed_scopes"])
                )

    def test_grey_is_not_an_elarion_client_or_authority(self):
        serialized = json.dumps(self.fixtures).lower()
        self.assertNotIn('"grey', serialized)


if __name__ == "__main__":
    unittest.main()

