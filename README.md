# Enterprise Platform Reference Architecture

**Architecture series:** A01–A08 complete
**Current engineering phase:** Implementation preparation
**Evidence scope:** Architecture and executable static verification

[Architecture Consolidation](docs/architecture/12-architecture-consolidation.md) |
[Implementation Acceptance](docs/decisions/implementation-acceptance.csv) |
[Architecture Evidence](evidence/A08.md)

A technology-neutral reference architecture for designing a secure,
operable and evolvable enterprise platform for microservices workloads.

This project explores how an enterprise platform can be designed around
long-lived capabilities rather than around individual infrastructure products.

The architecture is intended to evolve over a lifecycle of up to approximately
ten years.

Individual technologies may change during that period. The platform
capabilities, architectural boundaries and operating principles should remain
stable enough to allow those technologies to be replaced without redesigning
the entire platform.

---

## Project Objective

The scenario assumes that an organization is modernizing workloads from
traditional monolithic deployment models toward microservices.

The purpose of this project is not to design the applications themselves.

The focus is the platform required to onboard, deploy, secure, observe,
scale, recover and operate those workloads consistently.

The architecture therefore considers capabilities including:

- application onboarding
- source and delivery governance
- workload orchestration
- networking
- identity
- secrets management
- security guardrails
- observability
- reliability
- capacity management
- backup and recovery
- operations
- governance
- lifecycle management

---

## Architecture Philosophy

The primary design principle is:

> Define the capability before selecting the product.

For example, the architectural requirement may be:

> Desired application state must be stored in version control and continuously
> reconciled with the runtime environment.

Possible implementations could include Argo CD, Flux or another future
reconciliation technology.

The product may change.

The architectural requirement should survive the product change.

---

## Design Horizon

The architecture assumes a platform lifecycle of up to approximately ten years.

During that period:

- Kubernetes distributions may change
- CI/CD platforms may change
- GitOps controllers may change
- observability products may change
- security requirements may change
- cloud platforms may change
- organizational ownership may change

The architecture therefore distinguishes between:

1. long-lived platform capabilities
2. architectural contracts and boundaries
3. replaceable implementation components

---

## Architecture Domains

The current capability model contains the following major domains:

1. Application Onboarding
2. Source and Software Delivery
3. Runtime Platform
4. Networking
5. Storage
6. Identity and Secrets
7. Security
8. Observability
9. Reliability
10. Operations and Governance

---

## Repository Structure

```text
enterprise-platform-reference-architecture/
│
├── README.md
│
├── docs/
│   ├── architecture/
│   │   ├── 01-context.md
│   │   ├── 02-principles.md
│   │   ├── 03-capability-model.md
│   │   ├── 04-capability-catalog.md
│   │   ├── 05-platform-requirements.md
│   │   ├── 06-technology-evaluation.md
│   │   └── 07-application-onboarding-contract.md
│   │
│   ├── adr/
│   │   ├── README.md
│   │   ├── ADR-001-capability-before-product.md
│   │   ├── ADR-002-technology-selection.md
│   │   ├── ADR-003-declarative-onboarding-contract.md
│   │   ├── ADR-004-tenancy-and-isolation.md
│   │   └── ADR-005-onboarding-approval-and-lifecycle.md
│   │
│   ├── decisions/
│   │   ├── capability-traceability.csv
│   │   ├── technology-scorecard.csv
│   │   ├── risk-register.csv
│   │   ├── onboarding-traceability.csv
│   │   └── onboarding-risk-register.csv
│   │
│   ├── assets/diagrams/src/
│   │   └── 04-onboarding-workflow.dot
│   │
│   └── hld/
│       ├── HLD-001-enterprise-platform.md
│       └── HLD-002-application-onboarding.md
│
├── contracts/
│   ├── onboarding/
│   │   ├── README.md
│   │   ├── schema.json
│   │   ├── test_contract.py
│   │   └── requirements-test.txt
│   └── examples/
│       ├── valid-production.json
│       └── invalid-missing-ownership.json
│
├── validation/
│   ├── tests/
│   │   ├── test_a02.py
│   │   └── test_a03.py
│   └── reports/
│       ├── A02-validation.md
│       └── A03-validation.md
│
└── evidence/
    ├── A02.md
    └── A03.md
```

