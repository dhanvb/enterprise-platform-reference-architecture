import copy
import json
import runpy
import subprocess
import sys

from pathlib import Path

import pytest

from jsonschema import validate, ValidationError


ROOT = Path(__file__).resolve().parents[2]

BASE = ROOT / "contracts/readiness"

SCRIPT = BASE / "evaluate.py"

API = runpy.run_path(
    str(SCRIPT)
)

SCHEMA = json.loads(
    (
        BASE / "report.schema.json"
    ).read_text(
        encoding="utf-8"
    )
)


def test_reference():

    report = json.loads(
        subprocess.check_output(
            [
                sys.executable,
                str(SCRIPT),
            ]
        )
    )

    validate(
        report,
        SCHEMA,
    )

    assert report["result"] == "consistent"

    with pytest.raises(ValidationError):

        validate(
            dict(
                report,
                deploymentAuthorized=True,
            ),
            SCHEMA,
        )


@pytest.mark.parametrize(
    "stage",
    API["STAGES"],
)
def test_missing(stage):

    expected = API["replay"]()

    records = expected.copy()

    del records[stage]

    report = API["assess"](
        records,
        expected,
    )

    validate(
        report,
        SCHEMA,
    )

    assert report["errors"] == [
        stage + ":missing"
    ]


def test_denied():

    expected = API["replay"]()

    records = expected.copy()

    path = (
        BASE.parent
        / "network/examples/denied-decision.json"
    )

    records["network"] = json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )

    report = API["assess"](
        records,
        expected,
    )

    validate(
        report,
        SCHEMA,
    )

    assert (
        "network:ineligible"
        in report["errors"]
    )


def test_changed_release():

    expected = API["replay"]()

    records = copy.deepcopy(
        expected
    )

    records["delivery"]["artifactDigest"] = (
        "sha256:" + "b" * 64
    )

    report = API["assess"](
        records,
        expected,
    )

    assert report["errors"] == [
        "delivery:changed"
    ]

    with pytest.raises(ValueError):

        API["check_links"](
            records,
            API["load"]("network")["document_digest"],
        )


def test_coverage():

    import csv
    import re

    spec = (
        ROOT
        / "docs/architecture/05-platform-requirements.md"
    )

    pairs = re.findall(
        r"^### (REQ-[A-Z]\d+):[^\n]+\s+\*\*Priority:\*\* (Must|Should)",
        spec.read_text(
            encoding="utf-8"
        ),
        re.M,
    )

    path = (
        ROOT
        / "docs/decisions/implementation-acceptance.csv"
    )

    with path.open(
        encoding="utf-8-sig",
        newline="",
    ) as stream:

        rows = list(
            csv.DictReader(stream)
        )

    assert len(pairs) == 16

    assert sorted(pairs) == sorted(
        (
            r["id"],
            r["priority"],
        )
        for r in rows
    )

    for row in rows:

        assert all(
            row[k].strip()
            for k in (
                "owner",
                "exercise",
                "required_evidence",
            )
        )
