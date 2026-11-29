"""A06 architecture evidence and repository validation."""

import csv
import importlib.util
import json
import re

from pathlib import Path

from jsonschema import Draft202012Validator


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "contracts/runtime"

SPEC = importlib.util.spec_from_file_location(
    "a06_repository_runtime_evaluator",
    BASE / "evaluate.py",
)

RUNTIME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNTIME)


REQUIRED_FILES = [
    "docs/architecture/10-runtime-workload-governance.md",
    "docs/hld/HLD-005-runtime-platform.md",
    "docs/adr/ADR-010-runtime-admission.md",
    "docs/adr/ADR-011-placement-and-reconciliation.md",
    "docs/assets/diagrams/src/07-runtime-governance.dot",
    "docs/assets/diagrams/svg/07-runtime-governance.svg",
    "docs/decisions/runtime-traceability.csv",
    "docs/decisions/runtime-risk-register.csv",
    "contracts/runtime/README.md",
    "contracts/runtime/workload.schema.json",
    "contracts/runtime/policy.schema.json",
    "contracts/runtime/decision.schema.json",
    "contracts/runtime/evaluate.py",
    "contracts/runtime/test_runtime.py",
    "contracts/runtime/examples/production-workload.json",
    "contracts/runtime/examples/production-policy.json",
    "contracts/runtime/examples/eligible-decision.json",
    "contracts/runtime/examples/denied-decision.json",
    "validation/reports/A06-validation.md",
    "evidence/A06.md",
    ".github/workflows/a06-validation.yml",
]


def load_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8")
    )


def load_csv(path):
    with Path(path).open(
        encoding="utf-8",
        newline="",
    ) as handle:
        return list(csv.DictReader(handle))


def reference_inputs():
    return (
        load_json(
            ROOT / "contracts/examples/valid-production.json"
        ),
        load_json(
            ROOT
            / "contracts/delivery/examples/production-promotion.json"
        ),
        load_json(
            BASE / "examples/production-workload.json"
        ),
        load_json(
            BASE / "examples/production-policy.json"
        ),
    )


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
    for filename in (
        "workload.schema.json",
        "policy.schema.json",
        "decision.schema.json",
    ):
        schema = load_json(BASE / filename)

        Draft202012Validator.check_schema(schema)


def test_requirement_traceability_complete():
    architecture = (
        ROOT
        / "docs/architecture/10-runtime-workload-governance.md"
    ).read_text(encoding="utf-8")

    requirements = set(
        re.findall(
            r"A06-R\d{2}\b",
            architecture,
        )
    )

    expected = {
        f"A06-R{number:02d}"
        for number in range(1, 17)
    }

    rows = load_csv(
        ROOT / "docs/decisions/runtime-traceability.csv"
    )

    identifiers = [
        row["requirement_id"]
        for row in rows
    ]

    assert requirements == expected
    assert set(identifiers) == expected
    assert len(identifiers) == len(set(identifiers))

    for row in rows:
        assert row["verification_method"]
        assert row["evidence_status"]

        for evidence in row["evidence_path"].split(";"):
            assert (ROOT / evidence.strip()).is_file()


def test_risk_register_integrity():
    rows = load_csv(
        ROOT / "docs/decisions/runtime-risk-register.csv"
    )

    identifiers = [
        row["risk_id"]
        for row in rows
    ]

    expected = {
        f"A06-RISK-{number:02d}"
        for number in range(1, 17)
    }

    assert set(identifiers) == expected
    assert len(identifiers) == len(set(identifiers))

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
    declaration, promotion, workload, policy = (
        reference_inputs()
    )

    actual = RUNTIME.evaluate(
        declaration,
        promotion,
        workload,
        policy,
    )

    expected = load_json(
        BASE / "examples/eligible-decision.json"
    )

    assert actual == expected
    assert actual["outcome"] == "eligible"


def test_denied_fixture_matches_evaluator():
    declaration, promotion, workload, policy = (
        reference_inputs()
    )

    workload["security"]["privileged"] = True

    actual = RUNTIME.evaluate(
        declaration,
        promotion,
        workload,
        policy,
    )

    expected = load_json(
        BASE / "examples/denied-decision.json"
    )

    assert actual == expected
    assert actual["outcome"] == "denied"

    assert (
        "PRIVILEGED_EXECUTION_FORBIDDEN"
        in actual["reasons"]
    )


def test_diagram_source_and_output():
    source = (
        ROOT / "docs/assets/diagrams/src/07-runtime-governance.dot"
    ).read_text(encoding="utf-8")

    rendered = (
        ROOT / "docs/assets/diagrams/svg/07-runtime-governance.svg"
    ).read_text(encoding="utf-8")

    assert "digraph RuntimeGovernance" in source
    assert "Runtime Admission" in source
    assert "Reconciliation Engine" in source
    assert "<svg" in rendered
    assert "RuntimeGovernance" in rendered


def test_adr_index_updated():
    index = (
        ROOT / "docs/adr/README.md"
    ).read_text(encoding="utf-8")

    assert "ADR-010-runtime-admission.md" in index
    assert "ADR-011-placement-and-reconciliation.md" in index


def test_main_readme_updated():
    readme = (
        ROOT / "README.md"
    ).read_text(encoding="utf-8")

    assert "10-runtime-workload-governance.md" in readme
    assert "HLD-005-runtime-platform.md" in readme
    assert "evidence/A06.md" in readme


def test_evidence_boundaries():
    index = (
        ROOT / "evidence/A06.md"
    ).read_text(encoding="utf-8").lower()

    report = (
        ROOT / "validation/reports/A06-validation.md"
    ).read_text(encoding="utf-8").lower()

    assert "not production" in index
    assert "not production" in report
    assert "runtime" in index
    assert "advisory" in report


def test_no_production_authorization_in_decisions():
    for name in (
        "eligible-decision.json",
        "denied-decision.json",
    ):
        decision = load_json(
            BASE / "examples" / name
        )

        assert decision["evaluationKind"] == "advisory"
        assert "authorized" not in decision
        assert "approved" not in decision