---

## Capability-Driven Technology Selection

The reference architecture defines platform capabilities and evaluation criteria independently of implementation technologies.

The objective is to demonstrate how enterprise platform decisions can be derived from requirements, mandatory constraints and operational trade-offs.

### Architecture Documentation

- [Platform Capability Model](docs/architecture/03-capability-model.md)
- [Capability Catalog](docs/architecture/04-capability-catalog.md)
- [Platform Requirements](docs/architecture/05-platform-requirements.md)
- [Technology Evaluation Framework](docs/architecture/06-technology-evaluation.md)
- [ADR-002: Technology Selection](docs/adr/ADR-002-technology-selection.md)

### Decision Evidence

- [Requirements Traceability](docs/decisions/capability-traceability.csv)
- [Candidate Scorecard](docs/decisions/technology-scorecard.csv)
- [Risk Register](docs/decisions/risk-register.csv)
- [Evidence Index](evidence/A02.md)

### Validation

From the repository root:

```bash
python3 validation/tests/test_a02.py
```

For Windows installations using the Python launcher:

```bash
py -3 validation/tests/test_a02.py
```

### Evidence Boundaries

The repository includes architecture documentation, an illustrative decision exercise and executable consistency checks.

It does not represent a completed production platform deployment or a verified vendor comparison.

The Architecture phase establishes design reasoning.

The Implementation phase will test actual technology configurations.

The Operations phase will validate failure response, recovery, lifecycle and platform behavior.

---

## A03: Application Onboarding Contract and Platform Consumption Model

A03 defines the boundary between application teams and the platform: an applicant submits a versioned **declaration**, independent policy and authorization gates decide eligibility, and a future provisioning implementation verifies results before handoff.

**Read in order:**

1. [ARC-007: Requirements and responsibility boundary](docs/architecture/07-application-onboarding-contract.md)
2. [HLD-002: Logical architecture](docs/hld/HLD-002-application-onboarding.md) and [Graphviz workflow source](docs/assets/diagrams/src/04-onboarding-workflow.dot)
3. [ADR-003: Declarative contract](docs/adr/ADR-003-declarative-onboarding-contract.md), [ADR-004: Isolation](docs/adr/ADR-004-tenancy-and-isolation.md), [ADR-005: Approval lifecycle](docs/adr/ADR-005-onboarding-approval-and-lifecycle.md)
4. [Contract field reference](contracts/onboarding/README.md), [JSON Schema](contracts/onboarding/schema.json), [valid example](contracts/examples/valid-production.json), [invalid example](contracts/examples/invalid-missing-ownership.json)
5. [Traceability](docs/decisions/onboarding-traceability.csv), [risks](docs/decisions/onboarding-risk-register.csv), [evidence index](evidence/A03.md) and [validation report](validation/reports/A03-validation.md)

### Static validation

```bash
python -m pip install -r contracts/onboarding/requirements-test.txt
python -m unittest discover -s contracts/onboarding -p 'test_contract.py' -v
python -m pytest validation/tests/test_a03.py validation/tests/test_a02.py -v
dot -Tsvg docs/assets/diagrams/src/04-onboarding-workflow.dot -o onboarding-workflow.svg
```

Passing tests do not certify authenticated approvals, tenant isolation, production readiness or RTO/RPO.

All runtime controls remain explicitly pending until tested.


---

## A04: Policy-Based Platform Consumption, Capacity Admission and Resource Governance

A04 extends A03's versioned application declaration into a **static advisory capacity assessment**. The evaluator calculates workload demand in exact CPU millicores and memory KiB and compares requested capacity against both team entitlement and environment headroom. An `eligible` result is **not** deployment authorization or a resource reservation.

**Read in order:**

