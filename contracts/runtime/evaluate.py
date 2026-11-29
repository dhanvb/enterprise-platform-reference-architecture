"""Offline advisory runtime policy evaluator."""

import argparse
import hashlib
import json
import re
import sys

from decimal import Decimal
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def load_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8")
    )


def document_digest(document):
    """Reference JSON digest, not a signing protocol."""
    serialized = json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def validate(document, schema_path):
    schema = load_json(schema_path)

    Draft202012Validator.check_schema(schema)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    validator.validate(document)


def exact_integer(value):
    if value != value.to_integral_value():
        raise ValueError(
            "Resource quantity cannot be normalized exactly"
        )
    return int(value)


def cpu_to_milli(quantity):
    quantity = str(quantity)

    if not re.fullmatch(
        r"[0-9]+(?:\.[0-9]+)?m?",
        quantity,
    ):
        raise ValueError(
            f"Unsupported CPU quantity: {quantity}"
        )

    if quantity.endswith("m"):
        value = Decimal(quantity[:-1])
    else:
        value = Decimal(quantity) * 1000

    return exact_integer(value)


def memory_to_ki(quantity):
    quantity = str(quantity)

    match = re.fullmatch(
        r"([0-9]+(?:\.[0-9]+)?)(Ki|Mi|Gi|Ti)",
        quantity,
    )

    if not match:
        raise ValueError(
            f"Unsupported memory quantity: {quantity}"
        )

    amount, unit = match.groups()

    factors = {
        "Ki": 1,
        "Mi": 1024,
        "Gi": 1024 ** 2,
        "Ti": 1024 ** 3,
    }

    return exact_integer(
        Decimal(amount) * factors[unit]
    )


