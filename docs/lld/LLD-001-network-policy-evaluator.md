# LLD-001: Offline Network Policy Evaluator

**Milestone:** A07
**Status:** Reference Implementation Design
**Related:** ARC-011, HLD-006

## 1. Scope

Define the executable reference evaluator for
application network connectivity.

The evaluator is deterministic and offline.

It produces advisory policy assessments only.

## 2. Runtime Dependencies

- Python 3.11.
- JSON Schema Draft 2020-12.
- jsonschema.
- Existing A06 runtime evaluator.
- Python standard library.

## 3. Input Interfaces

| Input | Contract |
|---|---|
| Application declaration | A03 onboarding schema |
| Promotion request | A05 promotion request schema |
| Runtime workload | A06 workload schema |
| Runtime policy | A06 runtime policy schema |
| Connectivity request | A07 connectivity schema |
| Network policy | A07 policy schema |

## 4. Output Interface

NetworkDecision contains:

- API version.
- Decision kind.
- Advisory evaluation type.
- Application and workload scope.
- Policy version.
- Input document digests.
- Runtime advisory outcome.
- Network advisory outcome.
- Machine-readable denial reasons.

## 5. Evaluation Algorithm

1. Validate the connectivity request.
2. Validate the network policy.
3. Recompute the A06 runtime assessment.
4. Derive expected scope from upstream declarations.
5. Compare request scope with expected scope.
6. Compare policy scope with expected scope.
7. Verify onboarding document digest.
8. Verify runtime workload digest.
9. Verify network policy version.
10. Check requested exposure.
11. Check ingress protocol and destination port.
12. Normalize requested flows into exact tuples.
13. Normalize approved policy rules into exact tuples.
14. Reject duplicate policy flow definitions.
15. Deny any requested flow absent from the allowlist.
16. Deny omission of required policy flows.
17. Deny a non-eligible runtime assessment.
18. Generate deterministic decision.
19. Validate the decision schema.
20. Return the result.

## 6. Flow Representation

A flow is represented as:

(direction, peer, protocol, destinationPort)

Matching is exact and case-sensitive.

No wildcard matching, CIDR matching, DNS resolution
or application protocol inspection is implemented.

For ingress, destinationPort identifies the
application listener.

For egress, destinationPort identifies the
requested remote dependency listener.

## 7. Decision Codes

| Code | Meaning |
|---|---|
| REQUEST_SCOPE_MISMATCH | Request scope differs from expected scope |
| POLICY_SCOPE_MISMATCH | Policy scope differs from expected scope |
| ONBOARDING_DIGEST_MISMATCH | Onboarding document binding failed |
| WORKLOAD_DIGEST_MISMATCH | Runtime workload binding failed |
| POLICY_VERSION_MISMATCH | Request references another policy version |
| EXPOSURE_MISMATCH | Exposure differs from onboarding declaration |
| PUBLIC_EXPOSURE_UNSUPPORTED | Public exposure is outside v1 scope |
| INGRESS_LISTENER_MISMATCH | Ingress protocol or port is inconsistent |
| DUPLICATE_POLICY_FLOW | Policy contains repeated flow definitions |
| FLOW_NOT_ALLOWED | Requested flow is not explicitly allowed |
| REQUIRED_FLOW_MISSING | A required policy flow is absent |
| RUNTIME_NOT_ELIGIBLE | A06 runtime assessment is denied |

Reasons are deduplicated and sorted.

## 8. Command-Line Interface

Exit codes:

- 0: Valid eligible advisory assessment.
- 1: Valid denied advisory assessment.
- 2: Input, schema or file processing error.

Invalid input does not produce a new valid
NetworkDecision.

## 9. Input Integrity

Document hashes use the existing A06 reference
JSON serialization and SHA-256 digest function.

This is a reference consistency mechanism.

It is not a digital signature, an authentication
protocol or a standardized cross-language
canonicalization guarantee.

## 10. Determinism

Identical input documents must produce identical
decision documents.

Evaluation does not depend on:

- Current time.
- Random values.
- External APIs.
- Kubernetes access.
- DNS queries.
- Network availability.

## 11. Known Limitations

The evaluator assumes supplied policies and
documents are available for assessment.

It does not establish their authenticity.

It does not verify endpoint identities,
actual packet forwarding or transport security.

It does not evaluate A04 capacity commitment or
authenticate A05 promotion authorization.

It is not production network admission software.

## 12. Testing Strategy

- Positive reference case.
- Schema rejection.
- Cross-document scope mismatch.
- Digest mismatch.
- Exposure mismatch.
- Unapproved ingress.
- Unapproved egress.
- Missing mandatory dependencies.
- Duplicate policy flow definitions.
- Denied upstream runtime assessment.
- Deterministic output.
- Generated fixture consistency.
