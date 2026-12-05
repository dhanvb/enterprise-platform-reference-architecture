"""Offline advisory network policy evaluator."""

import argparse
import importlib.util
import json
import sys

from pathlib import Path

from jsonschema import ValidationError, SchemaError


BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

API_VERSION = "platform.example.org/network/v1"


# Load the existing A06 evaluator without introducing
# a conflicting module named evaluate.

SPEC = importlib.util.spec_from_file_location(
    "a07_upstream_runtime_evaluator",
    ROOT / "contracts/runtime/evaluate.py",
)

RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)


def load_json(path):
    """Load a UTF-8 JSON document."""

    return json.loads(
        Path(path).read_text(encoding="utf-8")
    )


def write_json(path, document):
    """Write deterministic, human-readable JSON."""

    Path(path).write_text(
        json.dumps(
            document,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )


def document_digest(document):
    """Reuse the existing reference digest convention."""

    return RUNTIME.document_digest(document)


def validate(document, schema_name):
    """Validate an A07 document against its schema."""

    RUNTIME.validate(
        document,
        BASE / schema_name,
    )


def flow_key(flow):
    """Represent a flow as an exact-match tuple."""

    return (
        flow["direction"],
        flow["peer"],
        flow["protocol"],
        flow["destinationPort"],
    )


def evaluate(
    declaration,
    promotion,
    workload,
    runtime_policy,
    connectivity,
    network_policy,
):
    """Return a deterministic advisory network decision."""

    validate(
        connectivity,
        "connectivity.schema.json",
    )

    validate(
        network_policy,
        "policy.schema.json",
    )

    # Recompute the upstream assessment rather than
    # accepting an externally supplied eligible result.

    runtime_decision = RUNTIME.evaluate(
        declaration,
        promotion,
        workload,
        runtime_policy,
    )

    reasons = set()

    def deny_if(condition, reason):
        if condition:
            reasons.add(reason)

    declaration_hash = document_digest(declaration)
    workload_hash = document_digest(workload)

    expected_scope = {
        "applicationId": declaration["metadata"]["applicationId"],
        "teamId": declaration["owner"]["teamId"],
        "environment": declaration["target"]["environment"],
        "workloadId": workload["workloadId"],
    }

    # Application, team, environment and workload
    # consistency.

    deny_if(
        connectivity["scope"] != expected_scope,
        "REQUEST_SCOPE_MISMATCH",
    )

    deny_if(
        network_policy["scope"] != expected_scope,
        "POLICY_SCOPE_MISMATCH",
    )

    # Bind the requested connectivity to the exact
    # application and runtime workload documents.

    deny_if(
        connectivity["onboardingSha256"]
        != declaration_hash,
        "ONBOARDING_DIGEST_MISMATCH",
    )

    deny_if(
        connectivity["workloadSha256"]
        != workload_hash,
        "WORKLOAD_DIGEST_MISMATCH",
    )

    deny_if(
        connectivity["policyVersion"]
        != network_policy["policyVersion"],
        "POLICY_VERSION_MISMATCH",
    )

    # A07 does not replace upstream runtime governance.

    deny_if(
        runtime_decision["outcome"] != "eligible",
        "RUNTIME_NOT_ELIGIBLE",
    )

    declared_network = declaration["network"]

    # Exposure consistency.

    deny_if(
        connectivity["exposure"]
        != declared_network["exposure"],
        "EXPOSURE_MISMATCH",
    )

    # Public exposure requires a separate implementation
    # and authorization model outside this demonstrator.

    deny_if(
        connectivity["exposure"] == "public"
        or declared_network["exposure"] == "public",
        "PUBLIC_EXPOSURE_UNSUPPORTED",
    )

    # This reference model supports TCP application
    # ingress to the declared application listener.

    for flow in connectivity["flows"]:

        if flow["direction"] == "ingress":

            deny_if(
                flow["protocol"] != "TCP"
                or flow["destinationPort"]
                != declared_network["containerPort"],
                "INGRESS_LISTENER_MISMATCH",
            )

    # Convert requested connectivity into exact tuples.

    requested_flows = {
        flow_key(flow)
        for flow in connectivity["flows"]
    }

    allowed_flows = set()
    required_flows = set()

    for rule in network_policy["rules"]:

        key = flow_key(rule["flow"])

        deny_if(
            key in allowed_flows,
            "DUPLICATE_POLICY_FLOW",
        )

        allowed_flows.add(key)

        if rule["required"]:
            required_flows.add(key)

    # Default-deny semantics:
    # every requested flow must be explicitly permitted.

    unapproved_flows = requested_flows - allowed_flows

    deny_if(
        bool(unapproved_flows),
        "FLOW_NOT_ALLOWED",
    )

    # Mandatory dependencies specified by policy
    # must be present in the request.

    missing_required_flows = (
        required_flows - requested_flows
    )

    deny_if(
        bool(missing_required_flows),
        "REQUIRED_FLOW_MISSING",
    )

    decision = {
        "apiVersion": API_VERSION,
        "kind": "NetworkDecision",
        "evaluationKind": "advisory",
        "scope": expected_scope,
        "policyVersion": network_policy["policyVersion"],
        "inputDigests": {
            "declaration": declaration_hash,
            "promotion": document_digest(promotion),
            "workload": workload_hash,
            "runtimePolicy": document_digest(runtime_policy),
            "runtimeDecision": document_digest(runtime_decision),
            "connectivity": document_digest(connectivity),
            "networkPolicy": document_digest(network_policy),
        },
        "runtimeOutcome": runtime_decision["outcome"],
        "outcome": "denied" if reasons else "eligible",
        "reasons": sorted(reasons),
    }

    validate(
        decision,
        "decision.schema.json",
    )

    return decision


def reference_paths():
    """Return paths to the illustrative reference inputs."""

    return {
        "declaration":
            ROOT / "contracts/examples/valid-production.json",

        "promotion":
            ROOT / "contracts/delivery/examples/"
            "production-promotion.json",

        "workload":
            ROOT / "contracts/runtime/examples/"
            "production-workload.json",

        "runtime_policy":
            ROOT / "contracts/runtime/examples/"
            "production-policy.json",

        "connectivity":
            BASE / "examples/production-connectivity.json",

        "network_policy":
            BASE / "examples/production-policy.json",
    }


def reference_inputs():
    """Load fresh copies of all reference inputs."""

    return {
        name: load_json(path)
        for name, path in reference_paths().items()
    }


def main():

    parser = argparse.ArgumentParser(
        description="A07 offline network policy assessment",
    )

    for name, path in reference_paths().items():

        parser.add_argument(
            "--" + name.replace("_", "-"),
            dest=name,
            type=Path,
            default=path,
        )

    parser.add_argument(
        "--output",
        type=Path,
        help="Optional JSON decision output path",
    )

    args = parser.parse_args()

    try:

        documents = {
            name: load_json(getattr(args, name))
            for name in reference_paths()
        }

        decision = evaluate(**documents)

        if args.output:
            write_json(args.output, decision)

        print(
            json.dumps(
                decision,
                indent=2,
                sort_keys=True,
                ensure_ascii=False,
            )
        )

        return (
            0 if decision["outcome"] == "eligible" else 1
        )

    except (
        OSError,
        ValueError,
        ValidationError,
        SchemaError,
    ) as exc:

        print(
            f"Assessment error: {exc}",
            file=sys.stderr,
        )

        return 2


if __name__ == "__main__":
    sys.exit(main())
