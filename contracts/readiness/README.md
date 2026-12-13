# Architecture Replay Contract

**Milestone:** A08

## Purpose

The architecture replay contract verifies the consistency of
the existing reference assessments.

It connects the following architecture domains:

- Application onboarding.
- Capacity assessment.
- Release promotion.
- Runtime workload assessment.
- Network connectivity assessment.

## Architecture Relationship

The evaluator reuses the existing orders-api reference
application and its committed production-labelled fixtures.

The environment label is illustrative.

No production infrastructure is accessed.

## Files

| File | Purpose |
|---|---|
| report.schema.json | Replay report contract |
| evaluate.py | Reference replay evaluator |
| examples/consistent-report.json | Expected successful report |

## Dependencies

Use the existing repository dependencies.

```bash
python -m pip install \
  -r contracts/onboarding/requirements-test.txt
```

## Execution

Run from the repository root.

```bash
python contracts/readiness/evaluate.py
```

## Expected Successful Result

```json
{
  "kind": "ArchitectureReplay/v1",
  "result": "consistent",
  "deploymentAuthorized": false,
  "errors": []
}
```

## Example Blocked Result

```json
{
  "kind": "ArchitectureReplay/v1",
  "result": "blocked",
  "deploymentAuthorized": false,
  "errors": [
    "network:ineligible",
    "network:changed"
  ]
}
```

## Error Categories

| Error | Meaning |
|---|---|
| missing | Expected decision absent from assessment collection |
| ineligible | Decision has an unsuccessful outcome |
| changed | Decision differs from recalculated reference |

Invalid source documents and inconsistent upstream references
may terminate execution before a report is produced.

## Validation

```bash
python -m pytest validation/tests/test_a08.py -v
```

## Evidence Boundary

A consistent replay demonstrates that the selected reference
decisions agree with the current executable examples.

The evaluator does not provide authenticated authorization,
deployment approval, infrastructure provisioning, runtime
enforcement or production readiness certification.
