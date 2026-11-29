# ADR-011: Policy-Constrained Placement and Continuous Reconciliation

**Status:** Accepted for reference architecture
**Date:** 2026-11-26

## Context

Workload execution requirements extend beyond available
CPU and memory.

Different applications require different infrastructure
isolation, placement and lifecycle guarantees.

Runtime state may also diverge from approved deployment
intent because of infrastructure failure, manual changes
or unsuccessful reconciliation.

## Decision

Define abstract isolation classes independently of
individual runtime products.

Workload placement must respect authorized isolation,
environment and infrastructure constraints.

The platform must continuously compare observed state
with authorized desired state.

Runtime verification must remain separate from successful
deployment or reconciliation.

## Alternatives Considered

### Alternative 1: Unrestricted shared infrastructure

Maximizes utilization but does not establish appropriate
risk-based isolation boundaries.

Rejected.

### Alternative 2: Dedicated infrastructure for every workload

Provides stronger infrastructure separation but introduces
unnecessary cost and operational overhead for many workloads.

Rejected as the universal model.

### Alternative 3: Risk-based isolation and constrained placement

Allows shared or dedicated infrastructure depending on
application requirements and platform policy.

Selected.

## Positive Consequences

- Flexible infrastructure utilization.
- Explicit isolation intent.
- Reduced product coupling.
- Consistent drift detection.
- Better lifecycle accountability.

## Negative Consequences

- Placement constraints may reduce usable capacity.
- Dedicated infrastructure may increase cost.
- Reconciliation failures require operational handling.
- Incorrect desired state can propagate incorrect changes.

## Mitigations

- Govern desired-state changes.
- Validate placement constraints before deployment.
- Maintain infrastructure inventory and trusted labels.
- Rate-limit repeated remediation attempts.
- Verify actual runtime state independently.
- Protect stateful data during reconciliation.

## Verification

Static tests validate reference isolation class policy.

Actual scheduling, infrastructure separation, drift
correction and runtime verification require future
implementation evidence.