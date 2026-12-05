# ADR-012: Explicit Default-Deny Network Connectivity

**Status:** Accepted for reference architecture
**Milestone:** A07

## Context

Enterprise workloads require connectivity to
application dependencies and shared platform services.

Unrestricted network connectivity increases the
potential impact of a compromised workload.

Network topology alone is insufficient to determine
whether communication should be permitted.

## Decision Drivers

- Least privilege.
- Tenant isolation.
- Environment separation.
- Operational traceability.
- Dependency visibility.
- Reduced lateral movement.
- Technology independence.

## Alternatives Considered

### Alternative 1: Allow Connectivity by Default

Advantages:

- Simple application onboarding.
- Low initial policy administration overhead.

Disadvantages:

- Excessive implicit trust.
- Limited dependency governance.
- Increased lateral movement opportunities.
- Difficult security verification.

### Alternative 2: Network Segmentation Only

Advantages:

- Familiar infrastructure control model.
- Clear coarse-grained network boundaries.

Disadvantages:

- Insufficient application-level granularity.
- Limited dynamic workload identity.
- Potentially broad access within each segment.

### Alternative 3: Explicit Default-Deny Connectivity

Advantages:

- Reviewable dependency declarations.
- Smaller authorized connectivity surface.
- Improved policy traceability.
- Independent ingress and egress governance.

Disadvantages:

- Requires accurate dependency information.
- Adds policy lifecycle complexity.
- Incorrect policies can disrupt applications.
- Requires reliable enforcement mechanisms.

## Decision

Adopt explicit, default-deny application
connectivity as the reference architecture.

Application teams declare required flows.

The platform evaluates these flows against
applicable network policy.

Production enforcement requires independently
authorized and trusted configuration.

Unapproved connectivity must not be introduced
as an implicit fallback.

## Consequences

### Positive

- Explicit network dependency ownership.
- More controlled application communication.
- Improved isolation design.
- Reviewable network policy changes.

### Negative

- Additional onboarding requirements.
- Increased policy management responsibilities.
- Dependency discovery and troubleshooting overhead.

## Validation

Static reference tests verify exact allowlist
matching and denial of unapproved flows.

Production verification must demonstrate actual
allowed and prohibited network communication.

## Related

- ARC-011
- HLD-006
- ADR-004
- ADR-010
- ADR-013