1. [ARC-008 architecture specification](docs/architecture/08-platform-consumption-model.md)
2. [HLD-003 logical model](docs/hld/HLD-003-platform-consumption.md) and [editable Graphviz diagram](docs/assets/diagrams/src/05-consumption-admission.dot)
3. [ADR-006 admission and entitlements](docs/adr/ADR-006-capacity-admission.md) and [ADR-007 accounting and showback](docs/adr/ADR-007-consumption-accounting.md)
4. [Consumption contract guide](contracts/consumption/README.md), [snapshot schema](contracts/consumption/capacity-snapshot.schema.json), [decision schema](contracts/consumption/decision.schema.json), [evaluator](contracts/consumption/evaluate.py) and [test fixtures](contracts/consumption/examples/production-snapshot.json)
5. [Traceability](docs/decisions/consumption-traceability.csv), [risks](docs/decisions/consumption-risk-register.csv), [validation report](validation/reports/A04-validation.md) and [A04 evidence index](evidence/A04.md)

### A04 local static validation

```bash
python -m pip install -r contracts/onboarding/requirements-test.txt
python -m unittest discover -s contracts/consumption -p 'test_consumption.py' -v
python -m pytest validation/tests/test_a02.py validation/tests/test_a03.py validation/tests/test_a04.py -v
python contracts/consumption/evaluate.py --declaration contracts/examples/valid-production.json --snapshot contracts/consumption/examples/production-snapshot.json
dot -Tsvg docs/assets/diagrams/src/05-consumption-admission.dot -o docs/assets/diagrams/svg/05-consumption-admission.svg
```

The [A04 CI workflow](.github/workflows/a04-validation.yml) reruns A03 contract tests and A02/A03/A04 repository checks. Static success does not validate identity, capacity reservation races, Kubernetes admission, metering or financial showback.

---

## A05: Enterprise Software Delivery and Release Governance

A05 defines the architectural boundaries required to promote application release artifacts through development, staging and production.

The architecture distinguishes between:

1. Source revision and build execution identity.
2. Immutable release artifact identity.
3. Release evidence and trust verification.
4. Environment promotion eligibility.
5. Independent production authorization.
6. Governed desired-state deployment.
7. Runtime verification and audit.

### Architecture

- [ARC-009: Enterprise Software Delivery](docs/architecture/09-enterprise-software-delivery.md)
- [HLD-004: Software Delivery](docs/hld/HLD-004-software-delivery.md)
- [ADR-008: Immutable Release Artifact Identity](docs/adr/ADR-008-release-artifact-identity.md)
- [ADR-009: Promotion and Authorization](docs/adr/ADR-009-promotion-and-authorization.md)
- [A05 Architecture Diagram](docs/assets/diagrams/svg/06-release-promotion.svg)

### Contracts and validation

- [Release and Promotion Contracts](contracts/delivery/README.md)
- [Offline Promotion Evaluator](contracts/delivery/evaluate.py)
- [Contract Unit Tests](contracts/delivery/test_delivery.py)
- [GitHub Actions Workflow](.github/workflows/a05-validation.yml)

### Governance and evidence

- [Requirement Traceability](docs/decisions/delivery-traceability.csv)
- [Risk Register](docs/decisions/delivery-risk-register.csv)
- [Evidence Index](evidence/A05.md)
- [Validation Report](validation/reports/A05-validation.md)

### Evidence boundary

A05 implements selected offline contract and policy consistency checks.

It does not implement authenticated production approval, trusted software provenance verification, actual deployment reconciliation or runtime readiness verification.

A release assessed as eligible is not automatically authorized for production deployment.

---

## A06: Runtime Workload Governance and Orchestration

A06 defines an independent runtime governance boundary
between application onboarding, resource assessment,
software release governance and actual workload execution.

The design separates runtime policy eligibility,
authenticated deployment authorization, capacity
commitment, workload placement, reconciliation and
observed runtime verification.

### Architecture Documentation

