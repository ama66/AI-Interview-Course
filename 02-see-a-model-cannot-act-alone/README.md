# Chapter 02: Show that a model on its own cannot look up a payment

**Goal:** Show that a model on its own cannot look up a payment.

*Covers:* PayGuard module 1: a model has no hands.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- The ledger's record for pay_1042
- The model's reply: it has no access
- The reason every later chapter adds tools

## Run it
```
uv sync
uv run python demos/01_bare_model.py
```

## Proof (real output)
```
the ledger has: {'id': 'pay_1042', 'customer': 'cus_7', 'merchant': 'Northwind Books', 'amount': 2499, 'day': '2026-11-28', 'status': 'captured'}
the model says: I can't check pay_1042: I have no access to the payments system. I can only produce text.
```

## Files
| File | What it is |
|---|---|
| `demos/01_bare_model.py` | A model with no tools. |
| `payguard/model.py` | The scripted stand-in model (and an optional real one) |
| `payguard/ledger.py` | Mock payments ledger (SQLite) and the support policy |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
