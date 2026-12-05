# A07 Network Governance Contracts

## Purpose

Provide versioned, machine-readable contracts and
an offline evaluator for application connectivity.

## Contracts

| Contract | Responsibility |
|---|---|
| connectivity.schema.json | Requested application connectivity |
| policy.schema.json | Supplied reference network policy |
| decision.schema.json | Advisory assessment outcome |

## Upstream Dependencies

The evaluator reuses:

- A03 application declaration.
- A05 promotion request.
- A06 runtime workload.
- A06 runtime policy.
- A06 runtime evaluator.

A07 does not independently establish promotion
authorization or committed infrastructure capacity.

## Reference Policy

The production reference policy permits:

| Direction | Peer | Protocol | Port | Required |
|---|---|---|---|---|
| Ingress | internal-gateway | TCP | 8080 | Yes |
| Egress | platform-dns | UDP | 53 | Yes |
| Egress | platform-dns | TCP | 53 | Yes |
| Egress | inventory-api | TCP | 443 | No |

All other requested flows are denied.

Peer identifiers represent logical destinations
and are not authenticated endpoint identities.

## Installation

From the repository root:

```bash
python -m pip install \
  -r contracts/onboarding/requirements-test.txt
```

## Execute Reference Assessment

```bash
python contracts/network/evaluate.py
```

The CLI defaults are illustrative reference inputs.

Explicit input paths can be supplied using
the documented command-line arguments.

## Generate Eligible Fixture

```bash
python contracts/network/evaluate.py \
  --output contracts/network/examples/eligible-decision.json
```

## Generate Denied Fixture

From the repository root:

```python
import sys

sys.path.insert(0, "contracts/network")

from evaluate import evaluate, reference_inputs, write_json

documents = reference_inputs()

documents["connectivity"]["flows"].append({
    "direction": "egress",
    "peer": "unapproved-service",
    "protocol": "TCP",
    "destinationPort": 443,
})

decision = evaluate(**documents)

write_json(
    "contracts/network/examples/denied-decision.json",
    decision,
)
```

## Decision Outcomes

- eligible: Selected supplied reference policy
  requirements are satisfied.
- denied: One or more requirements are violated.

An eligible outcome is not authorization.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | Eligible advisory assessment |
| 1 | Denied advisory assessment |
| 2 | Input or processing error |

Consumers must check the current execution result.
A pre-existing output file must not be interpreted
as a successful new assessment.

## Testing

```bash
python -m unittest discover \
  -s contracts/network \
  -p test_network.py \
  -v
```

## Security Boundary

This demonstrator does not provide:

- Actual network enforcement.
- Trusted endpoint resolution.
- Authenticated policy authority.
- Packet-level verification.
- Production network authorization.
- Certificate or transport verification.
- Kubernetes or other runtime connectivity checks.

The supplied policy is reference data.

A maliciously modified policy could permit
connectivity not intended by a real organization.

Trusted policy distribution and authenticated
approval are independent production requirements.