def evaluate(declaration, promotion, workload, policy):
    """Return a deterministic advisory runtime decision."""

    validate(
        declaration,
        ROOT / "contracts/onboarding/schema.json",
    )

    validate(
        promotion,
        ROOT / "contracts/delivery/promotion-request.schema.json",
    )

    validate(
        workload,
        BASE / "workload.schema.json",
    )

    validate(
        policy,
        BASE / "policy.schema.json",
    )

    reasons = []

    def deny_if(condition, reason):
        if condition:
            reasons.append(reason)

    declaration_hash = document_digest(declaration)

    metadata = declaration["metadata"]
    owner = declaration["owner"]
    target = declaration["target"]
    declared_workload = declaration["workload"]

    # Application identity and declaration binding.

    deny_if(
        workload["applicationId"]
        != metadata["applicationId"],
        "APPLICATION_ID_MISMATCH",
    )

    deny_if(
        workload["teamId"] != owner["teamId"],
        "TEAM_ID_MISMATCH",
    )

    deny_if(
        workload["environment"]
        != target["environment"],
        "DECLARED_ENVIRONMENT_MISMATCH",
    )

    deny_if(
        workload["onboardingRevision"]
        != metadata["revision"],
        "ONBOARDING_REVISION_MISMATCH",
    )

    deny_if(
        workload["onboardingSha256"]
        != declaration_hash,
        "ONBOARDING_DIGEST_MISMATCH",
    )

    # Release and promotion request binding.
    # A promotion request is not authorization.

    deny_if(
        promotion["applicationId"]
        != metadata["applicationId"],
        "PROMOTION_APPLICATION_MISMATCH",
    )

    deny_if(
        promotion["targetEnvironment"]
        != workload["environment"],
        "PROMOTION_ENVIRONMENT_MISMATCH",
    )

    deny_if(
        promotion["onboarding"]["revision"]
        != metadata["revision"],
        "PROMOTION_ONBOARDING_REVISION_MISMATCH",
    )

    deny_if(
        promotion["onboarding"]["sha256"]
        != declaration_hash,
        "PROMOTION_ONBOARDING_DIGEST_MISMATCH",
    )

    deny_if(
        workload["releaseId"]
        != promotion["releaseId"],
        "RELEASE_ID_MISMATCH",
    )

    deny_if(
        workload["artifactDigest"]
        != promotion["artifactDigest"],
        "ARTIFACT_DIGEST_MISMATCH",
    )

    deny_if(
        workload["configurationRevision"]
        != promotion["configurationRevision"],
        "CONFIGURATION_REVISION_MISMATCH",
    )

    # Reference policy version and environment.

    deny_if(
        workload["policyVersion"]
        != policy["policyVersion"],
        "POLICY_VERSION_MISMATCH",
    )

    deny_if(
        workload["environment"]
        != policy["environment"],
        "POLICY_ENVIRONMENT_MISMATCH",
    )

    # Replica boundaries.

    deny_if(
        workload["replicas"]
        > declared_workload["replicas"],
        "DECLARED_REPLICA_BOUNDARY_EXCEEDED",
    )

    deny_if(
        workload["replicas"]
        > policy["maximumReplicas"],
        "POLICY_REPLICA_LIMIT_EXCEEDED",
    )

    # Per-replica resource boundaries.

    declared_resources = declared_workload["resources"]

    expected = {
        "cpuRequestMilli": cpu_to_milli(
            declared_resources["cpuRequest"]
        ),
        "cpuLimitMilli": cpu_to_milli(
            declared_resources["cpuLimit"]
        ),
        "memoryRequestKi": memory_to_ki(
            declared_resources["memoryRequest"]
        ),
        "memoryLimitKi": memory_to_ki(
            declared_resources["memoryLimit"]
        ),
    }

    resources = workload["resources"]

    resource_reason_codes = {
        "cpuRequestMilli": "CPU_REQUEST_MISMATCH",
        "cpuLimitMilli": "CPU_LIMIT_MISMATCH",
        "memoryRequestKi": "MEMORY_REQUEST_MISMATCH",
        "memoryLimitKi": "MEMORY_LIMIT_MISMATCH",
    }

    for name, expected_value in expected.items():
        deny_if(
            resources[name] != expected_value,
            resource_reason_codes[name],
        )

    deny_if(
        resources["cpuRequestMilli"]
        > resources["cpuLimitMilli"],
        "CPU_REQUEST_EXCEEDS_LIMIT",
    )

    deny_if(
        resources["memoryRequestKi"]
        > resources["memoryLimitKi"],
        "MEMORY_REQUEST_EXCEEDS_LIMIT",
    )

    # Workload identity naming convention.
    # This does not authenticate an actual workload.

    expected_identity = (
        f"{metadata['applicationId']}-"
        f"{target['environment']}"
    )

    deny_if(
        workload["identity"]["workloadIdentity"]
        != expected_identity,
        "WORKLOAD_IDENTITY_MISMATCH",
    )

    # Isolation policy.
    # Actual scheduling is outside this demonstrator.

    deny_if(
        workload["placement"]["isolationClass"]
        not in policy["allowedIsolationClasses"],
        "ISOLATION_CLASS_NOT_ALLOWED",
    )

    # Mandatory runtime security restrictions.

    security = workload["security"]

    deny_if(
        security["privileged"],
        "PRIVILEGED_EXECUTION_FORBIDDEN",
    )

    deny_if(
        security["allowPrivilegeEscalation"],
        "PRIVILEGE_ESCALATION_FORBIDDEN",
    )

    deny_if(
        security["hostNetwork"],
        "HOST_NETWORK_FORBIDDEN",
    )

    deny_if(
        security["hostPID"],
        "HOST_PID_FORBIDDEN",
    )

    deny_if(
        security["hostIPC"],
        "HOST_IPC_FORBIDDEN",
    )

    deny_if(
        security["hostFilesystemAccess"],
        "HOST_FILESYSTEM_ACCESS_FORBIDDEN",
    )

    deny_if(
        policy["requireNonRoot"]
        and not security["runAsNonRoot"],
        "NON_ROOT_EXECUTION_REQUIRED",
    )

    deny_if(
        policy["requireReadOnlyRootFilesystem"]
        and not security["readOnlyRootFilesystem"],
        "READ_ONLY_ROOT_FILESYSTEM_REQUIRED",
    )

    # Health declaration consistency.
    # No live endpoint is contacted.

    health = workload["health"]

    deny_if(
        policy["requireReadiness"]
        and not health["readinessConfigured"],
        "READINESS_CONFIGURATION_REQUIRED",
    )

    deny_if(
        health["readinessPath"]
        != declaration["operations"]["healthPath"],
        "READINESS_PATH_MISMATCH",
    )

    decision = {
        "apiVersion": "platform.example.org/runtime/v1",
        "kind": "RuntimeDecision",
        "evaluationKind": "advisory",
        "workloadId": workload["workloadId"],
        "applicationId": workload["applicationId"],
        "environment": workload["environment"],
        "releaseId": workload["releaseId"],
        "artifactDigest": workload["artifactDigest"],
        "configurationRevision": (
            workload["configurationRevision"]
        ),
        "onboardingSha256": declaration_hash,
        "workloadSha256": document_digest(workload),
        "policySha256": document_digest(policy),
        "promotionSha256": document_digest(promotion),
        "policyVersion": policy["policyVersion"],
        "outcome": "denied" if reasons else "eligible",
        "reasons": sorted(set(reasons)),
    }

    validate(
        decision,
        BASE / "decision.schema.json",
    )

    return decision


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate advisory runtime workload policy"
        )
    )

    parser.add_argument(
        "--declaration",
        required=True,
    )

    parser.add_argument(
        "--promotion",
        required=True,
    )

    parser.add_argument(
        "--workload",
        required=True,
    )

    parser.add_argument(
        "--policy",
        required=True,
    )

    parser.add_argument("--output")

    args = parser.parse_args()

    try:
        decision = evaluate(
            load_json(args.declaration),
            load_json(args.promotion),
            load_json(args.workload),
            load_json(args.policy),
        )

        output = json.dumps(
            decision,
            indent=2,
            sort_keys=True,
        ) + "\n"

        if args.output:
            Path(args.output).write_text(
                output,
                encoding="utf-8",
            )
        else:
            print(output, end="")

        return (
            0 if decision["outcome"] == "eligible"
            else 1
        )

    except Exception as exc:
        print(
            f"Evaluation error: {exc}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    sys.exit(main())