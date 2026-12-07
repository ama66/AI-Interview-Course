# Chapter 13: Route each request from a triage agent to the right specialist

**Goal:** Route each request from a triage agent to the right specialist.

*Covers:* PayGuard module 6: triage and specialists.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- triage: lookup, policy, handoff (no money tools)
- Refund request -> refunds agent -> $6.50 refunded
- Unknown charge -> disputes agent -> dispute opened

## Run it
```
uv sync
uv run python demos/07_handoffs.py
```

## Proof (real output)
```
agent triage    tools: lookup_payment, search_policy, handoff
agent refunds   tools: lookup_payment, search_policy, issue_refund
agent disputes  tools: lookup_payment, open_dispute

=== a refund request ===
[triage] handoff -> refunds: Please refund payment pay_1051, the coffee was never served.
[refunds] lookup_payment({"payment_id": "pay_1051"}) -> {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "
[refunds] search_policy({"topic": "refund"}) -> Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.
[refunds] issue_refund({"payment_id": "pay_1051", "amount": 650, "reason": "customer request"}) -> OK: refund #1 of $6.50 on pay_1051
[refunds] final answer
ANSWER: Done. OK: refund #1 of $6.50 on pay_1051
ledger: refunds [('pay_1051', '$6.50')] | pay_1052 status: captured

=== an unrecognised charge ===
[triage] handoff -> disputes: I do not recognise payment pay_1052. It is not mine.
[disputes] lookup_payment({"payment_id": "pay_1052"}) -> {"id": "pay_1052", "customer": "cus_7", "merchant": "Metro Transit", "amount": 275, "day":
[disputes] open_dispute({"payment_id": "pay_1052", "reason": "customer does not recognise the charge"}) -> OK: dispute #1 opened on pay_1052
[disputes] final answer
ANSWER: I opened a dispute on pay_1052. OK: dispute #1 opened on pay_1052
ledger: refunds [] | pay_1052 status: disputed
```

## Files
| File | What it is |
|---|---|
| `demos/07_handoffs.py` | Two requests, routed to specialists. |
| `payguard/agents.py` | Agents as name + prompt + tools; handoffs |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
