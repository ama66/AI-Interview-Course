# Chapter 06: Mask card data, route to the cheapest safe model, and price each repair

**Goal:** Mask card data, route to the cheapest safe model, and price each repair.

*Covers:* The model gateway (Prep chapter 3, RepairDesk lab 3).

## Inputs
- uv installed (it sets up Python 3.12 for you)
- Nothing else: no API key, no network, no Docker
- common.py ships in this folder

## Outputs
- Card number and IBAN replaced by tokens
  (an order number that fails Luhn is left alone)
- Cascade: small model answered 5 of 7 alone
- 7 of 7 correct, $0.0006 per exception
- Cardholder data: in-region model only

## Run it
```
uv sync
uv run python lab03_gateway.py
```

## Proof (real output)
```

=== tokenization before an external call ===
in : Refund card 4111 1111 1111 1111 for order 1234 5678 9012 3456, pay to DE89370400440532013000
out: Refund card <PAN_1> for order 1234 5678 9012 3456, pay to <IBAN_2>
vault (never leaves): {'<PAN_1>': '4111 1111 1111 1111', '<IBAN_2>': 'DE89370400440532013000'}
note: 1234 5678 9012 3456 fails the Luhn check, so it is an order number, not a card

=== cascade: small model first, escalate when unsure ===
P-1003 -> payments-slm (in-region)   FIX_ACCOUNT           conf 0.8  ok
P-1004 -> payments-slm (in-region)   CANCEL_DUPLICATE      conf 0.88  ok
P-1005 -> payments-slm (in-region)   ADD_ADDRESS           conf 0.97  ok
P-1006 -> frontier-a (external)      RETURN_TO_ORIGINATOR  conf 0.75  ok
P-1008 -> payments-slm (in-region)   ESCALATE              conf 0.82  ok
P-1010 -> frontier-a (external)      RETURN_TO_ORIGINATOR  conf 0.8  ok
P-2002 -> payments-slm (in-region)   ADD_ADDRESS           conf 0.9  ok

=== unit economics ===
SLM calls 7, frontier calls 2  (SLM answered alone on 5 of 7)
model cost $0.0042  ->  $0.00060 per correctly classified exception (7/7 correct)
cardholder-data route allows: ['payments-slm (in-region)']
```

## Files
| File | What it is |
|---|---|
| `lab03_gateway.py` | A model gateway for payments. |
| `common.py` | Shared data and helpers: payments, reason codes, validators, rules, stand-in model, audit ledger |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
RepairDesk lab from *AI Principal Engineer Prep* (payments track), unchanged.
