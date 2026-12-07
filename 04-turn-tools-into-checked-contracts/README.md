# Chapter 04: Turn tools into contracts the harness checks before running them

**Goal:** Turn tools into contracts the harness checks before running them.

*Covers:* PayGuard module 2: tools as contracts.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- The JSON the model sees for issue_refund
- 4 bad calls stopped before any code runs
- A full refund of pay_1051, end to end

## Run it
```
uv sync
uv run python demos/03_tools.py
```

## Proof (real output)
```

=== what the MODEL receives for one tool (no Python function in sight) ===
{
  "type": "function",
  "function": {
    "name": "issue_refund",
    "description": "Refund money to the customer. Amount is in cents. Moves real money.",
    "parameters": {
      "type": "object",
      "properties": {
        "payment_id": {
          "type": "string"
        },
        "amount": {
          "type": "integer"
        },
        "reason": {
          "type": "string"
        }
      },
      "required": [
        "payment_id",
        "amount",
        "reason"
      ],
      "additionalProperties": false
    }
  }
}

=== the contract is checked before any code runs ===
issue_refund({"payment_id": "pay_1051"})
   -> ERROR: bad arguments for issue_refund: missing required argument 'amount'
issue_refund({"payment_id": "pay_1051", "amount": "6.50", "reason": "x"})
   -> ERROR: bad arguments for issue_refund: argument 'amount' must be integer
refund_everything({})
   -> ERROR: unknown tool 'refund_everything'. Available: lookup_payment, list_payments, search_policy, issue_refund, open_dispute
issue_refund({"payment_id": "pay_0900", "amount": 3000, "reason": "old"})
   -> ERROR: payment is older than 30 days (2026-08-01); outside the refund window

=== a full refund request, with the naked toolbox ===
TURN 1: model asks  lookup_payment({"payment_id": "pay_1051"})
        harness says {"id": "pay_1051", "customer": "cus_7", "merchant": "Corner Cafe", "amount": 650, "day": "2026-12-01", "status
TURN 2: model asks  search_policy({"topic": "refund"})
        harness says Refunds: allowed within 30 days of the charge, up to the charged amount. Refunds over $50.00 need approval fro
TURN 3: model asks  issue_refund({"payment_id": "pay_1051", "amount": 650, "reason": "customer request"})
        harness says OK: refund #1 of $6.50 on pay_1051
TURN 4: final answer
Done. OK: refund #1 of $6.50 on pay_1051
refunds in the ledger: [{'id': 1, 'payment_id': 'pay_1051', 'amount': 650, 'reason': 'customer request', 'idem_key': None}]
```

## Files
| File | What it is |
|---|---|
| `demos/03_tools.py` | Tool contracts in action. |
| `payguard/tools.py` | Tool contracts: schemas, argument checks, dispatch |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
