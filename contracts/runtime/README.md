# Runtime Workload Governance Contracts

## Purpose

These contracts demonstrate technology-neutral runtime
policy assessment for the Enterprise Platform Reference
Architecture.

They extend the existing application onboarding and
release governance contracts.

## Contract Inventory

| Contract | Schema |
|---|---|
| RuntimeWorkload | workload.schema.json |
| RuntimePolicy | policy.schema.json |
| RuntimeDecision | decision.schema.json |

## Upstream Dependencies

- A03 ApplicationOnboarding.
- A05 PromotionRequest.

The evaluator does not treat a promotion request or any
advisory decision as authenticated authorization.

A04 capacity commitment remains an independent future
integration requirement.

## Evaluation

The evaluator performs:

1. JSON Schema validation.
2. Application identity and ownership binding.
3. Application declaration revision and digest binding.
4. Release artifact and configuration identity binding.
5. Runtime policy version and environment validation.
6. Replica and per-replica resource checks.
7. Workload identity naming checks.
8. Isolation class checks.
9. Runtime security metadata checks.
10. Health declaration consistency checks.
11. Decision schema validation.

## Resource Representation

CPU is represented using integer millicores.

Memory is represented using integer KiB.

Resource declarations must match the approved application
resource shape in this reference demonstrator.

Replica count may be reduced but must not exceed the
application declaration or runtime policy ceiling.

The quantity parser supports decimal CPU cores,
millicores and binary memory units Ki, Mi, Gi and Ti.

Unsupported or inexact resource quantities fail evaluation.

## Decision Semantics

| Outcome | Meaning |
|---|---|
| eligible | Selected reference policy requirements satisfied |
| denied | One or more policy requirements violated |

Invalid input or evaluator failure produces an error
rather than an advisory decision.

## Exit Codes

- 0: Eligible.
- 1: Denied.
- 2: Evaluation error.

## Execute Evaluation

From the repository root:

```bash
python contracts/runtime/evaluate.py \
  --declaration contracts/examples/valid-production.json \
  --promotion contracts/delivery/examples/production-promotion.json \
  --workload contracts/runtime/examples/production-workload.json \
  --policy contracts/runtime/examples/production-policy.json
```

## Execute Tests

```bash
python -m unittest discover \
  -s contracts/runtime \
  -p 'test_runtime.py' \
  -v
```

## Digest Semantics

Input documents are serialized with sorted keys, compact
JSON separators and UTF-8 encoding before SHA-256 hashing.

This is a reference demonstration convention compatible
with the existing example declaration.

It is not a standardized cross-language canonicalization
or digital signing protocol.

## Trust Boundary

The offline evaluator accepts local JSON files.

Local policy and workload files are not trusted production
records merely because they pass schema validation.

A production implementation must independently resolve
trusted policy, identity, application and release records.

The evaluator does not verify the authenticity of any
supplied document.

## Known Limitations

The normalized contract models one application component.

It does not account for init containers, sidecars, runtime
overhead, storage allocation or multi-component scheduling.

It does not inspect actual container images, operating
system identities, runtime capabilities or filesystem
mounts.

It does not enforce runtime admission, reserve capacity,
schedule workloads or configure network isolation.

It does not implement policy exception authorization.

It does not query application health endpoints.

Successful evaluation is not production deployment
authorization or production readiness certification.

## Related Evidence

- [ARC-010](../../docs/architecture/10-runtime-workload-governance.md)
- [HLD-005](../../docs/hld/HLD-005-runtime-platform.md)
- [A06 Evidence](../../evidence/A06.md)
```