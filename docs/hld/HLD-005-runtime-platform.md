# HLD-005: Governed Runtime Platform

**Status:** Proposed logical design
**Architecture:** [ARC-010](../architecture/10-runtime-workload-governance.md)

## 1. Design Objective

Provide an independent runtime control boundary between
authorized desired application state and actual workload
execution.

The platform must preserve application ownership, artifact
identity, environment boundaries and resource constraints
throughout the workload lifecycle.

## 2. Logical Components

| Component | Responsibility |
|---|---|
| Application Registry | Resolve approved application declarations and ownership |
| Release Registry | Resolve immutable artifact and configuration identity |
| Capacity Authority | Verify committed capacity and applicable entitlements |
| Deployment Authority | Verify authenticated and authorized deployment intent |
| Policy Registry | Maintain versioned runtime policies |
| Admission Evaluator | Assess workload compliance with mandatory policy |
| Placement Engine | Select infrastructure satisfying placement requirements |
| Runtime Controller | Manage workload creation, updates and termination |
| Reconciliation Engine | Compare desired and observed state |
| Runtime Verifier | Assess observed artifact, placement and health |
| Audit Service | Retain attributable decisions and lifecycle outcomes |

## 3. Trust Boundaries

Application-controlled inputs are untrusted.

Application, release and policy records used by actual
runtime enforcement must be resolved from independently
controlled sources.

A policy file supplied by an applicant cannot establish
production runtime policy.

Only authorized deployment controllers may perform
governed production changes.

Runtime workloads must not inherit platform administration
permissions.

## 4. Logical Control Flow

1. The deployment authority resolves authorized desired state.
2. Application ownership and environment are resolved.
3. Release and configuration identities are verified.
4. The capacity authority verifies an applicable commitment.
5. Mandatory runtime policies are evaluated.
6. Denied workloads are rejected and recorded.
7. Authorized and compliant workloads enter placement.
8. Placement constraints are evaluated against infrastructure.
9. The runtime controller creates or updates the workload.
10. The runtime verifier inspects actual execution state.
11. The reconciliation engine continuously evaluates drift.

See the [Graphviz source](../assets/diagrams/src/07-runtime-governance.dot)
and [rendered diagram](../assets/diagrams/svg/07-runtime-governance.svg).

## 5. Runtime Contracts

| Contract | Purpose |
|---|---|
| RuntimeWorkload | Proposed workload execution characteristics |
| RuntimePolicy | Versioned reference policy constraints |
| RuntimeDecision | Advisory policy evaluation outcome |
| ApplicationOnboarding | Application identity and declared boundaries |
| PromotionRequest | Intended artifact and configuration identity |

A06 consumes the existing A03 application declaration and
A05 promotion request.

It does not consume their advisory decisions as proof of
production authorization.

## 6. Admission Policy

The reference policy evaluates:

- Application and owner identity.
- Environment and declaration revision.
- Artifact and configuration identity.
- Application declaration digest.
- Replica count.
- Per-replica resource boundaries.
- Workload identity naming.
- Isolation class.
- Privileged execution.
- Root execution.
- Host resource access.
- Root filesystem write access.
- Health verification declaration.

The reference profile intentionally denies privileged
workloads and host namespace access.

Alternative workload profiles require separately governed
policies.

## 7. Placement Model

Placement decisions are based on:

- Environment eligibility.
- Isolation class.
- Available infrastructure.
- Capacity commitments.
- Workload topology requirements.
- Hardware and data locality requirements.

Actual node selection is not implemented by the A06
demonstrator.

If no eligible infrastructure is available, the workload
must remain unscheduled rather than bypass its isolation
or placement constraints.

## 8. Reconciliation Model

Authorized desired state is the source of deployment intent.

Observed runtime state represents actual execution.

| Condition | Expected Behavior |
|---|---|
| Missing workload | Recreate when authorized |
| Unauthorized configuration drift | Reconcile or quarantine according to policy |
| Artifact mismatch | Report failure and investigate |
| Insufficient placement capacity | Remain pending and alert |
| Health verification failure | Mark degraded and escalate |
| Repeated reconciliation failure | Rate-limit and escalate |
| Application retired | Remove resources according to retention policy |

Automatic reconciliation must not delete persistent
application data without authorized lifecycle controls.

## 9. Exceptions

Exceptions require an independent authority and must bind:

- Application identity.
- Environment.
- Policy requirement.
- Requested scope.
- Accountable approver.
- Expiration.
- Compensating controls.

The offline demonstrator does not implement exception
authorization. It denies workloads that violate its
configured reference rules.

## 10. Candidate Implementation Mapping

| Capability | Candidate mechanism |
|---|---|
| Runtime orchestration | Kubernetes or equivalent orchestrator |
| Runtime admission | Native validation or external policy engine |
| Resource enforcement | Runtime requests, limits and quotas |
| Placement | Scheduler constraints and dedicated infrastructure |
| Isolation | Runtime security, network policies and infrastructure separation |
| Reconciliation | GitOps or equivalent desired-state controller |
| Runtime verification | Runtime APIs and health observations |

These mappings are illustrative and do not represent
approved product selections.

## 11. Verification Strategy

Static verification:

- JSON Schema validation.
- Cross-contract identity binding.
- Deterministic policy decisions.
- Negative policy tests.
- Requirements traceability.
- Diagram rendering.

Future implementation verification:

- Authenticated admission enforcement.
- Privilege escalation prevention.
- Actual resource enforcement.
- Concurrent capacity commitment.
- Placement constraint enforcement.
- Cross-tenant isolation.
- Reconciliation failure handling.
- Observed runtime identity and health checks.

## 12. Limitations

The A06 evaluator processes normalized workload metadata.

It does not inspect Kubernetes manifests or other
orchestrator-native objects.

Applicant-controlled security flags are claims, not
independent proof of security.

Production implementation must derive the evaluated
properties from trusted desired state and enforce them
against the actual execution request.

The design is not production certification.