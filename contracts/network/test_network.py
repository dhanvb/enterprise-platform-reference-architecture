"""Static validation of A07 network governance contracts."""

import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path

from jsonschema import ValidationError


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SPEC = importlib.util.spec_from_file_location(
    "a07_network_evaluator",
    BASE / "evaluate.py",
)

NETWORK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NETWORK)


class NetworkPolicyTests(unittest.TestCase):

    def setUp(self):

        self.documents = NETWORK.reference_inputs()

        self.connectivity = self.documents["connectivity"]
        self.policy = self.documents["network_policy"]
        self.workload = self.documents["workload"]

    def evaluate(self):

        return NETWORK.evaluate(**self.documents)

    def assert_denied(self, reason):

        decision = self.evaluate()

        self.assertEqual(
            decision["outcome"],
            "denied",
        )

        self.assertIn(
            reason,
            decision["reasons"],
        )

    def test_valid_reference_connectivity(self):

        result = self.evaluate()

        self.assertEqual(result["outcome"], "eligible")
        self.assertEqual(result["runtimeOutcome"], "eligible")
        self.assertEqual(result["reasons"], [])

    def test_decision_is_advisory(self):

        result = self.evaluate()

        self.assertEqual(
            result["evaluationKind"],
            "advisory",
        )

        self.assertNotIn("authorized", result)
        self.assertNotIn("approved", result)

    def test_eligible_fixture(self):

        expected = NETWORK.load_json(
            BASE / "examples/eligible-decision.json"
        )

        self.assertEqual(
            self.evaluate(),
            expected,
        )

    def test_denied_fixture(self):

        self.connectivity["flows"].append({
            "direction": "egress",
            "peer": "unapproved-service",
            "protocol": "TCP",
            "destinationPort": 443,
        })

        expected = NETWORK.load_json(
            BASE / "examples/denied-decision.json"
        )

        self.assertEqual(
            self.evaluate(),
            expected,
        )

    def test_unknown_egress_destination(self):

        self.connectivity["flows"].append({
            "direction": "egress",
            "peer": "unknown-service",
            "protocol": "TCP",
            "destinationPort": 443,
        })

        self.assert_denied("FLOW_NOT_ALLOWED")

    def test_unapproved_ingress_peer(self):

        self.connectivity["flows"][0]["peer"] = (
            "unknown-gateway"
        )

        self.assert_denied("FLOW_NOT_ALLOWED")

    def test_unauthorized_ingress_port(self):

        self.connectivity["flows"][0][
            "destinationPort"
        ] = 22

        self.assert_denied(
            "INGRESS_LISTENER_MISMATCH"
        )

    def test_udp_application_ingress(self):

        self.connectivity["flows"][0][
            "protocol"
        ] = "UDP"

        self.assert_denied(
            "INGRESS_LISTENER_MISMATCH"
        )

    def test_missing_required_dns_udp(self):

        self.connectivity["flows"] = [
            flow
            for flow in self.connectivity["flows"]
            if not (
                flow["peer"] == "platform-dns"
                and flow["protocol"] == "UDP"
            )
        ]

        self.assert_denied("REQUIRED_FLOW_MISSING")

    def test_missing_required_dns_tcp(self):

        self.connectivity["flows"] = [
            flow
            for flow in self.connectivity["flows"]
            if not (
                flow["peer"] == "platform-dns"
                and flow["protocol"] == "TCP"
            )
        ]

        self.assert_denied("REQUIRED_FLOW_MISSING")

    def test_missing_required_ingress(self):

        self.connectivity["flows"] = [
            flow
            for flow in self.connectivity["flows"]
            if flow["direction"] != "ingress"
        ]

        self.assert_denied("REQUIRED_FLOW_MISSING")

    def test_optional_dependency_can_be_omitted(self):

        self.connectivity["flows"] = [
            flow
            for flow in self.connectivity["flows"]
            if flow["peer"] != "inventory-api"
        ]

        result = self.evaluate()

        self.assertEqual(
            result["outcome"],
            "eligible",
        )

    def test_empty_flow_request(self):

        self.connectivity["flows"] = []

        self.assert_denied("REQUIRED_FLOW_MISSING")

    def test_cross_team_request(self):

        self.connectivity["scope"]["teamId"] = (
            "unrelated-team"
        )

        self.assert_denied("REQUEST_SCOPE_MISMATCH")

    def test_cross_environment_request(self):

        self.connectivity["scope"][
            "environment"
        ] = "staging"

        self.assert_denied("REQUEST_SCOPE_MISMATCH")

    def test_wrong_application_scope(self):

        self.connectivity["scope"][
            "applicationId"
        ] = "another-api"

        self.assert_denied("REQUEST_SCOPE_MISMATCH")

    def test_wrong_workload_scope(self):

        self.connectivity["scope"][
            "workloadId"
        ] = "another-workload"

        self.assert_denied("REQUEST_SCOPE_MISMATCH")

    def test_cross_team_policy(self):

        self.policy["scope"]["teamId"] = (
            "another-team"
        )

        self.assert_denied("POLICY_SCOPE_MISMATCH")

    def test_cross_environment_policy(self):

        self.policy["scope"][
            "environment"
        ] = "staging"

        self.assert_denied("POLICY_SCOPE_MISMATCH")

    def test_onboarding_digest_mismatch(self):

        self.connectivity[
            "onboardingSha256"
        ] = "0" * 64

        self.assert_denied(
            "ONBOARDING_DIGEST_MISMATCH"
        )

    def test_workload_digest_mismatch(self):

        self.connectivity[
            "workloadSha256"
        ] = "0" * 64

        self.assert_denied(
            "WORKLOAD_DIGEST_MISMATCH"
        )

    def test_policy_version_mismatch(self):

        self.connectivity[
            "policyVersion"
        ] = "obsolete-policy"

        self.assert_denied(
            "POLICY_VERSION_MISMATCH"
        )

    def test_exposure_mismatch(self):

        self.connectivity["exposure"] = "public"

        self.assert_denied("EXPOSURE_MISMATCH")

    def test_public_exposure_not_supported(self):

        self.connectivity["exposure"] = "public"

        self.assert_denied(
            "PUBLIC_EXPOSURE_UNSUPPORTED"
        )

    def test_runtime_denial_propagates(self):

        self.workload["security"]["privileged"] = True

        self.connectivity["workloadSha256"] = (
            NETWORK.document_digest(self.workload)
        )

        result = self.evaluate()

        self.assertEqual(
            result["runtimeOutcome"],
            "denied",
        )

        self.assertEqual(
            result["outcome"],
            "denied",
        )

        self.assertIn(
            "RUNTIME_NOT_ELIGIBLE",
            result["reasons"],
        )

    def test_duplicate_policy_flow(self):

        duplicate = copy.deepcopy(
            self.policy["rules"][0]
        )

        # Different required flag means the objects
        # are structurally distinct but describe
        # the same connectivity flow.

        duplicate["required"] = False

        self.policy["rules"].append(duplicate)

        self.assert_denied(
            "DUPLICATE_POLICY_FLOW"
        )

    def test_duplicate_requested_flow(self):

        self.connectivity["flows"].append(
            copy.deepcopy(
                self.connectivity["flows"][0]
            )
        )

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_wildcard_peer_rejected(self):

        self.connectivity["flows"][0][
            "peer"
        ] = "*"

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_invalid_port_rejected(self):

        self.connectivity["flows"][0][
            "destinationPort"
        ] = 65536

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_zero_port_rejected(self):

        self.connectivity["flows"][0][
            "destinationPort"
        ] = 0

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_unknown_protocol_rejected(self):

        self.connectivity["flows"][0][
            "protocol"
        ] = "UNKNOWN"

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_unknown_property_rejected(self):

        self.connectivity["unexpected"] = True

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_default_allow_policy_rejected(self):

        self.policy["defaultAction"] = "allow"

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_invalid_digest_rejected(self):

        self.connectivity[
            "workloadSha256"
        ] = "invalid-digest"

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_missing_scope_property_rejected(self):

        del self.connectivity["scope"]["teamId"]

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_eligible_decision_cannot_have_reasons(self):

        result = self.evaluate()

        result["reasons"] = [
            "FLOW_NOT_ALLOWED"
        ]

        with self.assertRaises(ValidationError):

            NETWORK.validate(
                result,
                "decision.schema.json",
            )

    def test_denied_decision_requires_reason(self):

        result = self.evaluate()

        result["outcome"] = "denied"

        with self.assertRaises(ValidationError):

            NETWORK.validate(
                result,
                "decision.schema.json",
            )

    def test_denied_runtime_cannot_be_eligible(self):

        result = self.evaluate()

        result["runtimeOutcome"] = "denied"

        with self.assertRaises(ValidationError):

            NETWORK.validate(
                result,
                "decision.schema.json",
            )

    def test_decision_is_deterministic(self):

        first = self.evaluate()
        second = self.evaluate()

        self.assertEqual(first, second)

    def test_policy_content_changes_digest(self):

        original = self.evaluate()

        self.policy["rules"][-1][
            "required"
        ] = True

        modified = self.evaluate()

        self.assertNotEqual(
            original["inputDigests"]["networkPolicy"],
            modified["inputDigests"]["networkPolicy"],
        )

    def test_evaluator_does_not_mutate_inputs(self):

        original = copy.deepcopy(self.documents)

        self.evaluate()

        self.assertEqual(
            self.documents,
            original,
        )

    def test_cli_eligible_exit_code(self):

        result = subprocess.run(
            [
                sys.executable,
                str(BASE / "evaluate.py"),
            ],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )

        self.assertEqual(result.returncode, 0)

        decision = json.loads(result.stdout)

        self.assertEqual(
            decision["outcome"],
            "eligible",
        )

    def test_cli_denied_exit_code(self):

        self.connectivity["flows"].append({
            "direction": "egress",
            "peer": "unapproved-service",
            "protocol": "TCP",
            "destinationPort": 443,
        })

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "denied.json"

            NETWORK.write_json(
                path,
                self.connectivity,
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(BASE / "evaluate.py"),
                    "--connectivity",
                    str(path),
                ],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )

        self.assertEqual(result.returncode, 1)

        decision = json.loads(result.stdout)

        self.assertEqual(
            decision["outcome"],
            "denied",
        )

    def test_cli_invalid_input_exit_code(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid.json"

            path.write_text(
                "{invalid-json",
                encoding="utf-8",
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(BASE / "evaluate.py"),
                    "--connectivity",
                    str(path),
                ],
                capture_output=True,
                text=True,
                cwd=ROOT,
            )

        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
