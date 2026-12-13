# ADR-015 — Independent Production Readiness Assessment

**Status:** Accepted for reference architecture
**Milestone:** A08

## 1. Context

An application may build successfully, pass its static
validations and reach a running state while remaining
operationally unsuitable for production.

Examples include:

- Missing backup restoration evidence.
- Inadequate resource limits.
- Unverified tenant isolation.
- Missing incident ownership.
- Unsupported component versions.
- Unmeasured recovery duration.
- Incomplete application monitoring.
- Uncontrolled administrative access.

Production readiness therefore requires an explicit assessment.

## 2. Decision

Production acceptance is an independent governance decision.

The following activities must remain distinguishable:

1. Architecture review.
2. Contract validation.
3. Infrastructure provisioning.
4. Deployment execution.
5. Integration verification.
6. Operational verification.
7. Production authorization.

Successful completion of an earlier activity does not
automatically satisfy a later activity.

## 3. Production Readiness Domains

The production readiness assessment must consider:

- Business ownership.
- Security and identity.
- Infrastructure capacity.
- Application functionality.
- Release integrity.
- Runtime isolation.
- Network connectivity.
- Secrets management.
- Data protection.
- Observability.
- Recovery.
- Maintenance.
- Support.
- Cost.
- Compliance.

## 4. Decision Outcomes

| Outcome | Meaning |
|---|---|
| Pending | Required evidence remains incomplete |
| Blocked | A mandatory acceptance condition has failed |
| Eligible for review | Required review evidence is available |
| Approved | An authorized decision permits production use |
| Revoked | Previously granted authorization has been withdrawn |

The offline A08 evaluator cannot produce an approved
production decision.

## 5. Exceptions

Where organizational policy permits exceptions, an exception
must identify:

- Affected requirement.
- Business justification.
- Accountable approver.
- Affected environment.
- Compensating control.
- Expiration date.
- Remediation owner.

Exceptions must remain attributable and reviewable.

## 6. Alternatives Considered

### Automatic Approval Following Deployment

Rejected because deployment success does not establish
operational readiness.

### Manual Review Without Defined Evidence

Rejected because outcomes become inconsistent and difficult
to audit.

### Independent Evidence-Based Production Review

Selected because the required evidence and approval authority
can be independently verified.

## 7. Consequences

The implementation must collect operational evidence in
addition to deployment evidence.

Responsibility for production approval must be defined.

Changes affecting previously accepted assumptions may require
reassessment.

## 8. Related Documents

- [ARC-012](../architecture/12-architecture-consolidation.md)
- [ADR-014](ADR-014-evidence-based-acceptance.md)
- [Operational Acceptance](../decisions/operational-acceptance.md)
- [Implementation Risks](../decisions/implementation-risk-register.csv)