1. [ARC-010: Runtime Workload Governance](docs/architecture/10-runtime-workload-governance.md)
2. [HLD-005: Governed Runtime Platform](docs/hld/HLD-005-runtime-platform.md)
3. [ADR-010: Independent Runtime Admission](docs/adr/ADR-010-runtime-admission.md)
4. [ADR-011: Placement and Reconciliation](docs/adr/ADR-011-placement-and-reconciliation.md)

### Logical Architecture

![Runtime Workload Governance](docs/assets/diagrams/svg/07-runtime-governance.svg)

[Editable Graphviz source](docs/assets/diagrams/src/07-runtime-governance.dot)

### Runtime Contracts

- [Contract Documentation](contracts/runtime/README.md)
- [Workload Schema](contracts/runtime/workload.schema.json)
- [Runtime Policy Schema](contracts/runtime/policy.schema.json)
- [Decision Schema](contracts/runtime/decision.schema.json)
- [Reference Evaluator](contracts/runtime/evaluate.py)
- [Production Workload](contracts/runtime/examples/production-workload.json)
- [Production Policy](contracts/runtime/examples/production-policy.json)
- [Eligible Decision](contracts/runtime/examples/eligible-decision.json)
- [Denied Decision](contracts/runtime/examples/denied-decision.json)

### Governance and Evidence

- [Runtime Requirements Traceability](docs/decisions/runtime-traceability.csv)
- [Runtime Risk Register](docs/decisions/runtime-risk-register.csv)
- [A06 Evidence Index](evidence/A06.md)
- [A06 Validation Report](validation/reports/A06-validation.md)

### Static Validation

```bash
python -m pip install \
  -r contracts/onboarding/requirements-test.txt

python -m unittest discover \
  -s contracts/runtime \
  -p 'test_runtime.py' \
  -v

python -m pytest validation/tests -v
```

### Evidence Boundary

A06 includes executable offline policy assessment.

An eligible outcome does not authorize production
deployment, establish committed capacity or verify
actual workload isolation.

The implementation phase must establish authenticated
runtime enforcement and infrastructure placement.

The operations phase must validate reconciliation,
failure handling, recovery and observed workload health.

---

## Enterprise Network Connectivity and Traffic Governance

Successful workload execution does not independently
establish authorized network connectivity.

A07 introduces a technology-neutral architecture for
governed application ingress, egress, service discovery,
tenant isolation and network policy verification.

The architecture separates connectivity intent,
policy assessment, authenticated authorization,
effective enforcement and runtime verification.

### Architecture Documentation

- [ARC-011: Enterprise Network Governance](docs/architecture/11-enterprise-network-governance.md)
- [HLD-006: Governed Network Platform](docs/hld/HLD-006-network-platform.md)
- [LLD-001: Network Policy Evaluator](docs/lld/LLD-001-network-policy-evaluator.md)
- [ADR-012: Explicit Default-Deny Connectivity](docs/adr/ADR-012-default-deny-connectivity.md)
- [ADR-013: Independent Network Enforcement and Verification](docs/adr/ADR-013-network-enforcement-and-verification.md)

### Network Architecture

![Network Governance](docs/assets/diagrams/svg/08-network-governance.svg)

[Editable Graphviz source](docs/assets/diagrams/src/08-network-governance.dot)

### Network Contracts

- [Network Contract Documentation](contracts/network/README.md)
- [Connectivity Schema](contracts/network/connectivity.schema.json)
- [Network Policy Schema](contracts/network/policy.schema.json)
- [Advisory Decision Schema](contracts/network/decision.schema.json)
- [Reference Evaluator](contracts/network/evaluate.py)

### Reference Examples

- [Production Connectivity](contracts/network/examples/production-connectivity.json)
- [Production Policy](contracts/network/examples/production-policy.json)
- [Eligible Advisory Decision](contracts/network/examples/eligible-decision.json)
- [Denied Advisory Decision](contracts/network/examples/denied-decision.json)

### Governance and Evidence

- [Network Requirements Traceability](docs/decisions/network-traceability.csv)
- [Network Risk Register](docs/decisions/network-risk-register.csv)
- [A07 Evidence Index](evidence/A07.md)
- [A07 Validation Report](validation/reports/A07-validation.md)

