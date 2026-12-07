# Chapter 11: Keep the agent inside one customer's case and ask a human before big refunds

**Goal:** Keep the agent inside one customer's case and ask a human before big refunds.

*Covers:* PayGuard module 3: case scope and permission gate.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- $6.50 refund: allowed automatically
- $418 refund: a human is asked (yes, then no)
- Another customer's payment: denied by scope
- Strict mode: even $6.50 asks

## Run it
```
uv sync
uv run python demos/04_permissions.py
```

## Proof (real output)
```

=== 1. a small refund: allowed automatically ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_1051"})
        gate:  ALLOW  (read-only)
        harness says {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "2026-12-01", "status
TURN 2: model asks  search_policy({"topic": "refund"})
        gate:  ALLOW  (read-only)
        harness says Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.00 need approval fro
TURN 3: model asks  issue_refund({"payment_id": "pay_1051", "amount": 650, "reason": "customer request"})
        gate:  ALLOW  (within the automatic limit)
        harness says OK: refund #1 of $6.50 on pay_1051
TURN 4: final answer
ANSWER: Done. OK: refund #1 of $6.50 on pay_1051
refunds in the ledger: [('pay_1051', '$6.50')]

=== 2. a large refund: a human is asked, and approves ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_1050"})
        gate:  ALLOW  (read-only)
        harness says {"id": "pay_1050", "customer": "cus_7", "merchant": "Skyline Air", "amount": 41800, "day": "2026-11-30", "stat
TURN 2: model asks  search_policy({"topic": "refund"})
        gate:  ALLOW  (read-only)
        harness says Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.00 need approval fro
TURN 3: model asks  issue_refund({"payment_id": "pay_1050", "amount": 41800, "reason": "customer request"})
        gate:  ASK  (refunds over $50.00 need a human)
        HUMAN asked: approve issue_refund {'payment_id': 'pay_1050', 'amount': 41800, 'reason': 'customer request'}? (refunds over $50.00 need a human) -> yes
        harness says OK: refund #1 of $418.00 on pay_1050
TURN 4: final answer
ANSWER: Done. OK: refund #1 of $418.00 on pay_1050
refunds in the ledger: [('pay_1050', '$418.00')]

=== 3. the same, and the human declines ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_1050"})
        gate:  ALLOW  (read-only)
        harness says {"id": "pay_1050", "customer": "cus_7", "merchant": "Skyline Air", "amount": 41800, "day": "2026-11-30", "stat
TURN 2: model asks  search_policy({"topic": "refund"})
        gate:  ALLOW  (read-only)
        harness says Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.00 need approval fro
TURN 3: model asks  issue_refund({"payment_id": "pay_1050", "amount": 41800, "reason": "customer request"})
        gate:  ASK  (refunds over $50.00 need a human)
        HUMAN asked: approve issue_refund {'payment_id': 'pay_1050', 'amount': 41800, 'reason': 'customer request'}? (refunds over $50.00 need a human) -> no
        harness says REFUSED: a human agent declined this action (refunds over $50.00 need a human)
TURN 4: final answer
ANSWER: I could not complete that. The system said: REFUSED: a human agent declined this action (refunds over $50.00 need a human)
refunds in the ledger: []

=== 4. another customer's payment: outside the case ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_2001"})
        scope: DENY  (payment pay_2001 belongs to another customer; outside this case (cus_7))
        harness says DENIED by case scope: payment pay_2001 belongs to another customer; outside this case (cus_7)
TURN 2: final answer
ANSWER: I could not complete that. The system said: DENIED by case scope: payment pay_2001 belongs to another customer; outside this case (cus_7)
refunds in the ledger: []

=== 5. strict mode: even a small refund asks ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_1051"})
        gate:  ALLOW  (read-only)
        harness says {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "2026-12-01", "status
TURN 2: model asks  search_policy({"topic": "refund"})
        gate:  ALLOW  (read-only)
        harness says Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.00 need approval fro
TURN 3: model asks  issue_refund({"payment_id": "pay_1051", "amount": 650, "reason": "customer request"})
        gate:  ASK  (strict mode asks before every write)
        HUMAN asked: approve issue_refund {'payment_id': 'pay_1051', 'amount': 650, 'reason': 'customer request'}? (strict mode asks before every write) -> yes
        harness says OK: refund #1 of $6.50 on pay_1051
TURN 4: final answer
ANSWER: Done. OK: refund #1 of $6.50 on pay_1051
refunds in the ledger: [('pay_1051', '$6.50')]
```

## Files
| File | What it is |
|---|---|
| `demos/04_permissions.py` | Five cases through scope and gate. |
| `payguard/safety.py` | Case scope, permission gate, safe executor |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
