"""A07 architecture evidence and repository validation."""

import csv
import importlib.util
import json
import re

from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "contracts/network"

SPEC = importlib.util.spec_from_file_location(
    "a07_repository_network_evaluator",
    BASE / "evaluate.py",
)

NETWORK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(NETWORK)


REQUIRED_FILES = [

    "docs/architecture/11-enterprise-network-governance.md",

    "docs/hld/HLD-006-network-platform.md",

    "docs/lld/LLD-001-network-policy-evaluator.md",

    "docs/adr/ADR-012-default-deny-connectivity.md",

    "docs/adr/ADR-013-network-enforcement-and-verification.md",

    "docs/assets/diagrams/src/08-network-governance.dot",

    "docs/assets/diagrams/svg/08-network-governance.svg",

    "docs/decisions/network-traceability.csv",

    "docs/decisions/network-risk-register.csv",

    "contracts/network/README.md",

    "contracts/network/connectivity.schema.json",

    "contracts/network/policy.schema.json",

    "contracts/network/decision.schema.json",

    "contracts/network/evaluate.py",

    "contracts/network/test_network.py",

    "contracts/network/examples/production-connectivity.json",

    "contracts/network/examples/production-policy.json",

    "contracts/network/examples/eligible-decision.json",

    "contracts/network/examples/denied-decision.json",

    "validation/tests/test_a07.py",

    "validation/reports/A07-validation.md",

    "evidence/A07.md",

    ".github/workflows/a07-validation.yml",
]


def read_text(relative_path):

    return (
        ROOT / relative_path
    ).read_text(encoding="utf-8")


def load_csv(relative_path):

    with (
        ROOT / relative_path
    ).open(
        encoding="utf-8",
        newline="",
    ) as handle:

        return list(csv.DictReader(handle))


def test_required_artifacts_exist():

    for relative_path in REQUIRED_FILES:

        path = ROOT / relative_path

        assert path.is_file(), (
            f"Missing artifact: {relative_path}"
        )

        assert path.stat().st_size > 0, (
            f"Empty artifact: {relative_path}"
        )


def test_contract_schemas_are_valid():

    schemas = [

        "connectivity.schema.json",
        "policy.schema.json",
        "decision.schema.json",

    ]

    for filename in schemas:

        schema = NETWORK.load_json(
            BASE / filename
        )

        Draft202012Validator.check_schema(
            schema
        )


def test_requirement_traceability_complete():

    architecture = read_text(
        "docs/architecture/"
        "11-enterprise-network-governance.md"
    )

    requirements = set(
        re.findall(
            r"A07-R\d{2}\b",
            architecture,
        )
    )

    expected = {

        f"A07-R{number:02d}"

        for number in range(1, 17)
    }

    rows = load_csv(
        "docs/decisions/network-traceability.csv"
    )

    identifiers = [

        row["requirement_id"]

        for row in rows
    ]

    assert requirements == expected
    assert set(identifiers) == expected

    assert len(identifiers) == len(
        set(identifiers)
    )

    for row in rows:

        assert row["verification_method"]
        assert row["evidence_status"]

        for evidence in row[
            "evidence_path"
        ].split(";"):

            assert (
                ROOT / evidence.strip()
            ).is_file()


def test_risk_register_integrity():

    rows = load_csv(
        "docs/decisions/network-risk-register.csv"
    )

    identifiers = [

        row["risk_id"]

        for row in rows
    ]

    expected = {

        f"A07-RISK-{number:02d}"

        for number in range(1, 17)
    }

    assert set(identifiers) == expected

    assert len(identifiers) == len(
        set(identifiers)
    )

    for row in rows:

        assert row["risk"]

        assert row["severity"] in {

            "Low",
            "Medium",
            "High",
            "Critical",

        }

        assert row["mitigation"]
        assert row["verification_needed"]
        assert row["status"]


def test_eligible_fixture_matches_evaluator():

    actual = NETWORK.evaluate(
        **NETWORK.reference_inputs()
    )

    expected = NETWORK.load_json(
        BASE / "examples/eligible-decision.json"
    )

    assert actual == expected

    assert actual["outcome"] == "eligible"


def test_denied_fixture_matches_evaluator():

    documents = NETWORK.reference_inputs()

    documents["connectivity"]["flows"].append({

        "direction": "egress",
        "peer": "unapproved-service",
        "protocol": "TCP",
        "destinationPort": 443,

    })

    actual = NETWORK.evaluate(
        **documents
    )

    expected = NETWORK.load_json(
        BASE / "examples/denied-decision.json"
    )

    assert actual == expected

    assert actual["outcome"] == "denied"

    assert "FLOW_NOT_ALLOWED" in actual["reasons"]


def test_diagram_source_and_output():

    source = read_text(
        "docs/assets/diagrams/src/"
        "08-network-governance.dot"
    )

    rendered = read_text(
        "docs/assets/diagrams/svg/"
        "08-network-governance.svg"
    )

    assert "digraph NetworkGovernance" in source

    assert "Network Policy Evaluator" in source

    assert "Network Enforcement Engine" in source

    assert "Connectivity Verifier" in source

    assert "<svg" in rendered

    assert "NetworkGovernance" in rendered


def test_adr_index_updated():

    index = read_text(
        "docs/adr/README.md"
    )

    assert (
        "ADR-012-default-deny-connectivity.md"
        in index
    )

    assert (
        "ADR-013-network-enforcement-and-verification.md"
        in index
    )


def test_main_readme_updated():

    readme = read_text(
        "README.md"
    )

    assert (
        "11-enterprise-network-governance.md"
        in readme
    )

    assert (
        "HLD-006-network-platform.md"
        in readme
    )

    assert (
        "LLD-001-network-policy-evaluator.md"
        in readme
    )

    assert "evidence/A07.md" in readme


def test_evidence_boundaries():

    index = read_text(
        "evidence/A07.md"
    ).lower()

    report = read_text(
        "validation/reports/A07-validation.md"
    ).lower()

    assert "not production" in index

    assert "not production" in report

    assert "advisory" in index

    assert "advisory" in report


def test_decisions_do_not_grant_authorization():

    for filename in (

        "eligible-decision.json",
        "denied-decision.json",

    ):

        decision = NETWORK.load_json(
            BASE / "examples" / filename
        )

        assert (
            decision["evaluationKind"]
            == "advisory"
        )

        assert "authorized" not in decision

        assert "approved" not in decision

        assert "deployed" not in decision


def test_evidence_index_links_exist():

    evidence_path = ROOT / "evidence/A07.md"

    contents = evidence_path.read_text(
        encoding="utf-8"
    )

    links = re.findall(
        r"\]\(([^)]+)\)",
        contents,
    )

    assert links

    for link in links:

        if link.startswith(("https://", "http://", "#")):

            continue

        target = (
            evidence_path.parent / link
        ).resolve()

        assert target.is_file(), (
            f"Broken evidence link: {link}"
        )
