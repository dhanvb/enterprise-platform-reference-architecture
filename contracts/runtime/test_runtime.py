"""Static verification of A06 runtime policy contracts."""

import copy
import importlib.util
import json
import unittest

from pathlib import Path

from jsonschema import ValidationError


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SPEC = importlib.util.spec_from_file_location(
    "a06_runtime_evaluator",
    BASE / "evaluate.py",
)

RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)


def load(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8")
    )


class RuntimePolicyTests(unittest.TestCase):

    def setUp(self):
        self.declaration = load(
            ROOT / "contracts/examples/valid-production.json"
        )

        self.promotion = load(
            ROOT
            / "contracts/delivery/examples/production-promotion.json"
        )

        self.workload = load(
            BASE / "examples/production-workload.json"
        )

        self.policy = load(
            BASE / "examples/production-policy.json"
        )

    def evaluate(self):
        return RUNTIME.evaluate(
            self.declaration,
            self.promotion,
            self.workload,
            self.policy,
        )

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

    def test_valid_production_workload(self):
        decision = self.evaluate()

        self.assertEqual(
            decision["outcome"],
            "eligible",
        )

        self.assertEqual(
            decision["evaluationKind"],
            "advisory",
        )

        self.assertEqual(
            decision["reasons"],
            [],
        )

    def test_deterministic_decision(self):
        self.assertEqual(
            self.evaluate(),
            self.evaluate(),
        )

    def test_application_identity_mismatch(self):
        self.workload["applicationId"] = "unknown-app"

        self.assert_denied(
            "APPLICATION_ID_MISMATCH"
        )

    def test_team_identity_mismatch(self):
        self.workload["teamId"] = "unknown-team"

        self.assert_denied(
            "TEAM_ID_MISMATCH"
        )

    def test_environment_mismatch(self):
        self.workload["environment"] = "staging"

        self.assert_denied(
            "DECLARED_ENVIRONMENT_MISMATCH"
        )

    def test_onboarding_revision_mismatch(self):
        self.workload["onboardingRevision"] = 2

        self.assert_denied(
            "ONBOARDING_REVISION_MISMATCH"
        )

    def test_onboarding_digest_mismatch(self):
        self.workload["onboardingSha256"] = "b" * 64

        self.assert_denied(
            "ONBOARDING_DIGEST_MISMATCH"
        )

    def test_changed_declaration(self):
        self.declaration["metadata"]["revision"] += 1

        self.assert_denied(
            "ONBOARDING_DIGEST_MISMATCH"
        )

    def test_promotion_application_mismatch(self):
        self.promotion["applicationId"] = "another-app"

        self.assert_denied(
            "PROMOTION_APPLICATION_MISMATCH"
        )

    def test_promotion_environment_mismatch(self):
        self.promotion["targetEnvironment"] = "staging"

        self.assert_denied(
            "PROMOTION_ENVIRONMENT_MISMATCH"
        )

    def test_promotion_digest_mismatch(self):
        self.promotion["onboarding"]["sha256"] = "b" * 64

        self.assert_denied(
            "PROMOTION_ONBOARDING_DIGEST_MISMATCH"
        )

    def test_promotion_revision_mismatch(self):
        self.promotion["onboarding"]["revision"] = 2

        self.assert_denied(
            "PROMOTION_ONBOARDING_REVISION_MISMATCH"
        )

    def test_release_identity_mismatch(self):
        self.workload["releaseId"] = "unknown-release"

        self.assert_denied(
            "RELEASE_ID_MISMATCH"
        )

    def test_artifact_digest_mismatch(self):
        self.workload["artifactDigest"] = (
            "sha256:" + "b" * 64
        )

        self.assert_denied(
            "ARTIFACT_DIGEST_MISMATCH"
        )

    def test_configuration_revision_mismatch(self):
        self.workload["configurationRevision"] = "d" * 40

        self.assert_denied(
            "CONFIGURATION_REVISION_MISMATCH"
        )

    def test_mutable_artifact_rejected(self):
        self.workload["artifactDigest"] = "latest"

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_declared_replica_boundary(self):
        self.workload["replicas"] = 3

        self.assert_denied(
            "DECLARED_REPLICA_BOUNDARY_EXCEEDED"
        )

    def test_replica_reduction(self):
        self.workload["replicas"] = 1

        self.assertEqual(
            self.evaluate()["outcome"],
            "eligible",
        )

    def test_policy_replica_boundary(self):
        self.workload["replicas"] = 11

        self.assert_denied(
            "POLICY_REPLICA_LIMIT_EXCEEDED"
        )

    def test_cpu_request_boundary(self):
        self.workload["resources"]["cpuRequestMilli"] = 500

        self.assert_denied(
            "CPU_REQUEST_MISMATCH"
        )

    def test_cpu_limit_boundary(self):
        self.workload["resources"]["cpuLimitMilli"] = 2000

        self.assert_denied(
            "CPU_LIMIT_MISMATCH"
        )

    def test_memory_request_boundary(self):
        self.workload["resources"]["memoryRequestKi"] = 524288

        self.assert_denied(
            "MEMORY_REQUEST_MISMATCH"
        )

    def test_memory_limit_boundary(self):
        self.workload["resources"]["memoryLimitKi"] = 2097152

        self.assert_denied(
            "MEMORY_LIMIT_MISMATCH"
        )

    def test_cpu_request_above_limit(self):
        self.workload["resources"]["cpuRequestMilli"] = 2000

        self.assert_denied(
            "CPU_REQUEST_EXCEEDS_LIMIT"
        )

    def test_memory_request_above_limit(self):
        self.workload["resources"]["memoryRequestKi"] = 2097152

        self.assert_denied(
            "MEMORY_REQUEST_EXCEEDS_LIMIT"
        )

    def test_workload_identity_mismatch(self):
        self.workload["identity"]["workloadIdentity"] = (
            "platform-administrator"
        )

        self.assert_denied(
            "WORKLOAD_IDENTITY_MISMATCH"
        )

    def test_isolation_class_denied(self):
        self.workload["placement"]["isolationClass"] = (
            "dedicated-environment"
        )

        self.assert_denied(
            "ISOLATION_CLASS_NOT_ALLOWED"
        )

    def test_isolation_class_allowed(self):
        self.workload["placement"]["isolationClass"] = (
            "dedicated-pool"
        )

        self.assertEqual(
            self.evaluate()["outcome"],
            "eligible",
        )

    def test_forbidden_security_flags(self):
        cases = {
            "privileged":
                "PRIVILEGED_EXECUTION_FORBIDDEN",
            "allowPrivilegeEscalation":
                "PRIVILEGE_ESCALATION_FORBIDDEN",
            "hostNetwork":
                "HOST_NETWORK_FORBIDDEN",
            "hostPID":
                "HOST_PID_FORBIDDEN",
            "hostIPC":
                "HOST_IPC_FORBIDDEN",
            "hostFilesystemAccess":
                "HOST_FILESYSTEM_ACCESS_FORBIDDEN",
        }

        original = copy.deepcopy(self.workload)

        for field, reason in cases.items():
            with self.subTest(field=field):
                self.workload = copy.deepcopy(original)
                self.workload["security"][field] = True

                self.assert_denied(reason)

    def test_non_root_required(self):
        self.workload["security"]["runAsNonRoot"] = False

        self.assert_denied(
            "NON_ROOT_EXECUTION_REQUIRED"
        )

    def test_read_only_filesystem_required(self):
        self.workload["security"][
            "readOnlyRootFilesystem"
        ] = False

        self.assert_denied(
            "READ_ONLY_ROOT_FILESYSTEM_REQUIRED"
        )

    def test_readiness_required(self):
        self.workload["health"]["readinessConfigured"] = False

        self.assert_denied(
            "READINESS_CONFIGURATION_REQUIRED"
        )

    def test_readiness_path_mismatch(self):
        self.workload["health"]["readinessPath"] = "/unknown"

        self.assert_denied(
            "READINESS_PATH_MISMATCH"
        )

    def test_policy_version_mismatch(self):
        self.workload["policyVersion"] = "unknown-policy"

        self.assert_denied(
            "POLICY_VERSION_MISMATCH"
        )

    def test_policy_environment_mismatch(self):
        self.policy["environment"] = "staging"

        self.assert_denied(
            "POLICY_ENVIRONMENT_MISMATCH"
        )

    def test_missing_security_rejected(self):
        del self.workload["security"]

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_unknown_property_rejected(self):
        self.workload["approved"] = True

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_missing_policy_property_rejected(self):
        del self.policy["requireNonRoot"]

        with self.assertRaises(ValidationError):
            self.evaluate()

    def test_policy_digest_binding(self):
        original = self.evaluate()

        self.policy["maximumReplicas"] = 9

        updated = self.evaluate()

        self.assertNotEqual(
            original["policySha256"],
            updated["policySha256"],
        )

    def test_workload_digest_binding(self):
        original = self.evaluate()

        self.workload["replicas"] = 1

        updated = self.evaluate()

        self.assertNotEqual(
            original["workloadSha256"],
            updated["workloadSha256"],
        )

    def test_multiple_policy_violations(self):
        self.workload["replicas"] = 12
        self.workload["security"]["privileged"] = True

        result = self.evaluate()

        self.assertEqual(
            result["outcome"],
            "denied",
        )

        self.assertIn(
            "PRIVILEGED_EXECUTION_FORBIDDEN",
            result["reasons"],
        )

        self.assertIn(
            "DECLARED_REPLICA_BOUNDARY_EXCEEDED",
            result["reasons"],
        )

        self.assertEqual(
            result["reasons"],
            sorted(set(result["reasons"])),
        )

    def test_cpu_quantity_normalization(self):
        self.assertEqual(
            RUNTIME.cpu_to_milli("250m"),
            250,
        )

        self.assertEqual(
            RUNTIME.cpu_to_milli("1"),
            1000,
        )

    def test_memory_quantity_normalization(self):
        self.assertEqual(
            RUNTIME.memory_to_ki("256Mi"),
            262144,
        )

        self.assertEqual(
            RUNTIME.memory_to_ki("1Gi"),
            1048576,
        )

    def test_fractional_millicore_rejected(self):
        with self.assertRaises(ValueError):
            RUNTIME.cpu_to_milli("0.0001")

    def test_decision_has_no_authorization(self):
        decision = self.evaluate()

        self.assertNotIn(
            "authorized",
            decision,
        )

        self.assertNotIn(
            "approved",
            decision,
        )

    def test_eligible_decision_with_reasons_rejected(self):
        decision = self.evaluate()
        decision["reasons"] = ["INVALID_REASON"]

        with self.assertRaises(ValidationError):
            RUNTIME.validate(
                decision,
                BASE / "decision.schema.json",
            )

    def test_denied_decision_without_reasons_rejected(self):
        decision = self.evaluate()
        decision["outcome"] = "denied"

        with self.assertRaises(ValidationError):
            RUNTIME.validate(
                decision,
                BASE / "decision.schema.json",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)