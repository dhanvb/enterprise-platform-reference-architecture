# Operational Acceptance Specification

**Milestone:** A08
**Status:** Proposed implementation acceptance baseline

## 1. Purpose

Define the operational measurements and verification evidence
required during platform implementation.

All numerical values identified as laboratory targets are
proposed engineering objectives.

They are not measured production results or contractual
service commitments.

## 2. Availability

ARC-005 establishes a reference availability design target
of 99.9% monthly availability for one representative shared
service.

Availability must be measured using an explicitly defined
service indicator.

For a request-based indicator:

Availability =
successful eligible requests / total eligible requests

For a time-based indicator:

Availability =
available observation time / total eligible observation time

The implementation must document:

- Measurement method.
- Observation window.
- Failure definition.
- Exclusion policy.
- Dependency assumptions.
- Data source.

A time-based target of 99.9% over 30 days permits approximately
43.2 minutes of unavailability.

A short laboratory exercise cannot establish monthly
production availability.

## 3. Performance

The implementation must collect:

- Requests per second.
- Successful request count.
- Error percentage.
- P50 latency.
- P95 latency.
- P99 latency.
- CPU utilization.
- Memory utilization.
- Network throughput.
- Storage latency where applicable.

Initial laboratory objectives for the reference application
are:

| Measurement | Proposed objective |
|---|---|
| Sustained load | 100 requests per second |
| Test duration | 15 minutes |
| P95 latency | At most 500 milliseconds |
| Request error ratio | Below 1% |
| Unexpected workload restarts | Zero |

The implementation must identify the request endpoint,
payload, concurrency, warm-up period, dataset, infrastructure
and load-generator location.

These objectives must be reassessed against the implemented
application and actual business requirements.

## 4. Recovery

Initial laboratory recovery objectives are:

| Capability | Proposed objective |
|---|---|
| Stateless application recovery | Within 5 minutes |
| Stateful service restoration | Within 30 minutes |
| Reference persistent data RPO | At most 15 minutes |
| Critical alert delivery | Within 5 minutes |

Recovery time must be measured from a documented disruption
or recovery declaration to verified service restoration.

Recovery point must be evaluated using known committed data
and the latest verified recovered record.

A restored workload must also pass functional and data
integrity verification.

## 5. Security Verification

Required exercises include:

- Unauthorized namespace access.
- Unauthorized privileged operation.
- Unauthorized artifact deployment.
- Prohibited cross-tenant communication.
- Unauthorized secret access.
- Revoked credential access.
- Unapproved production promotion.

The expected result is zero successful prohibited operations
within the defined test cases.

Each denial requires sufficient evidence to identify the
responsible control.

## 6. Resource Enforcement

Required exercises include:

- CPU quota exhaustion.
- Memory quota exhaustion.
- Storage entitlement enforcement.
- Resource limit behavior.
- Concurrent allocation.
- Capacity recalculation after inventory change.

The implementation must record both requested and observed
resource consumption.

## 7. Observability

The implementation must demonstrate:

- Application health visibility.
- Infrastructure health visibility.
- Workload resource visibility.
- Centralized log collection.
- Failure detection.
- Alert delivery.
- Alert recovery.
- Investigation using retained evidence.

Alert generation and alert delivery must be independently
verified.

## 8. Upgrade and Rollback

Each critical component requires:

- Supported version documentation.
- Dependency compatibility assessment.
- Pre-change validation.
- Backup or recovery preparation.
- Upgrade procedure.
- Post-change verification.
- Rollback decision criteria.
- Recovery procedure.

A successful upgrade exercise must record observed service
disruption and application functionality.

## 9. Cost Evaluation

Cost evidence must include:

| Category | Measurement |
|---|---|
| Compute | Monthly infrastructure cost |
| Storage | Allocated and consumed capacity |
| Network | Expected and measured transfer |
| Backup | Storage and restoration costs |
| Licensing | Applicable subscription costs |
| Support | Support agreement assumptions |
| Engineering | Estimated operational effort |

Cost comparisons must use equivalent workload assumptions.

## 10. Operational Ownership

Every critical platform capability must identify:

- Accountable owner.
- Support responsibilities.
- Escalation route.
- Incident procedure.
- Recovery procedure.
- Maintenance responsibilities.

An independent operator exercise should verify whether a
documented runbook can be followed without relying on
undocumented knowledge.

## 11. Evidence Record

Each implementation exercise should retain the following
information.

| Field | Required information |
|---|---|
| Exercise ID | Unique reference |
| Requirement ID | Original architecture requirement |
| Environment | Execution target |
| Revision | Source or configuration revision |
| Technology | Product and version |
| Preconditions | Required initial state |
| Action | Executed procedure |
| Expected | Acceptance criteria |
| Observed | Actual measured behavior |
| Result | Pass, fail, incomplete or blocked |
| Recovery | Restoration procedure and result |
| Limitations | Remaining uncertainty |
| Evidence | Logs, reports or measurements |

## 12. Acceptance Rules

A requirement remains incomplete when its expected evidence
has not been collected.

A failed mandatory acceptance exercise requires investigation,
remediation and reassessment.

Laboratory results must remain identifiable as laboratory
results.

Production measurements require an authorized production
environment and an appropriate observation window.