### Execute Reference Assessment

```bash
python -m pip install \
  -r contracts/onboarding/requirements-test.txt

python contracts/network/evaluate.py
```

### Static Validation

```bash
python -m unittest discover \
  -s contracts/network \
  -p test_network.py \
  -v

python -m pytest validation/tests -v
```

### Evidence Boundary

A07 establishes architecture-level network governance
and selected executable connectivity assessment rules.

The reference evaluator does not implement actual
network enforcement, trusted endpoint resolution,
authenticated authorization or transport security.

An eligible connectivity decision is not proof
of effective network isolation.

Production implementation and operational verification
remain separate engineering activities.

---

## Architecture Consolidation and Implementation Readiness

A08 concludes the Architecture series.

The milestone consolidates the enterprise platform architecture
and establishes implementation verification methods for the
original enterprise requirements.

### Architecture Milestones

| Milestone | Responsibility | Evidence |
|---|---|---|
| A01 | Architectural foundations | [Context](docs/architecture/01-context.md) |
| A02 | Platform capabilities | [Evidence](evidence/A02.md) |
| A03 | Application onboarding | [Evidence](evidence/A03.md) |
| A04 | Capacity governance | [Evidence](evidence/A04.md) |
| A05 | Software delivery | [Evidence](evidence/A05.md) |
| A06 | Runtime governance | [Evidence](evidence/A06.md) |
| A07 | Network governance | [Evidence](evidence/A07.md) |
| A08 | Architecture consolidation | [Evidence](evidence/A08.md) |

### Final Architecture Specifications

- [ARC-012: Architecture Consolidation](docs/architecture/12-architecture-consolidation.md)
- [HLD-007: Integrated Enterprise Platform](docs/hld/HLD-007-integrated-platform.md)
- [LLD-002: Architecture Replay](docs/lld/LLD-002-architecture-replay.md)
- [ADR-014: Evidence-Based Acceptance](docs/adr/ADR-014-evidence-based-acceptance.md)
- [ADR-015: Independent Production Readiness](docs/adr/ADR-015-independent-production-readiness.md)

### Architecture Replay

![Architecture Replay](docs/assets/diagrams/svg/09-readiness.svg)

[Editable Graphviz Source](docs/assets/diagrams/src/09-readiness.dot)

### Implementation Acceptance

The original enterprise requirements are mapped to
implementation verification exercises.

- [Original Enterprise Requirements](docs/architecture/05-platform-requirements.md)
- [Implementation Acceptance Matrix](docs/decisions/implementation-acceptance.csv)
- [Implementation Risk Register](docs/decisions/implementation-risk-register.csv)
- [Operational Acceptance Specification](docs/decisions/operational-acceptance.md)

### Executable Reference

- [Architecture Replay Contract](contracts/readiness/README.md)
- [Replay Report Schema](contracts/readiness/report.schema.json)
- [Reference Evaluator](contracts/readiness/evaluate.py)
- [Example Replay Report](contracts/readiness/examples/consistent-report.json)

Execute the architecture replay:

```bash
python contracts/readiness/evaluate.py
```

Execute repository validation:

```bash
python -m pytest validation/tests -v
```

### Validation Evidence

- [A08 Tests](validation/tests/test_a08.py)
- [A08 Validation Report](validation/reports/A08-validation.md)
- [A08 GitHub Actions Workflow](.github/workflows/a08-validation.yml)
- [A08 Evidence Index](evidence/A08.md)

### Engineering Evidence Boundary

This repository establishes a technology-neutral architecture
and selected executable reference assessments.

Production authorization, deployed controls, integration
verification, operational recovery and performance benchmarks
require implementation-specific evidence.

### Architecture Series Conclusion

The architecture publication series concludes with A08.

Subsequent engineering work will translate the established
architecture into working platform capabilities, infrastructure
automation, integration tests, operational exercises and
measurable implementation evidence.
