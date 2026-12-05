# ADR-013: Separate Network Intent, Enforcement and Verification

**Status:** Accepted for reference architecture
**Milestone:** A07

## Context

A valid connectivity declaration does not prove
that network traffic is effectively restricted.

A generated network policy may fail because of:

- Unsupported enforcement features.
- Incorrect endpoint mappings.
- Overlapping policy rules.
- Configuration propagation failures.
- Unauthorized administrative changes.
- Alternative network paths.
- Enforcement component failure.

## Decision Drivers

- Defense in depth.
- Auditability.
- Failure detection.
- Safe network configuration changes.
- Implementation independence.

## Alternatives Considered

### Alternative 1: Trust Declared Configuration

Treat successful policy submission as evidence
that connectivity requirements are enforced.

This approach provides insufficient assurance
about effective network behavior.

### Alternative 2: Verify Connectivity Without Governance

Use network probes to discover reachable services
without maintaining authoritative connectivity intent.

This approach provides observations but does not
establish whether observed traffic is authorized.

### Alternative 3: Independent Governance and Verification

Maintain separate responsibilities for:

- Connectivity intent.
- Policy assessment.
- Authenticated authorization.
- Enforcement configuration.
- Effective network verification.
- Continuous reconciliation.

This provides stronger evidence but increases
operational and implementation complexity.

## Decision

Adopt Alternative 3.

An eligible policy assessment must not be treated
as production authorization.

Successful configuration application must not be
treated as proof of effective network isolation.

Production verification must test both expected
reachability and prohibited reachability.

## Consequences

### Positive

- Explicit security assurance boundaries.
- Improved detection of enforcement failures.
- Better policy drift investigation.
- Clearer audit and operational evidence.

### Negative

- Additional verification infrastructure.
- Greater endpoint inventory requirements.
- Increased operational troubleshooting complexity.

## Implementation Requirements

The production design must establish:

- Trusted endpoint resolution.
- Authenticated policy authorization.
- Restricted enforcement administration.
- Effective default-deny controls.
- Transport and workload identity protection.
- Verification across relevant network paths.
- Reconciliation and revocation behavior.

## Reference Implementation Boundary

A07 implements an offline advisory policy evaluator.

No live network enforcement or connectivity
verification is claimed.

## Related

- ARC-011
- HLD-006
- ADR-011
- ADR-012
