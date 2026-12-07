# Chapter 03: Give the model one tool and a loop, and get a real answer

**Goal:** Give the model one tool and a loop, and get a real answer.

*Covers:* PayGuard module 1: one tool and a loop.

## Inputs
- uv installed (it sets up Python 3.12 for you)
- No API key: PayGuard runs on a scripted stand-in model
- The payguard package ships in this folder

## Outputs
- Turn 1: the model asks lookup_payment
- The harness runs it and returns the record
- Turn 2: a real answer about pay_1042

## Run it
```
uv sync
uv run python demos/02_agent_loop.py
```

## Proof (real output)
```
TURN 1: model asks  lookup_payment({"payment_id": "pay_1042"})
        harness says {"id": "pay_1042", "customer": "cus_7", "merchant": "Northwind Books", "amount": 2499, "day": "2026-11-28", "s
TURN 2: final answer
pay_1042: Northwind Books, $24.99 on 2026-11-28, status captured.
```

## Files
| File | What it is |
|---|---|
| `demos/02_agent_loop.py` | One tool and the agent loop. |
| `payguard/loop.py` | The agent loop: call, act, observe, repeat |
| `payguard/tools.py` | Tool contracts: schemas, argument checks, dispatch |
| `payguard/` | The whole PayGuard package (ledger, model, tools, loop, safety, context, durable, agents) |
| `demos/_common.py` | Puts the package on the path and imports the basics |
| `pyproject.toml` | This chapter's Python setup (no packages needed) |
| `uv.lock` | Locks the setup for uv sync |
| `README.md` | Goal, inputs, outputs, run steps |

## Source
PayGuard demo and package from *PayGuard: Harness Engineering for a Payments Agent*, unchanged.
