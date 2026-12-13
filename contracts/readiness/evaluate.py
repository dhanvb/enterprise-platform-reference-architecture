import json
import runpy
from pathlib import Path

BASE = Path(__file__).resolve().parent
C = BASE.parent

STAGES = (
    "consumption",
    "delivery",
    "runtime",
    "network",
)


def load(stage):
    """Load a repository evaluator in an isolated namespace."""

    return runpy.run_path(
        str(C / stage / "evaluate.py")
    )


def replay():
    """Recalculate existing reference decisions."""

    net = load("network")

    read = net["load_json"]

    inputs = net["reference_inputs"]()

    d = inputs["declaration"]

    p = inputs["promotion"]

    snapshot = read(
        C / "consumption/examples/production-snapshot.json"
    )

    release = read(
        C / "delivery/examples/release.json"
    )

    results = {
        "consumption": load("consumption")["evaluate"](
            d,
            snapshot,
        ),
        "delivery": load("delivery")["evaluate"](
            release,
            p,
            d,
        ),
        "runtime": net["RUNTIME"].evaluate(
            d,
            p,
            inputs["workload"],
            inputs["runtime_policy"],
        ),
        "network": net["evaluate"](
            **inputs
        ),
    }

    check_links(
        results,
        net["document_digest"],
    )

    return results


def check_links(results, digest):
    """Verify selected cross-domain references."""

    c, d, r, n = (
        results[s]
        for s in STAGES
    )

    links = n["inputDigests"]

    if not (
        c["requestSha256"]
        == d["onboardingSha256"]
        == r["onboardingSha256"]
        == links["declaration"]

        and d["artifactDigest"]
        == r["artifactDigest"]

        and d["configurationRevision"]
        == r["configurationRevision"]

        and d["releaseId"]
        == r["releaseId"]

        and r["promotionSha256"]
        == links["promotion"]

        and r["workloadSha256"]
        == links["workload"]

        and digest(r)
        == links["runtimeDecision"]
    ):
        raise ValueError(
            "Inconsistent upstream references"
        )


def assess(records, expected):
    """Compare committed decisions with recalculated results."""

    errors = []

    for stage in STAGES:

        item = records.get(stage)

        if not isinstance(item, dict):

            errors.append(
                stage + ":missing"
            )

            continue

        key = (
            "status"
            if stage == "consumption"
            else "outcome"
        )

        if item.get(key) != "eligible":

            errors.append(
                stage + ":ineligible"
            )

        if item != expected[stage]:

            errors.append(
                stage + ":changed"
            )

    return {
        "kind": "ArchitectureReplay/v1",
        "result": (
            "blocked"
            if errors
            else "consistent"
        ),
        "deploymentAuthorized": False,
        "errors": errors,
    }


def main():
    """Execute the offline architecture replay."""

    records = {
        s: json.loads(
            (
                C / s / "examples/eligible-decision.json"
            ).read_text(
                encoding="utf-8"
            )
        )
        for s in STAGES
    }

    report = assess(
        records,
        replay(),
    )

    print(
        json.dumps(
            report,
            indent=2,
        )
    )

    return int(
        bool(report["errors"])
    )


if __name__ == "__main__":

    raise SystemExit(
        main()
    )
