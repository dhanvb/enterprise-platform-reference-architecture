# LLD-002 — Architecture Replay Evaluator

**Milestone:** A08
**Status:** Offline reference implementation

## 1. Purpose

Verify that the committed reference decisions remain consistent
with the current reference inputs and executable evaluators.

The evaluator reuses the existing architecture contracts.

## 2. Input Documents

| Domain | Input |
|---|---|
| Onboarding | contracts/examples/valid-production.json |
| Consumption | contracts/consumption/examples/production-snapshot.json |
| Delivery | contracts/delivery/examples/release.json |
| Promotion | contracts/delivery/examples/production-promotion.json |
| Runtime | contracts/runtime/examples/production-workload.json |
| Runtime policy | contracts/runtime/examples/production-policy.json |
| Network | contracts/network/examples/production-connectivity.json |
| Network policy | contracts/network/examples/production-policy.json |

## 3. Reference Decisions

The following committed documents are compared with
independently recalculated decisions.

- contracts/consumption/examples/eligible-decision.json
- contracts/delivery/examples/eligible-decision.json
- contracts/runtime/examples/eligible-decision.json
- contracts/network/examples/eligible-decision.json

## 4. Execution Sequence

1. Load the existing network evaluator.
2. Resolve the reference input paths.
3. Recalculate capacity eligibility.
4. Recalculate delivery eligibility.
5. Recalculate runtime eligibility.
6. Recalculate network eligibility.
7. Verify selected cross-domain references.
8. Compare recalculated and committed decisions.
9. Produce a replay report.
10. Return an execution exit code.

## 5. Cross-Domain Relationships

The evaluator checks the following relationships.

| Relationship | Verification |
|---|---|
| Onboarding declaration | Capacity, delivery, runtime and network declaration digests agree |
| Artifact identity | Delivery and runtime artifact digests agree |
| Configuration | Delivery and runtime revisions agree |
| Release identity | Delivery and runtime release identifiers agree |
| Promotion | Runtime and network promotion digests agree |
| Workload | Runtime and network workload digests agree |
| Runtime decision | Recalculated runtime decision digest matches network reference |

The evaluator reuses the existing runtime document digest
convention.

The digest convention is a deterministic reference mechanism.

It is not a digital signature or trusted attestation mechanism.

## 6. Result Contract

The evaluator returns an ArchitectureReplay/v1 document.

| Field | Type | Meaning |
|---|---|---|
| kind | String | Report identifier |
| result | String | consistent or blocked |
| deploymentAuthorized | Boolean | Always false |
| errors | Array | Identified decision inconsistencies |

## 7. Decision Rules

A consistent result requires:

- All four expected decision records.
- An eligible assessment in every reference domain.
- Equality between committed and recalculated decisions.
- Consistent selected cross-domain references.

A blocked result is returned when a supplied decision is:

- Missing from the assessment collection.
- Ineligible.
- Different from the recalculated decision.

## 8. Execution Errors

Malformed input documents, unreadable files, invalid schemas
and inconsistent recalculated upstream references cause
execution failure.

Such failures may terminate execution before a report is
produced.

The caller must treat unsuccessful execution as a failed
validation.

## 9. Exit Codes

| Exit code | Meaning |
|---|---|
| 0 | Reference replay consistent |
| Non-zero | Blocked assessment or execution failure |

## 10. Validation Scenarios

- Consistent reference decisions.
- Missing consumption decision.
- Missing delivery decision.
- Missing runtime decision.
- Missing network decision.
- Denied network decision.
- Modified delivery artifact digest.
- Invalid production authorization claim.
- Original requirement coverage.

## 11. Security Boundary

The evaluator does not establish:

- Authenticated identity.
- Trusted approval.
- Cryptographic provenance.
- Infrastructure availability.
- Capacity reservation.
- Runtime deployment.
- Network enforcement.
- Operational readiness.
- Production authorization.

A contributor capable of modifying the reference inputs,
evaluators and expected fixtures may modify all three together.

Independent review and protected execution environments remain
implementation responsibilities.

## 12. Related Files

- [Report Schema](../../contracts/readiness/report.schema.json)
- [Python Evaluator](../../contracts/readiness/evaluate.py)
- [Validation Tests](../../validation/tests/test_a08.py)
- [A08 Evidence](../../evidence/A08.md)
